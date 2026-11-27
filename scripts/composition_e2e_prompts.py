"""End-to-end attempt-1 prompts: a model's OWN planner answers -> planner node -> retriever.

The generator validation (scripts/composition_val_generate.py --role generator) feeds prompts
rendered from the TEACHER planner's requirements. This script renders them from the planner
answers of the model under test (runs/<run>/eval/plan-*.jsonl, generated on the workload
requests: PLANNER_SYSTEM_PROMPT, the statement, greedy), through the same path the pipeline uses:
make_planner_node (parse, width recovery, assertion and capacity checks; max_qubits 8, seed 1 as
in main_prompt_runtime) and the live retriever on the pinned Qdrant index (verified in full
before and after), then qcagent.distill.export.attempt1_messages.

Every statement of the validation population is in the denominator: a planner refusal or an
empty retrieval is written as a deficit and counted as a failure by the judge.

Output (--out, new directory):
  prompts.jsonl  {"id","schema_id","messages"} per rendered statement
  split.json     {"train": [], "validation": [rendered ids]} for composition_val_generate.py
  deficits.json  {id: reason}
  manifest.json  hashes of inputs and outputs
"""

import argparse
import hashlib
import json
from pathlib import Path

from bench.composition.main_prompt_runtime import verify_index
from bench.composition.planner_batch import read, sha
from qcagent.distill.export import attempt1_messages
from qcagent.llm.base import LLMResponse
from qcagent.nodes.planner import PLANNER_SYSTEM_PROMPT, make_planner_node


class AnswerReplay:
    """Returns the recorded planner answer for exactly the workload request it answered."""

    def __init__(self, answers: dict[str, str], workload: dict[str, dict]):
        self._by_prompt = {}
        for ident, text in answers.items():
            req = workload[ident]
            if req["system"] != PLANNER_SYSTEM_PROMPT:
                raise ValueError("workload system prompt differs from the planner node's")
            self._by_prompt[req["prompt"]] = text

    def generate(self, *, system, prompt, seed, max_tokens):
        if system != PLANNER_SYSTEM_PROMPT or prompt not in self._by_prompt:
            raise ValueError("unrecorded planner request")
        return LLMResponse(
            text=self._by_prompt[prompt], input_tokens=0, output_tokens=0, cost_usd=0.0,
            latency_s=0.0, model_id="replay",
        )

    def response_identity(self):
        return {"replay": True}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--answers", type=Path, required=True, help="plan-*.jsonl of the model under test")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--population", default="results/composition-main-training-v3/population-split.json")
    p.add_argument("--workload", default="results/composition-main-planner-workload-v1/requests.jsonl")
    p.add_argument("--requests", default="bench/composition/main-ready-v1/requests.jsonl")
    p.add_argument("--pin", type=Path, default=Path("results/composition-main-retrieval-pin-v1/manifest.json"))
    p.add_argument("--qdrant-url", default="http://qdrant:6333")
    a = p.parse_args()
    if a.out.exists():
        raise SystemExit("output must be new")

    from qdrant_client import QdrantClient

    from qcagent.nodes.retriever import make_retriever_node
    from qcagent.retrieval.embedding import PINNED_MODEL_REVISIONS, FastEmbedEmbedder

    val = json.loads(Path(a.population).read_text("utf-8"))["validation"]
    workload = {r["id"]: r for r in map(json.loads, Path(a.workload).read_text("utf-8").splitlines())}
    requests = {r["id"]: r for r in map(json.loads, Path(a.requests).read_text("utf-8").splitlines())}
    answers = {
        g["id"]: g["text"]
        for g in map(json.loads, a.answers.read_text("utf-8").splitlines())
        if g["id"] in set(val)
    }
    if set(answers) != set(val):
        raise SystemExit(f"answers cover {len(answers)} of {len(val)} validation statements")

    pin = read(a.pin)
    if pin["embedding_revisions"] != PINNED_MODEL_REVISIONS:
        raise SystemExit("embedding revisions differ from the retrieval pin")
    client = QdrantClient(url=a.qdrant_url)
    try:
        if client.info().version != "1.12.4":
            raise SystemExit("Qdrant server version must remain 1.12.4")
        verify_index(client, pin, full=True)
        planner = make_planner_node(AnswerReplay(answers, workload), max_qubits=8, seed=1)
        retriever = make_retriever_node(client, FastEmbedEmbedder())
        rendered, deficits = [], {}
        for ident in val:
            messages, reason = attempt1_messages(workload[ident]["prompt"], ident, planner, retriever)
            if messages is None:
                deficits[ident] = reason
                continue
            rendered.append({"id": ident, "schema_id": requests[ident]["schema_id"], "messages": messages})
        verify_index(client, pin, full=True)
    finally:
        client.close()

    a.out.mkdir(parents=True)
    with (a.out / "prompts.jsonl").open("w", encoding="utf-8", newline="\n") as sink:
        for r in rendered:
            sink.write(json.dumps(r, ensure_ascii=False) + "\n")
    (a.out / "split.json").write_text(
        json.dumps({"train": [], "validation": [r["id"] for r in rendered]}, indent=1), "utf-8"
    )
    (a.out / "deficits.json").write_text(json.dumps(deficits, indent=1), "utf-8")
    manifest = {
        "answers": str(a.answers),
        "answers_sha256": sha(a.answers),
        "population_sha256": sha(Path(a.population)),
        "workload_sha256": sha(Path(a.workload)),
        "pin_sha256": sha(a.pin),
        "points_sha256": pin["points_sha256"],
        "implementation_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "statements": len(val),
        "rendered": len(rendered),
        "deficits": len(deficits),
        "prompts_sha256": sha(a.out / "prompts.jsonl"),
        "split_sha256": sha(a.out / "split.json"),
    }
    (a.out / "manifest.json").write_text(json.dumps(manifest, indent=1), "utf-8")
    print(json.dumps(manifest, indent=1))


if __name__ == "__main__":
    main()
