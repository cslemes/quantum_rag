import io
import json

import pytest
from qiskit import qpy

from bench.composition.collection import CollectionHalt, collect_pilot, validate_completion
from bench.composition.pilot import build_pilot, pilot_reference
from qcagent.distill.pilot import SpendNotAuthorized
from qcagent.llm.base import BaseLLMClient, LLMResponse, TransientProviderError
from qcagent.llm.profiles import get_profile


@pytest.fixture
def setup(tmp_path):
    profile = get_profile("teacher-deepseek-v4.1-flash-1017")
    manifest = dict(
        max_calls=3,
        max_attempts=3,
        max_tokens=2048,
        max_input_tokens=4096,
        price_upper_usd_per_mtok=[0.6, 2.4],
        accepted_served_models=[profile.model],
        target_count=1,
        seed=1,
    )

    class Client(BaseLLMClient):
        model_id = profile.model
        provider_options = '{"enforce_distillable_text": true}'
        calls = 0
        failure = False
        cost = 0.001
        finish = "stop"
        served = profile.model
        cache_dir = tmp_path / "cache"

        def count_tokens(self, text):
            return len(text)

        def _generate_impl(self, **kwargs):
            self.calls += 1
            if self.failure:
                raise TransientProviderError("unknown outcome")
            return LLMResponse(
                text="code",
                input_tokens=100,
                output_tokens=100,
                cost_usd=0.001,
                latency_s=0,
                model_id=self.model_id,
                provenance=dict(
                    provider_options_sent=json.loads(self.provider_options),
                    derived=dict(
                        served_model=self.served, reported_cost=self.cost, finish_reason=self.finish
                    ),
                ),
            )

    client = Client()
    options = dict(
        rows=build_pilot()[:1],
        manifest=manifest,
        profile=profile,
        out_dir=tmp_path / "out",
        authorize_spend=1,
        client_factory=lambda _: client,
        validator=lambda row, text: dict(accepted=True, reason=None, code=text),
    )
    return options, client


@pytest.mark.parametrize("amount", [None, 0, -1, True, float("nan"), float("inf")])
def test_authorization_before_factory(setup, amount):
    opts, client = setup
    opts["authorize_spend"] = amount
    opts["client_factory"] = lambda _: pytest.fail("constructed client")
    with pytest.raises(SpendNotAuthorized):
        collect_pilot(**opts)


def test_resume_does_not_repeat_cost_or_acceptance(setup):
    opts, client = setup
    first = collect_pilot(**opts)
    opts["client_factory"] = lambda _: pytest.fail("constructed on accepted resume")
    assert collect_pilot(**opts) == first
    assert client.calls == 1
    (row,) = [json.loads(x) for x in (opts["out_dir"] / "accepted.jsonl").read_text().splitlines()]
    assert row["prompt"] == opts["rows"][0]["statement"]


def test_changed_configuration_refused(setup):
    opts, _ = setup
    collect_pilot(**opts)
    opts["manifest"]["seed"] = 2
    with pytest.raises(CollectionHalt, match="configuration"):
        collect_pilot(**opts)


def test_interrupted_request_is_never_resent(setup):
    opts, client = setup
    client.failure = True
    with pytest.raises(TransientProviderError):
        collect_pilot(**opts)
    assert client.calls == 1
    with pytest.raises(CollectionHalt, match="unknown interrupted"):
        collect_pilot(**opts)
    assert client.calls == 1


@pytest.mark.parametrize("cost", [None, -1, float("nan"), float("inf"), True])
def test_bad_cost_retains_reservation_and_halts(setup, cost):
    opts, client = setup
    client.cost = cost
    with pytest.raises(CollectionHalt, match="reconciliation"):
        collect_pilot(**opts)
    events = [
        json.loads(x)
        for x in (opts["out_dir"] / "collection_journal.jsonl").read_text().splitlines()
    ]
    assert events[-1]["charged_usd"] == events[0]["reserved_usd"]
    with pytest.raises(CollectionHalt):
        collect_pilot(**opts)
    assert client.calls == 1


