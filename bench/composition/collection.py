"""Authorized, crash-resumable pilot collection with a durable request ledger."""

from __future__ import annotations

import hashlib
import importlib.metadata
import io
import json
import math
import os
from pathlib import Path

from qiskit import qpy
from qiskit.quantum_info import Operator

from bench.composition.channels import channel_matches
from bench.composition.pilot import pilot_action
from qcagent.distill.pilot import TEACHER_SYSTEM_PROMPT, SpendNotAuthorized
from qcagent.distill.teacher import call_teacher, require_teacher_client
from qcagent.llm.base import BaseLLMClient, TransientProviderError
from qcagent.llm.profiles import build_client
from qcagent.nodes.generator import _extract_code
from qcagent.validators.sandbox import WorkerPool
from qcagent.validators.static import check_static
from qcagent.validators.subspace import equivalent_subspace


class CollectionHalt(RuntimeError):
    """Reconciliation is required before further requests."""


def _hash(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def rate_limit_record(request_id, reservation, evidence):
    """Retain the full cost reservation; never claim an unreported zero charge."""
    if not evidence.startswith("HTTP 429:"):
        raise ValueError("Explicit HTTP 429 evidence required")
    return dict(
        event="completed",
        request_id=request_id,
        response_text=None,
        provenance={},
        state="rate_limited",
        input_tokens=None,
        output_tokens=None,
        from_cache=False,
        charged_usd=reservation,
        cost_unconfirmed=True,
        latency_s=0,
        accounting_halt=False,
        transport_evidence=evidence,
    )


def _append(path, record):
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, ensure_ascii=False, allow_nan=False) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def validate_completion(row, text, pool=None):
    """Compare every valid input coherently, retaining all output rows."""
    if pool is None:
        with WorkerPool(size=1) as workers:
            return validate_completion(row, text, workers)
    code = _extract_code(text)
    result = check_static(code, None, pool)
    verdict = dict(accepted=False, reason="static_failed", code=code)
    if not result.executed or not result.transpiled or not result.circuit_qpy:
        return verdict
    (circuit,) = qpy.load(io.BytesIO(result.circuit_qpy))
    if circuit.num_qubits != row["n_qubits"] or circuit.num_clbits:
        return dict(verdict, reason="width_or_classical_bits")
    try:
        actual = Operator(circuit).data[:, row["valid_inputs"]]
    except Exception:
        try:
            accepted = channel_matches(circuit, row["valid_inputs"], pilot_action(row))
        except ValueError as exc:
            if "branch limit" in str(exc):
                raise CollectionHalt("evaluator reset branch limit exceeded") from exc
            return dict(verdict, reason="unsupported_channel")
        except Exception as exc:
            raise CollectionHalt("channel evaluator failed") from exc
    else:
        accepted = equivalent_subspace(actual, pilot_action(row))
    return dict(verdict, accepted=accepted, reason=None if accepted else "analytic_mismatch")


class _SingleCall:
    """Use common response cache with exactly one transport invocation."""

    def __init__(self, client):
        self.client = client

    def __getattr__(self, name):
        return getattr(self.client, name)

    def _generate_with_retry(self, **kwargs):
        return self.client._generate_impl(**kwargs)

    def generate(self, **kwargs):
        return BaseLLMClient.generate(self, **kwargs)


