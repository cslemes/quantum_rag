from dataclasses import replace
from unittest.mock import Mock

import pytest

from bench.composition.runner import run_public
from bench.composition.schema import Protocol, PublicTask
from qcagent import live
from qcagent.llm.base import InfrastructureError, LLMResponse
from qcagent.validators.sandbox import WorkerPool


class Client:
    model_id = "fake"
    last_call_cache_hit = False
    last_call_cache_hit_preexisting = False

    def __init__(self, text):
        self.text = text

    def response_identity(self):
        return {"model": self.model_id}

    def count_tokens(self, text):
        return len(text)

    def generate(self, **kwargs):
        if isinstance(self.text, Exception):
            raise self.text
        return LLMResponse(
            text=self.text,
            input_tokens=2,
            output_tokens=3,
            cost_usd=0,
            latency_s=0,
            model_id=self.model_id,
        )


@pytest.fixture
def services(monkeypatch):
    monkeypatch.setattr(live, "make_retriever_node", lambda *a, **k: lambda s: {"chunks": []})
    planner = Client(
        '{"satisfiable":true,"requirements":[{"id":"n", "kind":"n_qubits",'
        '"description":"three qubits", "value":3}]}'
    )
    with WorkerPool(size=1) as pool:
        yield live.LiveServices(
            llm=planner,
            planner_llm=planner,
            generator_llm=Client("from qiskit import QuantumCircuit\nqc = QuantumCircuit(3)"),
            critic_llm=Client("repair code"),
            qdrant=Mock(),
            embedder=Mock(),
            pool=pool,
        )


def task():
    return PublicTask(
        id="public", statement="Prepare exactly three qubits in zero state.", n_qubits=3
    )


def test_public_run_stops_without_hidden_reference(services, monkeypatch):
    original = live.build_live_graph

    def build(*args, **kwargs):
        assert kwargs["oracle"] is None
        return original(*args, **kwargs)

    monkeypatch.setattr(live, "build_live_graph", build)
    result = run_public(task(), services, Protocol())
    assert result["status"] == "completed_unverified"
    assert len(result["candidates"]) == 1
    assert result["selected_candidate_index"] == 0
    generator = next(c for c in result["calls"] if c["role"] == "generator")
    assert task().statement in generator["prompt"]
    assert generator["max_tokens"] == 2048
    assert "oracle_ref" not in result


def test_planner_abort_never_calls_generator(services):
    result = run_public(task(), replace(services, planner_llm=Client("invalid")), Protocol())
    assert result["status"] == "aborted"
    assert result["candidates"] == []
    assert [c["role"] for c in result["calls"]] == ["planner"]


def test_three_invalid_candidates_remain_in_record(services):
    result = run_public(task(), replace(services, generator_llm=Client("qc = (")), Protocol())
    assert len(result["candidates"]) == 3
    assert result["status"] == "failed_static"


def test_infrastructure_error_is_not_a_candidate(services):
    result = run_public(
        task(),
        replace(services, generator_llm=Client(InfrastructureError("unavailable"))),
        Protocol(),
    )
    assert result["status"] == "infrastructure_error"
    assert result["candidates"] == []


def test_evaluation_object_cannot_enter_runner(services):
    with pytest.raises(TypeError):
        run_public({"public": task(), "reference_path": "secret"}, services, Protocol())


def test_hidden_reference_changes_score_but_not_execution(services, tmp_path):
    from qiskit import QuantumCircuit, qpy

    from bench.composition.schema import EvaluationTask
    from bench.composition.score import score_candidates

    refs = []
    for name, flipped in [("zero", False), ("one", True)]:
        qc = QuantumCircuit(3)
        if flipped:
            qc.x(0)
        path = tmp_path / (name + ".qpy")
        with path.open("wb") as stream:
            qpy.dump(qc, stream)
        refs.append(
            EvaluationTask(
                public=task(),
                group="A",
                family="fixture",
                schema_id="fixture",
                oracle_kind="statevector",
                reference_path=path.name,
                valid_inputs=[0],
            )
        )
    runs = [run_public(ref.public, services, Protocol()) for ref in refs]
    assert runs[0]["calls"] == runs[1]["calls"]
    assert runs[0]["candidates"] == runs[1]["candidates"]
    assert len(runs[0]["candidates"]) == len(runs[1]["candidates"]) == 1
    scores = [
        score_candidates(ref, run["candidates"], reference_root=tmp_path)
        for ref, run in zip(refs, runs, strict=True)
    ]
    assert scores[0][0]["correct"] is True
    assert scores[1][0]["correct"] is False
    invalid = score_candidates(refs[0], ["qc = ("], reference_root=tmp_path)
    assert invalid[0]["status"] == "static_error"


def test_generator_honors_explicit_length_finish_below_legacy_cap():
    from qcagent.nodes.generator import make_generator_node

    client = Mock()
    client.generate.return_value = LLMResponse(
        text="```python\nqc = (",
        input_tokens=1,
        output_tokens=2048,
        cost_usd=0,
        latency_s=0,
        model_id="stub",
        provenance={"finish_reason": "length"},
    )
    result = make_generator_node(client)({"spec": "three qubits"})
    assert result["generation_truncated"] is True
    assert result["trace"][0]["generation_truncated"] is True


@pytest.mark.parametrize("failure", ["tokenizer", "model_dependency", "transfer", "context"])
def test_local_backend_failures_produce_infrastructure_record(
    services, tmp_path, monkeypatch, failure
):
    import sys
    from types import SimpleNamespace

    from qcagent.llm.transformers_client import TransformersClient

    weights = tmp_path / "weights"
    weights.mkdir()
    (weights / "config.json").write_text("{}")
    (weights / "model.safetensors").write_bytes(b"fixture")
    model = Mock()
    model.eval.return_value = model
    model.is_quantized = False
    model.parameters.return_value = []
    model.config.max_position_embeddings = 8 if failure == "context" else 32768
    tensor = Mock()
    tensor.shape = (1, 5)
    tensor.to.side_effect = (
        RuntimeError("CUDA allocation failed") if failure == "transfer" else None
    )
    tokenizer = Mock()
    tokenizer.apply_chat_template.return_value = {"input_ids": tensor}
    auto_model, auto_tok = Mock(), Mock()
    auto_model.from_pretrained.return_value = model
    auto_tok.from_pretrained.return_value = tokenizer
    if failure == "tokenizer":
        auto_tok.from_pretrained.side_effect = OSError("missing tokenizer")
    if failure == "model_dependency":
        auto_model.from_pretrained.side_effect = ImportError("accelerate")
    torch = SimpleNamespace(
        bfloat16="bf16",
        cuda=SimpleNamespace(is_available=lambda: True, is_bf16_supported=lambda: True),
    )
    monkeypatch.setitem(sys.modules, "torch", torch)
    monkeypatch.setitem(
        sys.modules,
        "transformers",
        SimpleNamespace(AutoModelForCausalLM=auto_model, AutoTokenizer=auto_tok),
    )
    client = TransformersClient(weights, cache_dir=tmp_path / "cache")
    result = run_public(task(), replace(services, generator_llm=client), Protocol())
    assert result["status"] == "infrastructure_error"
    assert result["candidates"] == []
    assert result["calls"][-1]["status"] == "infrastructure_error"
    model.generate.assert_not_called()
