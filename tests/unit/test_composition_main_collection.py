import io
from types import SimpleNamespace

import pytest
from qiskit import qpy

from bench.composition.collection import CollectionHalt
from bench.composition.main_collection import GlobalBudget, validate_main_completion
from bench.composition.main_references import build_main_reference
from bench.composition.main_requests import make_request


def test_schema_evaluator_checks_new_contract_and_phase(monkeypatch):
    import bench.composition.main_collection as module

    row = make_request("U04", 2, 4)
    circuit = build_main_reference(row)

    def static(*args):
        data = io.BytesIO()
        qpy.dump(circuit, data)
        return SimpleNamespace(executed=True, transpiled=True, circuit_qpy=data.getvalue())

    monkeypatch.setattr(module, "check_static", static)
    assert validate_main_completion(row, "code", pool=object())["accepted"]
    circuit.z(0)
    assert not validate_main_completion(row, "code", pool=object())["accepted"]
    row["schema_id"] = "unknown"
    with pytest.raises(ValueError):
        validate_main_completion(row, "code", pool=object())


def test_global_allocations_resume_and_prevent_double_spending(tmp_path):
    budget = GlobalBudget(tmp_path, baseline={"pilot": 0.12}, ceiling=10)
    with budget:
        assert budget.allocate("first", ["a"], 3) == 3
        assert budget.allocate("first", ["a"], 3) == 3
        assert budget.allocate("second", ["b"], 9) == pytest.approx(6.88)
        with pytest.raises(CollectionHalt):
            budget.allocate("third", ["c"], 1)
    with GlobalBudget(tmp_path, baseline={"pilot": 0.12}, ceiling=10) as resumed:
        assert resumed.allocate("first", ["a"], 3) == 3
        with pytest.raises(CollectionHalt):
            resumed.allocate("duplicate", ["a"], 1)
        resumed.settle("first", 0.5)
        assert resumed.allocate("third", ["c"], 1) == 1
        with pytest.raises(CollectionHalt):
            resumed.allocate("first", ["a"], 3)


def test_budget_lock_and_immutable_baseline(tmp_path):
    with GlobalBudget(tmp_path, baseline={"pilot": 0.12}, ceiling=10):
        with pytest.raises(CollectionHalt):
            with GlobalBudget(tmp_path, baseline={"pilot": 0.12}, ceiling=10):
                pass
    with pytest.raises(CollectionHalt):
        with GlobalBudget(tmp_path, baseline={"pilot": 0}, ceiling=10):
            pass


def test_invalid_settlement_never_releases_allocation(tmp_path):
    with GlobalBudget(tmp_path, baseline={"pilot": 0.12}, ceiling=10) as budget:
        budget.allocate("first", ["a"], 3)
        for value in (-1, float("nan"), 4):
            with pytest.raises((ValueError, CollectionHalt)):
                budget.settle("first", value)
        assert budget.allocate("second", ["b"], 9) == pytest.approx(6.88)


@pytest.fixture
def main_setup(tmp_path):
    import json

    from qcagent.llm.base import BaseLLMClient, LLMResponse, TransientProviderError
    from qcagent.llm.profiles import get_profile

    profile = get_profile("teacher-deepseek-v4.1-flash-1017")

    class Client(BaseLLMClient):
        model_id = profile.model
        provider_options = '{"enforce_distillable_text": true}'
        calls = 0
        failure = None
        cache_dir = tmp_path / "cache"

        def count_tokens(self, text):
            return len(text)

        def _generate_impl(self, **kwargs):
            self.calls += 1
            if self.failure:
                raise TransientProviderError(self.failure)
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
                        served_model=self.model_id, reported_cost=0.001, finish_reason="stop"
                    ),
                ),
            )

    client = Client()
    options = dict(
        rows=[make_request("U04", 0, 4)],
        manifest=dict(
            max_calls=3,
            max_attempts=3,
            max_tokens=2048,
            max_input_tokens=4096,
            price_upper_usd_per_mtok=[0.042, 0.25],
            accepted_served_models=[profile.model],
            target_count=1,
            seed=1,
        ),
        profile=profile,
        out_dir=tmp_path / "batch",
        budget_dir=tmp_path / "budget",
        baseline={"pilot": 0.12},
        authorize_spend=10,
        client_factory=lambda _: client,
        validator=lambda row, text: dict(accepted=True, reason=None, code=text),
    )
    return options, client


def test_main_transport_integration_settles_and_reports_schema(main_setup):
    from bench.composition.main_collection import collect_main

    opts, client = main_setup
    result = collect_main(**opts)
    assert result["accepted"] == 1 and client.calls == 1
    assert result["per_contract"]["controlled_rz_then_target_rx"]["accepted"] == 1
    assert result["remaining_unallocated_usd"] == pytest.approx(9.879)


def test_unknown_main_outcome_cannot_be_resent_or_reallocated(main_setup):
    from bench.composition.main_collection import collect_main
    from qcagent.llm.base import TransientProviderError

    opts, client = main_setup
    client.failure = "unknown outcome"
    with pytest.raises(TransientProviderError):
        collect_main(**opts)
    with pytest.raises(CollectionHalt, match="unknown interrupted"):
        collect_main(**opts)
    assert client.calls == 1
    with GlobalBudget(opts["budget_dir"], baseline=opts["baseline"], ceiling=10) as budget:
        assert budget.available() < 9.88


def test_main_429_retry_limit_and_cooldown(main_setup, monkeypatch):
    import bench.composition.main_collection as module

    opts, client = main_setup
    client.failure = "HTTP 429: busy"
    assert module.collect_main(**opts)["halted"] == "rate_limited"
    with pytest.raises(CollectionHalt, match="60 seconds"):
        module.collect_main(**opts)
    journal = opts["out_dir"] / "collection_journal.jsonl"
    monkeypatch.setattr(module.time, "time", lambda: journal.stat().st_mtime + 61)
    for _ in range(3):
        result = module.collect_main(**opts)
    assert result["calls"] == client.calls == 3
    assert not result["complete"] and result["accepted"] == 0