def collect_pilot(
    rows,
    *,
    manifest,
    profile,
    out_dir,
    authorize_spend,
    client_factory=build_client,
    validator=None,
):
    if (
        isinstance(authorize_spend, bool)
        or not isinstance(authorize_spend, (int, float))
        or not math.isfinite(authorize_spend)
        or authorize_spend <= 0
    ):
        raise SpendNotAuthorized("positive finite --authorize-spend is required")
    rows = list(rows)
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("duplicate row ids")
    for key in ("max_calls", "max_attempts", "max_tokens", "max_input_tokens", "target_count"):
        if type(manifest[key]) is not int or manifest[key] <= 0:
            raise ValueError(f"{key} must be positive integer")
    if manifest["max_attempts"] > 3:
        raise ValueError("at most three attempts")
    rates = manifest["price_upper_usd_per_mtok"]
    if len(rates) != 2 or any(
        isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or x <= 0
        for x in rates
    ):
        raise ValueError("positive finite upper price quotes required")
    allowed = manifest["accepted_served_models"]
    if not allowed or any(not isinstance(x, str) or not x or x == "unavailable" for x in allowed):
        raise ValueError("pinned served identities required")
    reservation = (
        manifest["max_input_tokens"] * rates[0]
        + (manifest["max_tokens"] + profile.max_tokens_headroom) * rates[1]
    ) / 1e6
    effective_options = profile.provider_options.as_body()
    effective_options["max_price"] = dict(prompt=rates[0], completion=rates[1], request=0)
    endpoint_tags = manifest.get("budget", {}).get("eligible_endpoint_tags", [])
    if endpoint_tags:
        effective_options.update(only=endpoint_tags, allow_fallbacks=False)
    config = dict(
        effective_provider_options=effective_options,
        manifest=manifest,
        rows_hash=_hash(rows),
        profile_hash=_hash(profile.model_dump(mode="json")),
        system_hash=_hash(TEACHER_SYSTEM_PROMPT),
        implementation_hash=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        authorization_usd=authorize_spend,
        dependency_versions={
            name: importlib.metadata.version(name) for name in ("qiskit", "numpy", "pydantic")
        },
        validator_source_hash=hashlib.sha256(
            Path(__file__).with_name("pilot.py").read_bytes()
        ).hexdigest(),
    )
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    lock = out / "collection.lock"
    try:
        descriptor = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError as exc:
        raise CollectionHalt("collection lock exists; reconcile interrupted process first") from exc
    os.close(descriptor)
    try:
        return _collect(
            rows,
            manifest,
            profile,
            out,
            config,
            reservation,
            client_factory,
            validator or validate_completion,
        )
    finally:
        lock.unlink()


