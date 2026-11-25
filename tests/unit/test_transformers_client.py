from contextlib import nullcontext
from types import SimpleNamespace
from unittest.mock import Mock

import numpy as np
import pytest

from qcagent.llm.transformers_client import TransformersClient


class Tensor:
    def __init__(self, values):
        self.values = np.asarray(values)

    @property
    def shape(self):
        return self.values.shape

    def to(self, device):
        return self

    def __getitem__(self, item):
        return Tensor(self.values[item])

    def tolist(self):
        return self.values.tolist()


@pytest.fixture
def client(tmp_path, monkeypatch):
    weights = tmp_path / "model"
    weights.mkdir()
    (weights / "config.json").write_text("{}")
    (weights / "model.safetensors").write_bytes(b"weights")
    tok = Mock()
    tok.eos_token_id = 9
    tok.apply_chat_template.return_value = dict(input_ids=Tensor([[1, 2, 3]]))
    tok.decode.return_value = "answer"
    tok.encode.return_value = [1, 2]
    model = Mock()
    model.generate.return_value = Tensor([[1, 2, 3, 4, 9]])
    torch = SimpleNamespace(inference_mode=nullcontext, cuda=SimpleNamespace(empty_cache=Mock()))
    monkeypatch.setattr(TransformersClient, "_load_backend", lambda self: (model, tok, torch))
    obj = TransformersClient(
        weights, context_length=32, max_new_tokens=4, cache_dir=tmp_path / "cache"
    )
    return obj, model, tok


def test_greedy_chat_template_and_token_accounting(client):
    obj, model, tok = client
    response = obj.generate(system="system", prompt="full task", seed=1, max_tokens=4)
    tok.apply_chat_template.assert_called_once_with(
        [dict(role="system", content="system"), dict(role="user", content="full task")],
        add_generation_prompt=True,
        return_tensors="pt",
        return_dict=True,
    )
    assert model.generate.call_args.kwargs["do_sample"] is False
    assert model.generate.call_args.kwargs["num_beams"] == 1
    assert model.generate.call_args.kwargs["max_new_tokens"] == 4
    assert (response.input_tokens, response.output_tokens) == (3, 2)
    assert response.provenance["finish_reason"] == "stop"
    assert response.provenance["dtype"] == "bf16"


def test_context_overflow_refused_before_generation(client):
    obj, model, tok = client
    tok.apply_chat_template.return_value = dict(input_ids=Tensor([list(range(30))]))
    with pytest.raises(ValueError, match="context"):
        obj.generate(system="s", prompt="p", seed=1, max_tokens=4)
    model.generate.assert_not_called()


def test_length_finish_is_explicit(client):
    obj, model, _ = client
    model.generate.return_value = Tensor([[1, 2, 3, 4, 5, 6, 7]])
    response = obj.generate(system="s", prompt="p", seed=1, max_tokens=4)
    assert response.provenance["finish_reason"] == "length"


def test_cache_is_bound_to_weights_and_template(client, tmp_path):
    obj, model, _ = client
    first = obj.response_identity()
    obj.generate(system="s", prompt="p", seed=1, max_tokens=4)
    obj.generate(system="s", prompt="p", seed=1, max_tokens=4)
    assert obj.last_call_cache_hit
    assert model.generate.call_count == 1
    (obj.weights_path / "tokenizer_config.json").write_text('{"chat_template":"changed"}')
    other = TransformersClient(
        obj.weights_path, context_length=32, max_new_tokens=4, cache_dir=tmp_path / "cache"
    )
    assert other.artifact_sha256 != obj.artifact_sha256
    assert other.response_identity() != first


def test_incorrect_artifact_hash_is_refused(client):
    obj, _, _ = client
    with pytest.raises(ValueError, match="hash"):
        TransformersClient(obj.weights_path, expected_sha256="0" * 64)


def test_cap_overflow_refused(client):
    obj, model, _ = client
    with pytest.raises(ValueError, match="token limit"):
        obj.generate(system="s", prompt="p", seed=1, max_tokens=5)
    model.generate.assert_not_called()


def test_loader_requires_bf16_and_local_files(client, monkeypatch):
    import sys

    obj, _, _ = client
    model = Mock()
    model.eval.return_value = model
    model.is_quantized = False
    model.parameters.return_value = [SimpleNamespace(dtype="bf16", is_floating_point=lambda: True)]
    model.config.max_position_embeddings = 32768
    torch = SimpleNamespace(
        bfloat16="bf16",
        cuda=SimpleNamespace(is_available=lambda: True, is_bf16_supported=lambda: True),
    )
    auto = Mock()
    auto.from_pretrained.return_value = model
    tok = Mock()
    monkeypatch.setitem(sys.modules, "torch", torch)
    monkeypatch.setitem(
        sys.modules, "transformers", SimpleNamespace(AutoModelForCausalLM=auto, AutoTokenizer=tok)
    )
    # Use the original loader saved on the module before fixture patching.
    from qcagent.llm.transformers_client import load_local_backend

    load_local_backend(obj)
    assert auto.from_pretrained.call_args.kwargs["dtype"] == "bf16"
    assert auto.from_pretrained.call_args.kwargs["local_files_only"] is True
    assert auto.from_pretrained.call_args.kwargs["device_map"] == "cuda"
