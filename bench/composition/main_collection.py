"""Main-schema evaluation and durable experiment-wide budget allocations."""

import io
import json
import math
import os
import time
from decimal import Decimal
from pathlib import Path

from qiskit import qpy
from qiskit.quantum_info import Operator

from bench.composition.channels import channel_matches
from bench.composition.collection import CollectionHalt, collect_pilot
from bench.composition.main_actions import expected_main_action
from bench.composition.main_requests import validate_public_request
from qcagent.nodes.generator import _extract_code
from qcagent.validators.sandbox import WorkerPool
from qcagent.validators.static import check_static
from qcagent.validators.subspace import equivalent_subspace


def validate_main_completion(row, text, pool=None):
    expected = expected_main_action(row)  # Reject unknown/invalid contracts before execution.
    if pool is None:
        with WorkerPool(size=1) as workers:
            return validate_main_completion(row, text, workers)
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
            accepted = channel_matches(circuit, row["valid_inputs"], expected)
        except Exception as exc:
            raise CollectionHalt("main channel evaluator failed") from exc
    else:
        accepted = equivalent_subspace(actual, expected)
    return dict(verdict, accepted=accepted, reason=None if accepted else "analytic_mismatch")


def _amount(value):
    if isinstance(value, bool):
        raise ValueError("Invalid budget amount")
    result = Decimal(str(value))
    if not result.is_finite() or result < 0:
        raise ValueError("Invalid budget amount")
    return result


def _save(path, value):
    temporary = path.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)