def test_validator_crash_resumes_stored_completion(setup):
    opts, client = setup
    correct = opts["validator"]

    def crash(*args):
        raise RuntimeError("validator crash")

    opts["validator"] = crash
    with pytest.raises(RuntimeError):
        collect_pilot(**opts)
    opts["validator"] = correct
    assert collect_pilot(**opts)["accepted"] == 1
    assert client.calls == 1


def test_truncation_rejects_and_bounds_attempts(setup):
    opts, client = setup
    client.finish = "length"
    opts["validator"] = lambda *a: pytest.fail("validated truncated answer")
    summary = collect_pilot(**opts)
    assert summary["calls"] == 3 and not summary["complete"]


def test_served_identity_mismatch_halts(setup):
    opts, client = setup
    client.served = "different"
    with pytest.raises(CollectionHalt):
        collect_pilot(**opts)


def test_cache_cost_distinct(setup):
    opts, client = setup
    collect_pilot(**opts)
    opts["out_dir"] = opts["out_dir"].parent / "second"
    result = collect_pilot(**opts)
    assert result["cache_hits"] == 1 and result["actual_usd"] == 0
    assert client.calls == 1


def test_validator_checks_actual_action(monkeypatch):
    from types import SimpleNamespace

    import bench.composition.collection as module

    row = build_pilot()[100]
    circuit = pilot_reference(row)

    def static(*args):
        data = io.BytesIO()
        qpy.dump(circuit, data)
        return SimpleNamespace(executed=True, transpiled=True, circuit_qpy=data.getvalue())

    monkeypatch.setattr(module, "check_static", static)
    assert validate_completion(row, "code", pool=object())["accepted"]
    circuit.z(0)
    assert not validate_completion(row, "code", pool=object())["accepted"]
    circuit.reset(0)
    assert not validate_completion(row, "code", pool=object())["accepted"]


def test_real_sandbox_rejects_wrong_code():
    row = build_pilot()[0]
    assert not validate_completion(
        row, "from qiskit import QuantumCircuit\nqc = QuantumCircuit(3)"
    )["accepted"]
    code = (
        "from qiskit import QuantumCircuit\nfrom math import pi\n"
        "qc = QuantumCircuit(3)\nqc.ry(pi/103, 0)\nqc.cx(0, 1)\n"
        "qc.cx(1, 2)\nqc.rz(pi/107, 2)"
    )
    assert validate_completion(row, code)["accepted"]


def test_initialize_and_reset_coherence(monkeypatch):
    from types import SimpleNamespace

    from qiskit import QuantumCircuit

    import bench.composition.collection as module
    from bench.composition.pilot import pilot_action

    row = build_pilot()[0]
    circuit = QuantumCircuit(row["n_qubits"])
    circuit.initialize(pilot_action(row)[:, 0], range(row["n_qubits"]))

    def static(*args):
        data = io.BytesIO()
        qpy.dump(circuit, data)
        return SimpleNamespace(executed=True, transpiled=True, circuit_qpy=data.getvalue())

    monkeypatch.setattr(module, "check_static", static)
    assert validate_completion(row, "code", pool=object())["accepted"]
    row = build_pilot()[150]
    circuit = pilot_reference(row)
    circuit.reset(0)
    assert not validate_completion(row, "code", pool=object())["accepted"]


def test_price_cap_is_sent_and_unknown_finish_halts(setup):
    opts, client = setup
    client.finish = None
    with pytest.raises(CollectionHalt):
        collect_pilot(**opts)
    assert json.loads(client.provider_options)["max_price"] == dict(
        prompt=0.6, completion=2.4, request=0
    )


