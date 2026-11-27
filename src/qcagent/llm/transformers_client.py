"""Local greedy bf16 inference; optional dependencies imported only on first use."""

import gc
import hashlib
import importlib.metadata
import json
import time
from pathlib import Path

from qcagent.llm.base import BaseLLMClient, InfrastructureError, LLMResponse


class ContextLimitError(InfrastructureError, ValueError):
    """The configured runtime cannot admit this prompt without truncation."""


def artifact_sha256(path):
    files = sorted(p for p in path.rglob("*") if p.is_file())
    if not (path / "config.json").is_file() or not any(
        p.suffix == ".safetensors" or p.name.startswith("pytorch_model") for p in files
    ):
        raise ValueError("Expected a local full or merged model, not an adapter alone")
    manifest = []
    for file in files:
        digest = hashlib.sha256()
        with file.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
        manifest.append([file.relative_to(path).as_posix(), digest.hexdigest()])
    return hashlib.sha256(json.dumps(manifest, separators=(",", ":")).encode()).hexdigest()


def load_local_backend(client):
    try:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
    except ImportError as exc:
        raise InfrastructureError("Install the optional inference environment") from exc
    if client.device == "cuda" and (
        not torch.cuda.is_available() or not torch.cuda.is_bf16_supported()
    ):
        raise InfrastructureError("CUDA bf16 support is required; precision will not be changed")
    try:
        tokenizer = AutoTokenizer.from_pretrained(
            str(client.weights_path), local_files_only=True, trust_remote_code=False
        )
        model = AutoModelForCausalLM.from_pretrained(
            str(client.weights_path),
            dtype=torch.bfloat16,
            device_map=client.device,
            local_files_only=True,
            trust_remote_code=False,
        ).eval()
    except (OSError, ImportError, RuntimeError) as exc:
        raise InfrastructureError(f"Unable to load bf16 model: {exc}") from exc
    if getattr(model, "is_quantized", False) or any(
        parameter.is_floating_point() and parameter.dtype != torch.bfloat16
        for parameter in model.parameters()
    ):
        raise InfrastructureError("Loaded model is quantized or has non-bf16 weights")
    if client.num_ctx > model.config.max_position_embeddings:
        raise ContextLimitError("Requested context exceeds model context")
    return model, tokenizer, torch


class TransformersClient(BaseLLMClient):
    def __init__(
        self,
        weights_path,
        *,
        expected_sha256=None,
        context_length=16384,
        max_new_tokens=2048,
        device="cuda",
        cache_dir=Path(".cache/composition-hf"),
    ):
        self.weights_path = Path(weights_path).resolve()
        if context_length <= 0 or not 0 < max_new_tokens < context_length:
            raise ValueError("Invalid context or token limit")
        if device not in ("cuda", "cpu"):
            raise ValueError("Device must be explicitly cuda or cpu")
        self.implementation_sha256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
        self.artifact_sha256 = artifact_sha256(self.weights_path)
        if expected_sha256 is not None and expected_sha256 != self.artifact_sha256:
            raise ValueError("Model artifact hash mismatch")
        self.model_id = f"transformers:{self.weights_path.name}@{self.artifact_sha256}"
        self.num_ctx = context_length
        self.max_new_tokens = max_new_tokens
        self.device = device
        self.cache_dir = Path(cache_dir)
        self._backend = None
        self.versions = {}
        for package in ("torch", "transformers", "tokenizers", "accelerate"):
            try:
                self.versions[package] = importlib.metadata.version(package)
            except importlib.metadata.PackageNotFoundError:
                self.versions[package] = "unavailable"

    def response_identity(self):
        return dict(
            super().response_identity(),
            artifact_sha256=self.artifact_sha256,
            implementation_sha256=self.implementation_sha256,
            dtype="bf16",
            decoding="greedy",
            device=self.device,
            max_new_tokens=str(self.max_new_tokens),
            versions=json.dumps(self.versions, sort_keys=True),
            client_version="1",
        )

    def _load_backend(self):
        return load_local_backend(self)

    def _get_backend(self):
        if self._backend is None:
            self._backend = self._load_backend()
        return self._backend

    def count_tokens(self, text):
        _, tokenizer, _ = self._get_backend()
        return len(tokenizer.encode(text, add_special_tokens=False))

    def generate(self, *, system, prompt, seed, max_tokens=2048):
        if not 0 < max_tokens <= self.max_new_tokens:
            raise ValueError("Requested token limit exceeds the configured cap")
        return super().generate(system=system, prompt=prompt, seed=seed, max_tokens=max_tokens)

    def _generate_impl(self, *, system, prompt, seed, max_tokens):
        model, tokenizer, torch = self._get_backend()
        messages = [dict(role="system", content=system), dict(role="user", content=prompt)]
        inputs = tokenizer.apply_chat_template(
            messages, add_generation_prompt=True, return_tensors="pt", return_dict=True
        )
        count = inputs["input_ids"].shape[1]
        if count + max_tokens > self.num_ctx:
            raise ContextLimitError(
                "Prompt plus generation budget exceeds context; truncation refused"
            )
        start = time.perf_counter()
        try:
            inputs = {key: value.to(self.device) for key, value in inputs.items()}
            with torch.inference_mode():
                generated = model.generate(
                    **inputs, do_sample=False, num_beams=1, max_new_tokens=max_tokens
                )
        except RuntimeError as exc:
            raise InfrastructureError(f"Local bf16 inference failed: {exc}") from exc
        new = generated[0, count:]
        ids = new.tolist()
        eos = getattr(getattr(model, "generation_config", None), "eos_token_id", None)
        stops = (
            {eos} if isinstance(eos, int) else set(eos) if isinstance(eos, (list, tuple)) else set()
        )
        stops.add(tokenizer.eos_token_id)
        finish = (
            "stop" if ids and ids[-1] in stops else "length" if len(ids) >= max_tokens else "other"
        )
        return LLMResponse(
            text=tokenizer.decode(new, skip_special_tokens=True),
            input_tokens=count,
            output_tokens=len(ids),
            cost_usd=0,
            latency_s=time.perf_counter() - start,
            model_id=self.model_id,
            num_ctx=self.num_ctx,
            provenance=dict(
                self.response_identity(), finish_reason=finish, effective_max_new_tokens=max_tokens
            ),
        )

    def close(self):
        backend = self._backend
        self._backend = None
        if backend is not None:
            torch = backend[2]
            del backend
            gc.collect()
            if self.device == "cuda":
                torch.cuda.empty_cache()
