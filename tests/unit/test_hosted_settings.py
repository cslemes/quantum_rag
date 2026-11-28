"""Settings a hosted deployment uses: the default profile picked by environment, and the hourly cap
on generation runs. Both are off unless their variable is set, so local behaviour is unchanged."""

import pytest
from fastapi.testclient import TestClient

import qcagent.ui.app as ui
from qcagent.llm.profiles import load_profiles


def test_default_profile_comes_from_the_environment_when_set(monkeypatch) -> None:
    file_default = load_profiles().default
    monkeypatch.setenv("QCAGENT_DEFAULT_PROFILE", "runpod-serverless-qweniskit")
    assert load_profiles().default == "runpod-serverless-qweniskit"
    monkeypatch.delenv("QCAGENT_DEFAULT_PROFILE")
    assert load_profiles().default == file_default


def test_an_unknown_default_profile_fails_loudly(monkeypatch) -> None:
    monkeypatch.setenv("QCAGENT_DEFAULT_PROFILE", "no-such-profile")
    with pytest.raises(ValueError, match="no-such-profile"):
        load_profiles()


def test_runs_are_unlimited_unless_a_cap_is_set(monkeypatch) -> None:
    monkeypatch.delenv("RUN_LIMIT_PER_HOUR", raising=False)
    ui._run_times.clear()
    assert all(ui._run_allowed(now=1000.0) for _ in range(50))


def test_the_hourly_cap_refuses_and_then_recovers(monkeypatch) -> None:
    monkeypatch.setenv("RUN_LIMIT_PER_HOUR", "2")
    ui._run_times.clear()
    assert ui._run_allowed(now=0.0) and ui._run_allowed(now=10.0)
    assert not ui._run_allowed(now=20.0)
    assert ui._run_allowed(now=3700.0)  # the first two fell out of the window
    ui._run_times.clear()


def test_a_capped_run_is_refused_before_anything_is_generated(monkeypatch) -> None:
    monkeypatch.setenv("RUN_LIMIT_PER_HOUR", "1")
    ui._run_times.clear()
    ui._run_allowed()  # uses the only slot
    body = TestClient(ui.app).get("/api/run", params={"spec": "x", "profile": "local-7b"}).text
    assert "event: refused" in body and "rate_limited" in body
    ui._run_times.clear()


def test_force_ipv4_binds_the_openai_compatible_client_to_ipv4(monkeypatch) -> None:
    from qcagent.llm.openai_compatible_client import OpenAICompatibleClient

    def pool_local_address(client):
        return client._http._transport._pool._local_address

    monkeypatch.setenv("QCAGENT_FORCE_IPV4", "1")
    forced = OpenAICompatibleClient("k", "m", "https://example.test/v1")
    assert pool_local_address(forced) == "0.0.0.0"
    monkeypatch.delenv("QCAGENT_FORCE_IPV4")
    default = OpenAICompatibleClient("k", "m", "https://example.test/v1")
    assert pool_local_address(default) is None


def test_a_deployment_can_offer_only_some_profiles(monkeypatch) -> None:
    monkeypatch.setenv("QCAGENT_DEFAULT_PROFILE", "runpod-serverless-qweniskit")
    monkeypatch.setenv("QCAGENT_PROFILES", "runpod-serverless-qweniskit")
    names = [p.name for p in load_profiles().profiles]
    assert names == ["runpod-serverless-qweniskit"]
    from qcagent.llm.profiles import ProfileStatus

    monkeypatch.setattr(
        ui, "probe", lambda p, **_: ProfileStatus(profile=p.name, label=p.label, state="reachable")
    )
    shown = TestClient(ui.app).get("/api/profiles").json()["profiles"]
    assert [p["name"] for p in shown] == ["runpod-serverless-qweniskit"]


def test_an_unknown_profile_in_the_allowlist_fails_loudly(monkeypatch) -> None:
    monkeypatch.setenv("QCAGENT_PROFILES", "runpod-serverless-qweniskit,nope")
    with pytest.raises(ValueError, match="nope"):
        load_profiles()


def _serverless_profile():
    from qcagent.llm.profiles import Profile

    return Profile(
        name="sls", label="Serverless", client_type="openai_compatible",
        base_url="https://api.example.test/v1", model="m", credential_env="SLS_KEY",
        probe_url_env="SLS_HEALTH",
        determinism={"reset_strategy": "none", "temperature": 0.0, "num_ctx": None},
    )


def test_serverless_warmth_reads_the_worker_counts(monkeypatch) -> None:
    import httpx

    from qcagent.llm.profiles import serverless_warmth

    monkeypatch.setenv("SLS_KEY", "k")
    monkeypatch.setenv("SLS_HEALTH", "https://api.example.test/v2/x/health")
    counts = {"idle": 0, "ready": 0, "running": 0, "initializing": 0}

    def handler(request):
        return httpx.Response(200, json={"jobs": {}, "workers": counts})

    http = httpx.Client(transport=httpx.MockTransport(handler))
    assert serverless_warmth(_serverless_profile(), client=http)["warm"] is False
    counts["idle"] = 1
    assert serverless_warmth(_serverless_profile(), client=http)["warm"] is True


def test_serverless_warmth_is_silent_for_other_profiles_and_on_errors(monkeypatch) -> None:
    import httpx

    from qcagent.llm.profiles import get_profile, serverless_warmth

    assert serverless_warmth(get_profile("local-7b")) is None
    monkeypatch.setenv("SLS_KEY", "k")
    monkeypatch.setenv("SLS_HEALTH", "https://api.example.test/v2/x/health")
    broken = httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(500)))
    assert serverless_warmth(_serverless_profile(), client=broken) is None
