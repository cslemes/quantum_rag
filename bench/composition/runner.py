"""Public-only execution. Offline oracle scoring belongs in score.py."""

import hashlib
import json
from dataclasses import replace

from bench.composition.schema import Protocol, PublicTask
from qcagent import live
from qcagent.llm.base import BaseLLMClient, InfrastructureError
from qcagent.nodes.generator import _extract_code


class RecordedRole(BaseLLMClient):
    def __init__(self, client, role, cap, calls, candidates, max_attempts):
        self.client, self.role, self.cap = client, role, cap
        self.calls, self.candidates = calls, candidates
        self.max_attempts = max_attempts
        self.model_id = client.model_id

    def response_identity(self):
        return self.client.response_identity()

    def count_tokens(self, text):
        return self.client.count_tokens(text)

    def _generate_impl(self, **kwargs):
        return self.generate(**kwargs)

    def generate(self, *, system, prompt, seed, max_tokens=4096):
        if self.role == "generator" and len(self.candidates) >= self.max_attempts:
            raise RuntimeError("Graph exceeded the candidate budget")
        entry = dict(
            role=self.role,
            system=system,
            prompt=prompt,
            seed=seed,
            max_tokens=self.cap,
            identity=self.response_identity(),
            prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),
            system_sha256=hashlib.sha256(system.encode()).hexdigest(),
        )
        self.calls.append(entry)
        try:
            response = self.client.generate(
                system=system, prompt=prompt, seed=seed, max_tokens=self.cap
            )
        except InfrastructureError as exc:
            entry.update(status="infrastructure_error", error=str(exc))
            raise
        entry.update(
            status="returned",
            response=response.model_dump(),
            cache_hit=bool(getattr(self.client, "last_call_cache_hit", False)),
            cache_hit_preexisting=bool(
                getattr(self.client, "last_call_cache_hit_preexisting", False)
            ),
        )
        if self.role == "generator":
            self.candidates.append(_extract_code(response.text))
        return response


def run_public(task: PublicTask, services: live.LiveServices, protocol: Protocol) -> dict:
    if type(task) is not PublicTask:
        raise TypeError("run_public accepts only PublicTask, never EvaluationTask")
    if task.constraint:
        raise ValueError("Constraint support must be defined before running this task")
    calls, candidates = [], []
    clients = {}
    caps = dict(
        planner=protocol.planner_max_tokens,
        generator=protocol.max_new_tokens,
        critic=protocol.critic_max_tokens,
    )
    for role, cap in caps.items():
        client = getattr(services, role + "_llm")
        if client is None:
            client = services.llm
        context = getattr(client, "num_ctx", None)
        if context is not None and context != protocol.context_length:
            raise ValueError(f"{role} context differs from protocol")
        clients[role + "_llm"] = RecordedRole(
            client, role, cap, calls, candidates, protocol.max_attempts
        )
    graph = live.build_live_graph(
        replace(services, **clients),
        seed=protocol.seed,
        max_iter=protocol.max_attempts,
        oracle=None,
        max_qubits=8,
    )
    state = live.initial_state(
        task_id=task.id, spec=task.statement, assertions_text=task.assertions_text
    )
    state.pop("oracle_ref", None)
    result = graph.invoke(state, config={"recursion_limit": 100})
    delivered = result["status"] in ("success", "completed_unverified")
    payload = protocol.model_dump()
    return dict(
        task=task.model_dump(),
        protocol=payload,
        protocol_sha256=hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest(),
        status=result["status"],
        candidates=candidates,
        selected_candidate_index=len(candidates) - 1 if candidates and delivered else None,
        calls=calls,
        trace=result.get("trace", []),
        errors=[error.model_dump() for error in result.get("error_history", [])],
    )