class GlobalBudget:
    """Exclusive allocations survive crashes; unclosed grants stay fully reserved.

    A batch cannot spend another batch's allocation. Settling a terminal batch
    releases only its unused allocation. Original pilot costs remain immutable.
    """

    def __init__(self, folder, *, baseline, ceiling=10):
        self.folder = Path(folder)
        self.initial = {
            "ceiling": str(_amount(ceiling)),
            "baseline": {k: str(_amount(v)) for k, v in sorted(baseline.items())},
        }
        if not 0 < _amount(ceiling) <= 10:
            raise ValueError("Global ceiling must be positive and at most USD 10")
        self.state = None

    def __enter__(self):
        self.folder.mkdir(parents=True, exist_ok=True)
        self.lock = self.folder / "budget.lock"
        try:
            descriptor = os.open(self.lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError as exc:
            raise CollectionHalt("global budget lock exists; reconcile first") from exc
        os.close(descriptor)
        try:
            self.path = self.folder / "budget.json"
            if self.path.exists():
                self.state = json.loads(self.path.read_text())
                if self.state["initial"] != self.initial:
                    raise CollectionHalt("immutable budget baseline changed")
            else:
                self.state = dict(initial=self.initial, batches={})
                _save(self.path, self.state)
            if self.available() < 0:
                raise CollectionHalt("global budget exceeded")
            return self
        except BaseException:
            self.lock.unlink()
            raise

    def __exit__(self, *args):
        self.state = None
        self.lock.unlink()

    def available(self):
        if self.state is None:
            raise CollectionHalt("budget must be locked")
        used = sum((_amount(v) for v in self.initial["baseline"].values()), Decimal(0))
        used += sum(
            (
                _amount(b["spent"] if b["closed"] else b["grant"])
                for b in self.state["batches"].values()
            ),
            Decimal(0),
        )
        return _amount(self.initial["ceiling"]) - used

    def allocate(self, name, row_ids, maximum):
        self.available()
        ids = sorted(row_ids)
        if not ids or len(ids) != len(set(ids)) or _amount(maximum) <= 0:
            raise ValueError("Unique requests and positive allocation required")
        batches = self.state["batches"]
        if name in batches:
            batch = batches[name]
            if batch["ids"] != ids or batch["closed"] or batch["maximum"] != str(_amount(maximum)):
                raise CollectionHalt("batch changed or already settled")
            return float(batch["grant"])
        if set(ids) & {i for b in batches.values() for i in b["ids"]}:
            raise CollectionHalt("request already allocated in another batch")
        grant = min(self.available(), _amount(maximum))
        if grant <= 0:
            raise CollectionHalt("global budget exhausted")
        batches[name] = dict(ids=ids, grant=str(grant), maximum=str(_amount(maximum)), closed=False)
        _save(self.path, self.state)
        return float(grant)

    def settle(self, name, spent):
        self.available()
        batch = self.state["batches"][name]
        amount = _amount(spent)
        if batch["closed"] or amount > _amount(batch["grant"]):
            raise CollectionHalt("invalid or excessive settlement; reconcile")
        batch.update(closed=True, spent=str(amount))
        _save(self.path, self.state)


def collect_main(
    rows,
    *,
    manifest,
    profile,
    out_dir,
    budget_dir,
    baseline,
    authorize_spend,
    client_factory,
    validator=None,
):
    if isinstance(authorize_spend, bool) or not isinstance(authorize_spend, (float, int)):
        raise ValueError("Explicit global authorization required")
    if not math.isfinite(authorize_spend) or not 0 < authorize_spend <= 10:
        raise ValueError("Global authorization exceeds approved USD 10 ceiling")
    rows = list(rows)
    for row in rows:
        validate_public_request(row)
    if manifest["max_attempts"] != 3 or manifest["max_calls"] != 3 * len(rows):
        raise ValueError("Main transport limits differ")
    if manifest["target_count"] != len(rows):
        raise ValueError("Main batch target differs")
    rates = manifest["price_upper_usd_per_mtok"]
    reservation = (
        manifest["max_input_tokens"] * rates[0]
        + (manifest["max_tokens"] + profile.max_tokens_headroom) * rates[1]
    ) / 1e6
    output = Path(out_dir).resolve()
    with GlobalBudget(budget_dir, baseline=baseline, ceiling=authorize_spend) as budget:
        grant = budget.allocate(
            str(output), [r["id"] for r in rows], reservation * manifest["max_calls"]
        )
        journal = output / "collection_journal.jsonl"
        if journal.exists():
            events = [json.loads(line) for line in journal.read_text().splitlines()]
            completed = [e for e in events if e["event"] == "completed"]
            if completed and completed[-1]["state"] in ("rate_limited", "provider_error"):
                if time.time() < journal.stat().st_mtime + 60:
                    raise CollectionHalt("wait at least 60 seconds before explicit refusal retry")
        # Existing collector reserves each transport durably and never retries an unknown outcome.
        result = collect_pilot(
            rows,
            manifest=manifest,
            profile=profile,
            out_dir=output,
            authorize_spend=grant,
            client_factory=client_factory,
            validator=validator or validate_main_completion,
        )
        events = (
            [json.loads(line) for line in journal.read_text().splitlines()]
            if journal.exists()
            else []
        )
        reserved = {e["request_id"]: e["row_id"] for e in events if e["event"] == "reserved"}
        accepted = [
            json.loads(line) for line in (output / "accepted.jsonl").read_text().splitlines()
        ]
        per_contract = {}
        for schema in sorted({r["schema_id"] for r in rows}):
            ids = {r["id"] for r in rows if r["schema_id"] == schema}
            calls = [
                e for e in events if e["event"] == "completed" and reserved[e["request_id"]] in ids
            ]
            per_contract[schema] = dict(
                target=len(ids),
                accepted=sum(r["id"] in ids for r in accepted),
                calls=len(calls),
                budget_accounted_usd=sum(e["charged_usd"] for e in calls),
                infrastructure_failures=sum(e["state"] != "responded" for e in calls),
            )
        terminal = result["halted"] not in ("rate_limited", "provider_error")
        remaining = budget.available()
        if terminal:
            remaining += _amount(grant) - _amount(result["budget_accounted_usd"])
        result = dict(
            result,
            experiment_ceiling_usd=authorize_spend,
            preparation_sha256=manifest.get("manifest_sha256"),
            batch_allocation_usd=grant,
            remaining_unallocated_usd=float(remaining),
            per_contract=per_contract,
        )
        # Save evidence before releasing unused allocation; crash replay is idempotent.
        _save(output / "main_summary.json", result)
        if terminal:
            budget.settle(str(output), result["budget_accounted_usd"])
        return result