def test_export_retains_task_provenance_and_measured_statistics(setup):
    opts, _ = setup
    result = collect_pilot(**opts)
    row = json.loads((opts["out_dir"] / "accepted.jsonl").read_text().splitlines()[0])
    original = opts["rows"][0]
    for key in ("family", "schema_id", "params", "n_qubits", "valid_inputs", "oracle_kind"):
        assert row[key] == original[key]
    assert result["per_skill_group"][original["skill_group"]]["accepted"] == 1
    assert result["per_skill_group"][original["skill_group"]]["input_tokens"] == 100
    assert result["latency_s"] == 0
    assert result["completion_characters"]["min"] == len("code")
    import hashlib

    assert (
        result["accepted_sha256"]
        == hashlib.sha256((opts["out_dir"] / "accepted.jsonl").read_bytes()).hexdigest()
    )


def test_explicit_429_is_journaled_and_resume_uses_next_attempt(setup):
    opts, client = setup
    original = client._generate_impl

    def limited(**kwargs):
        client.calls += 1
        raise TransientProviderError("HTTP 429: upstream rate limit")

    client._generate_impl = limited
    result = collect_pilot(**opts)
    assert result["halted"] == "rate_limited"
    assert result["actual_usd"] == 0
    assert result["reserved_unconfirmed_usd"] > 0
    assert result["rejected"] == 0
    client._generate_impl = original
    resumed = collect_pilot(**opts)
    assert resumed["accepted"] == 1
    assert resumed["calls"] == 2
    assert client.calls == 2
    assert resumed["actual_usd"] == 0.001
    assert resumed["budget_accounted_usd"] > 0.001


def test_provider_error_preserves_evidence_and_reserves_unknown_cost(setup):
    from qcagent.llm.openrouter_client import ProviderReportedError

    opts, client = setup
    original = client._generate_impl
    evidence = {
        "derived": {"served_model": client.model_id, "finish_reason": "error"},
        "response_id": "generation-test",
    }

    def broken(**kwargs):
        client.calls += 1
        raise ProviderReportedError("upstream failed", provenance=evidence)

    client._generate_impl = broken
    result = collect_pilot(**opts)
    assert result["halted"] == "provider_error"
    assert result["actual_usd"] == 0
    assert result["reserved_unconfirmed_usd"] > 0
    assert result["rejected"] == 0
    events = [
        json.loads(line)
        for line in (opts["out_dir"] / "collection_journal.jsonl").read_text().splitlines()
    ]
    assert events[-1]["provenance"] == evidence
    assert events[-1]["outcome_detail"]["message"] == "upstream failed"
    client._generate_impl = original
    resumed = collect_pilot(**opts)
    assert resumed["accepted"] == 1
    assert resumed["calls"] == 2
    assert client.calls == 2


def test_reconciled_routing_refusal_is_not_a_solution_rejection(setup):
    opts, client = setup
    client.failure = True
    with pytest.raises(TransientProviderError):
        collect_pilot(**opts)
    journal = opts["out_dir"] / "collection_journal.jsonl"
    reservation = json.loads(journal.read_text().splitlines()[0])
    event = dict(
        event="completed",
        request_id=reservation["request_id"],
        state="routing_refused",
        original_state="refused",
        charged_usd=reservation["reserved_usd"],
        cost_unconfirmed=True,
        accounting_halt=False,
        from_cache=False,
        input_tokens=None,
        output_tokens=None,
        provenance={},
        response_text=None,
    )
    with journal.open("a") as stream:
        stream.write(json.dumps(event) + "\n")
    client.failure = False
    result = collect_pilot(**opts)
    assert result["accepted"] == 1
    assert result["rejected"] == 0
    assert result["calls"] == 2
    assert result["reserved_unconfirmed_usd"] == reservation["reserved_usd"]


def test_prepared_flex_endpoint_is_explicitly_selected(setup):
    opts, client = setup
    opts["manifest"]["budget"] = {"eligible_endpoint_tags": ["particle-ai/us/flex"]}
    collect_pilot(**opts)
    options = json.loads(client.provider_options)
    assert options["only"] == ["particle-ai/us/flex"]
    assert options["allow_fallbacks"] is False
    assert options["enforce_distillable_text"] is True
    assert options["max_price"]["completion"] == 2.4
