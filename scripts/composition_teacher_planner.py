"""The teacher answers the planner's requests, so the 1.5B planner can be distilled.

Why (2026-11-24): the base 1.5B planner rejected 1373 of the 2399 teacher-accepted composition
requests; 864 of those rejections say the statement gives no qubit count, while every statement
opens with "defina qc com exatamente N qubits". The goal is the smallest model, so the planner is
trained, not replaced.

`run` replays the SAME workload the base planner answered (results/composition-main-planner-
workload-v1: PLANNER_SYSTEM_PROMPT, the statement, seed 1, max_tokens 2048) through
bench.composition.planner_batch.run, so the receipts have the exact format that
bench.composition.main_prompt_runtime consumes. The teacher is called through call_teacher (the
distillable flag and the served model are checked on every response); any non-conforming answer
halts the run, and the run resumes from its receipts.

`audit` parses every receipt with the planner's own parser and checks it against the request:
satisfiable, and an integer n_qubits requirement equal to the request's width.
"""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from bench.composition.planner_batch import run
from qcagent.distill.teacher import TeacherState, call_teacher
from qcagent.llm.profiles import build_client, get_profile
from qcagent.nodes.planner import _extracted_n_qubits, _parse_planner_response

PROFILE = "teacher-deepseek-v4.1-flash-1017"
WORKLOAD = Path("results/composition-main-planner-workload-v1")
OUTPUT = Path("results/composition-main-planner-teacher-responses-v1")
REQUESTS = Path("bench/composition/main-ready-v1/requests.jsonl")


def _digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


class TeacherPlanner:
    """planner_batch client: generate() + response_identity(), with a hard spend cap."""

    def __init__(self, cap_usd: float):
        self.inner = build_client(get_profile(PROFILE))
        self.cap_usd = cap_usd
        self.spent_usd = 0.0
        self._identity = {
            "planner_teacher_profile": PROFILE,
            "planner_teacher_identity_sha256": _digest(self.inner.response_identity()),
        }

    def response_identity(self):
        return dict(self._identity)

    def generate(self, *, system, prompt, seed, max_tokens):
        if self.spent_usd >= self.cap_usd:
            raise SystemExit(f"spend cap reached: {self.spent_usd:.4f} USD")
        out = call_teacher(
            self.inner, statement_id="planner", system=system, prompt=prompt, seed=seed,
            max_tokens=max_tokens,
        )
        if out.state is not TeacherState.RESPONDED or out.served_model_differs:
            raise SystemExit(f"teacher did not conform: {out.state} {out.reason_code} {out.detail}")
        response = out.response
        if not out.from_cache:
            self.spent_usd += float(response.cost_usd or 0.0)
        provenance = dict(response.provenance or {})
        provenance.update(self._identity)
        return response.model_copy(update={"provenance": provenance})


def warm(client: TeacherPlanner, workers: int) -> None:
    """Fill the client's response cache in parallel; `run` then replays it in order.

    Same arguments as planner_batch.run sends, so the cache keys are identical. A failed item is
    logged and left for `run`, which calls it live and halts if it fails again.
    """
    import threading
    from concurrent.futures import ThreadPoolExecutor, as_completed

    requests = [json.loads(s) for s in (WORKLOAD / "requests.jsonl").read_text("utf-8").splitlines()]
    todo = [r for r in requests if not (OUTPUT / f"{r['id']}.json").exists()]
    lock, done, failed = threading.Lock(), 0, 0
    local = threading.local()  # the client records cache hits on itself: one per thread

    def one(r):
        args = {k: v for k, v in r.items() if k != "id"}
        with lock:
            if client.spent_usd >= client.cap_usd:
                raise RuntimeError("cap")
        if not hasattr(local, "inner"):
            local.inner = build_client(get_profile(PROFILE))
        out = call_teacher(local.inner, statement_id=r["id"], **args)
        if out.state is not TeacherState.RESPONDED or out.served_model_differs:
            raise RuntimeError(f"{out.state} {out.reason_code}")
        if not out.from_cache:
            with lock:
                client.spent_usd += float(out.response.cost_usd or 0.0)

    with ThreadPoolExecutor(workers) as pool:
        futures = {pool.submit(one, r): r["id"] for r in todo}
        for f in as_completed(futures):
            try:
                f.result()
                done += 1
            except Exception as exc:  # noqa: BLE001 - logged, retried live by `run`
                failed += 1
                print(json.dumps({"warm_failed": futures[f], "error": str(exc)[:200]}), flush=True)
            if (done + failed) % 50 == 0:
                print(json.dumps({"warmed": done, "failed": failed, "of": len(todo),
                                  "spent_usd": round(client.spent_usd, 4)}), flush=True)
    print(json.dumps({"warmed": done, "failed": failed, "of": len(todo),
                      "spent_usd": round(client.spent_usd, 4)}), flush=True)


def audit(output: Path) -> dict:
    requests = {r["id"]: r for r in map(json.loads, REQUESTS.read_text("utf-8").splitlines())}
    status, cost, finish = Counter(), 0.0, Counter()
    bad = {}
    for path in sorted(output.glob("*_*.json")):
        receipt = json.loads(path.read_text("utf-8"))
        response = receipt["response"]
        cost += float(response.get("cost_usd") or 0.0)
        finish[str((response.get("provenance") or {}).get("finish_reason"))] += 1
        want = int(requests[receipt["id"]]["n_qubits"])
        try:
            ok, reason, reqs = _parse_planner_response(response["text"])
        except Exception as exc:  # noqa: BLE001 - every parse failure is a verdict
            status["unparseable"] += 1
            bad[receipt["id"]] = f"unparseable: {exc}"[:200]
            continue
        if not ok:
            status["rejected"] += 1
            bad[receipt["id"]] = f"rejected: {reason}"
        elif _extracted_n_qubits(reqs) != want:
            status["wrong_n_qubits"] += 1
            bad[receipt["id"]] = f"n_qubits {_extracted_n_qubits(reqs)} != {want}"
        else:
            status["ok"] += 1
    report = {"receipts": sum(status.values()), "status": dict(status), "finish": dict(finish),
              "cost_usd_recorded": round(cost, 6), "bad": bad}
    (output / "audit.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), "utf-8")
    return report


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=("run", "audit"))
    p.add_argument("--cap-usd", type=float, default=8.0)
    p.add_argument("--limit", type=int)
    p.add_argument("--warm-workers", type=int, default=0, help="parallel cache fill before run")
    a = p.parse_args()
    if a.action == "run":
        client = TeacherPlanner(a.cap_usd)
        if a.warm_workers:
            warm(client, a.warm_workers)
        try:
            print(json.dumps(run(WORKLOAD, OUTPUT, client, limit=a.limit)))
        finally:
            print(json.dumps({"spent_usd_this_process": round(client.spent_usd, 6)}))
    report = audit(OUTPUT)
    print(json.dumps({k: v for k, v in report.items() if k != "bad"}))


if __name__ == "__main__":
    main()