def _collect(rows, cfg, profile, out, config, reservation, factory, validator):
    metadata = out / "collection_config.json"
    if metadata.exists():
        if json.loads(metadata.read_text(encoding="utf-8")) != config:
            raise CollectionHalt("immutable collection configuration changed")
    else:
        _append(metadata, config)
    journal = out / "collection_journal.jsonl"
    events = (
        [json.loads(line) for line in journal.read_text(encoding="utf-8").splitlines()]
        if journal.exists()
        else []
    )
    reservations = {e["request_id"]: e for e in events if e["event"] == "reserved"}
    completions = {e["request_id"]: e for e in events if e["event"] == "completed"}
    verdicts = {e["request_id"]: e for e in events if e["event"] == "validated"}
    if reservations.keys() - completions.keys():
        raise CollectionHalt("unknown interrupted request; reconcile reservation before resending")
    if any(e["accounting_halt"] for e in completions.values()):
        raise CollectionHalt("cost or provenance requires reconciliation")
    spent = sum(e["charged_usd"] for e in completions.values())
    accepted, client, halted = {}, None, None
    for row in rows:
        for attempt in range(cfg["max_attempts"]):
            rid = f"{row['id']}:{attempt}"
            if len(accepted) >= cfg["target_count"]:
                break
            if rid not in completions:
                if (
                    len(reservations) >= cfg["max_calls"]
                    or spent + reservation > config["authorization_usd"]
                ):
                    halted = "call_or_spend_ceiling"
                    break
                prompt = row["statement"]
                if any(
                    verdicts.get(f"{row['id']}:{prior}", {}).get("accepted") is False
                    for prior in range(attempt)
                ):
                    prompt += "\nReturn a corrected complete solution after failed validation."
                if (
                    len((TEACHER_SYSTEM_PROMPT + prompt).encode("utf-8")) + 256
                    > cfg["max_input_tokens"]
                ):
                    raise CollectionHalt("prompt exceeds reserved input token bound")
                if client is None:
                    raw = factory(profile)
                    require_teacher_client(raw, profile)
                    if raw.model_id != profile.model:
                        raise CollectionHalt("client teacher identity differs")
                    for attr, expected in (
                        ("headroom", profile.max_tokens_headroom),
                        ("effort", profile.reasoning_effort),
                        ("temperature", profile.determinism.temperature),
                        ("top_p", profile.determinism.top_p),
                    ):
                        if hasattr(raw, attr) and getattr(raw, attr) != expected:
                            raise CollectionHalt(f"client {attr} differs from pinned profile")
                    raw.provider_options = json.dumps(
                        config["effective_provider_options"], sort_keys=True
                    )
                    identity = dict(hash=_hash(raw.response_identity()))
                    path = out / "client_identity.json"
                    if path.exists() and json.loads(path.read_text()) != identity:
                        raise CollectionHalt("client response identity changed")
                    if not path.exists():
                        _append(path, identity)
                    raw.accepted_served_models = set(cfg["accepted_served_models"])
                    client = _SingleCall(raw)
                entry = dict(
                    event="reserved",
                    request_id=rid,
                    row_id=row["id"],
                    reserved_usd=reservation,
                    prompt=prompt,
                )
                _append(journal, entry)
                reservations[rid] = entry
                try:
                    outcome = call_teacher(
                        client,
                        statement_id=row["id"],
                        system=TEACHER_SYSTEM_PROMPT,
                        prompt=prompt,
                        seed=cfg.get("seed", 1) + attempt,
                        max_tokens=cfg["max_tokens"],
                    )
                except TransientProviderError as exc:
                    if not str(exc).startswith("HTTP 429:"):
                        raise
                    completion = rate_limit_record(rid, reservation, str(exc))
                    _append(journal, completion)
                    completions[rid] = completion
                    spent += reservation
                    halted = "rate_limited"
                    break
                response = outcome.response
                provenance = (
                    response.provenance if response else outcome.detail.get("provenance", {})
                )
                derived = (provenance or {}).get("derived", {})
                cost = derived.get("reported_cost")
                valid_cost = (
                    not isinstance(cost, bool)
                    and isinstance(cost, (int, float))
                    and math.isfinite(cost)
                    and cost >= 0
                )
                charge = 0 if outcome.from_cache else cost if valid_cost else reservation
                provider_failure = outcome.state.value == "provider_error" and response is None
                problem = (
                    response is None
                    or (not outcome.from_cache and not valid_cost)
                    or outcome.state.value != "responded"
                    or derived.get("served_model") not in cfg["accepted_served_models"]
                    or derived.get("finish_reason") not in ("stop", "length", "max_tokens")
                    or (provenance or {}).get("provider_options_sent")
                    != config["effective_provider_options"]
                    or charge > reservation
                    or (
                        response is not None
                        and (
                            response.input_tokens < 0
                            or response.output_tokens < 0
                            or response.input_tokens > cfg["max_input_tokens"]
                            or response.output_tokens
                            > cfg["max_tokens"] + profile.max_tokens_headroom
                        )
                    )
                )
                if provider_failure:
                    # No candidate is exported. Keep unknown charges fully reserved.
                    problem = charge > reservation
                # Nonfinite provider metadata must not prevent journaling the paid response.
                safe_provenance = json.loads(json.dumps(provenance), parse_constant=lambda _: None)
                completion = dict(
                    event="completed",
                    request_id=rid,
                    response_text=response.text if response else None,
                    provenance=safe_provenance,
                    state=outcome.state.value,
                    outcome_reason=outcome.reason_code,
                    outcome_detail=json.loads(
                        json.dumps(outcome.detail), parse_constant=lambda _: None
                    ),
                    cost_unconfirmed=not outcome.from_cache and not valid_cost,
                    input_tokens=response.input_tokens if response else None,
                    output_tokens=response.output_tokens if response else None,
                    from_cache=outcome.from_cache,
                    charged_usd=charge,
                    latency_s=0.0
                    if outcome.from_cache
                    else response.latency_s
                    if response
                    else 0.0,
                    accounting_halt=bool(problem),
                )
                _append(journal, completion)
                completions[rid] = completion
                spent += charge
                if problem:
                    raise CollectionHalt("cost or provenance requires reconciliation")
                if provider_failure:
                    halted = "provider_error"
                    break
            completion = completions[rid]
            if completion["state"] in ("rate_limited", "provider_error", "routing_refused"):
                continue
            if rid not in verdicts:
                finish = (completion["provenance"] or {}).get("derived", {}).get("finish_reason")
                verdict = (
                    dict(accepted=False, reason="truncated", code=None)
                    if finish in ("length", "max_tokens")
                    else validator(row, completion["response_text"])
                )
                if not isinstance(verdict, dict) or type(verdict.get("accepted")) is not bool:
                    raise CollectionHalt("invalid validator result")
                entry = dict(event="validated", request_id=rid, **verdict)
                _append(journal, entry)
                verdicts[rid] = entry
            if verdicts[rid]["accepted"]:
                accepted[row["id"]] = dict(
                    **row,
                    prompt=reservations[rid]["prompt"],
                    completion=verdicts[rid]["code"],
                    system_prompt=TEACHER_SYSTEM_PROMPT,
                    teacher_response=completion["response_text"],
                    label="verified_against_oracle",
                )
                break
        if halted:
            break
    temporary = out / "accepted.jsonl.tmp"
    temporary.write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in accepted.values()),
        encoding="utf-8",
    )
    temporary.replace(out / "accepted.jsonl")
    summary = dict(
        accepted=len(accepted),
        target_count=cfg["target_count"],
        complete=len(accepted) >= cfg["target_count"],
        calls=len(reservations),
        actual_usd=sum(
            e["charged_usd"] for e in completions.values() if not e.get("cost_unconfirmed")
        ),
        reserved_unconfirmed_usd=sum(
            e["charged_usd"] for e in completions.values() if e.get("cost_unconfirmed")
        ),
        budget_accounted_usd=spent,
        rate_limited_calls=sum(e["state"] == "rate_limited" for e in completions.values()),
        cache_hits=sum(e["from_cache"] for e in completions.values()),
        halted=halted,
        rejected=sum(not e["accepted"] for e in verdicts.values()),
        input_tokens=sum(e["input_tokens"] or 0 for e in completions.values()),
        output_tokens=sum(e["output_tokens"] or 0 for e in completions.values()),
        accepted_by_skill_group={
            group: sum(r["skill_group"] == group for r in accepted.values())
            for group in sorted({r["skill_group"] for r in rows})
        },
        rejection_reasons={
            reason: sum(e.get("reason") == reason for e in verdicts.values())
            for reason in sorted({e.get("reason") for e in verdicts.values() if e.get("reason")})
        },
    )
    by_id = {row["id"]: row for row in rows}
    per_group = {}
    for group in sorted({row["skill_group"] for row in rows}):
        selected = [
            e
            for rid, e in completions.items()
            if by_id[reservations[rid]["row_id"]]["skill_group"] == group
        ]
        per_group[group] = dict(
            accepted=sum(row["skill_group"] == group for row in accepted.values()),
            requests=len(selected),
            api_calls=sum(not e["from_cache"] for e in selected),
            input_tokens=sum(e["input_tokens"] or 0 for e in selected),
            output_tokens=sum(e["output_tokens"] or 0 for e in selected),
            cost_usd=sum(e["charged_usd"] for e in selected if not e.get("cost_unconfirmed")),
            reserved_unconfirmed_usd=sum(
                e["charged_usd"] for e in selected if e.get("cost_unconfirmed")
            ),
            latency_s=sum(e.get("latency_s", 0) for e in selected),
            truncated=sum(
                (e.get("provenance") or {}).get("derived", {}).get("finish_reason")
                in ("length", "max_tokens")
                for e in selected
            ),
        )
    lengths = [len(row["completion"]) for row in accepted.values()]
    summary.update(
        per_skill_group=per_group,
        api_calls=sum(not e["from_cache"] for e in completions.values()),
        latency_s=sum(e.get("latency_s", 0) for e in completions.values()),
        accepted_sha256=hashlib.sha256((out / "accepted.jsonl").read_bytes()).hexdigest(),
        completion_characters=dict(
            min=min(lengths) if lengths else None,
            max=max(lengths) if lengths else None,
            mean=sum(lengths) / len(lengths) if lengths else None,
        ),
    )
    (out / "collection_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    return summary
