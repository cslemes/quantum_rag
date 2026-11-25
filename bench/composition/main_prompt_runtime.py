"""Live retriever export using immutable, verified local base-planner replies."""

import argparse
import hashlib
import importlib.metadata
import json
import re
from pathlib import Path

from bench.composition.main_export import _validate, export
from bench.composition.planner_batch import digest, read, sha
from qcagent.llm.base import LLMResponse
from qcagent.nodes.planner import PLANNER_SYSTEM_PROMPT, make_planner_node


class PlannerReplay:
    """Exact-request-only playback; all receipts are verified then held in memory."""

    def __init__(self, workload, responses):
        workload, responses = Path(workload), Path(responses)
        manifest = read(workload / "manifest.json")
        binding = read(responses / "identity.json")
        summary = read(responses / "summary.json")
        if (responses / "run.lock").exists() or summary.get("complete") is not True:
            raise ValueError("Planner batch must be complete and unlocked")
        if binding["workload_sha256"] != sha(workload / "manifest.json") or manifest[
            "requests_sha256"
        ] != sha(workload / "requests.jsonl"):
            raise ValueError("Planner workload hash mismatch")
        requests = [
            json.loads(s)
            for s in (workload / "requests.jsonl").read_text(encoding="utf-8").splitlines()
        ]
        if (
            summary.get("identity_sha256") != digest(binding)
            or summary.get("completed") != len(requests)
            or summary.get("total") != len(requests)
            or manifest["count"] != len(requests)
        ):
            raise ValueError("Planner summary does not cover complete workload")
        self.requests = {}
        self._replies = {}
        receipt_hashes = {}
        for request in requests:
            ident = request["id"]
            if not re.fullmatch(r"[A-Za-z0-9_-]+", ident) or ident in self.requests:
                raise ValueError("Invalid or duplicate request ID")
            path = responses / f"{ident}.json"
            raw = path.read_bytes()
            receipt = json.loads(raw)
            if (
                receipt.get("id") != ident
                or receipt.get("request_sha256") != digest(request)
                or receipt.get("identity_sha256") != digest(binding)
                or receipt.get("response_sha256") != digest(receipt.get("response"))
            ):
                raise ValueError("Planner receipt integrity mismatch")
            response = LLMResponse.model_validate(receipt["response"])
            if any((response.provenance or {}).get(k) != v for k, v in binding["runtime"].items()):
                raise ValueError("Planner receipt runtime provenance mismatch")
            args = {k: v for k, v in request.items() if k != "id"}
            key = digest(args)
            if key in self._replies:
                raise ValueError("Duplicate generation request")
            self.requests[ident] = request
            self._replies[key] = response
            receipt_hashes[ident] = hashlib.sha256(raw).hexdigest()
        self.manifest = manifest
        self._identity = {
            "runtime": binding["runtime"],
            "batch_identity_sha256": digest(binding),
            "receipts_sha256": digest(receipt_hashes),
            "workload_sha256": sha(workload / "manifest.json"),
            "replay_implementation_sha256": sha(__file__),
        }

    def response_identity(self):
        return json.loads(json.dumps(self._identity))

    def generate(self, **kwargs):
        key = digest(kwargs)
        if key not in self._replies:
            raise ValueError("Unrecorded planner request; live fallback prohibited")
        return self._replies[key].model_copy(deep=True)


def verify_index(client, pin, *, full):
    from qcagent.retrieval.index import COLLECTION

    info = client.get_collection(COLLECTION)
    if (
        pin["collection"] != COLLECTION
        or info.points_count != pin["point_count"]
        or info.config.model_dump(mode="json") != pin["collection_config"]
    ):
        raise ValueError("Retrieval collection metadata differs from pin")
    if full:
        points, offset = [], None
        while True:
            page, offset = client.scroll(
                COLLECTION, offset=offset, limit=256, with_payload=True, with_vectors=True
            )
            points.extend(p.model_dump(mode="json") for p in page)
            if offset is None:
                break
        points.sort(key=lambda p: str(p["id"]))
        raw = json.dumps(points, sort_keys=True, separators=(",", ":")).encode()
        if hashlib.sha256(raw).hexdigest() != pin["points_sha256"]:
            raise ValueError("Retrieval index contents differ from pin")


def execute(prepared, source, workload, responses, pin_path, review, review_sha256, output, url):
    from qdrant_client import QdrantClient

    from qcagent.nodes.retriever import make_retriever_node
    from qcagent.retrieval.embedding import PINNED_MODEL_REVISIONS, FastEmbedEmbedder

    prepared, source = Path(prepared), Path(source)
    rows, split = _validate(prepared, source, review, review_sha256)
    replay = PlannerReplay(workload, responses)
    manifest = replay.manifest
    if (
        manifest.get("source_manifest_sha256") != sha(source / "manifest.json")
        or manifest.get("original_split_sha256") != sha(prepared / "split.json")
        or manifest.get("deficit_review_sha256") != review_sha256
        or manifest.get("effective_split") != split
        or set(replay.requests) != {r["id"] for r in rows}
    ):
        raise ValueError("Planner workload is not bound to these validated candidates")
    for row in rows:
        expected = {
            "id": row["id"],
            "system": PLANNER_SYSTEM_PROMPT,
            "prompt": row["statement"],
            "seed": 1,
            "max_tokens": 2048,
        }
        if replay.requests[row["id"]] != expected:
            raise ValueError("Planner workload changed the original task or generation settings")
    pin = read(pin_path)
    if pin["embedding_revisions"] != PINNED_MODEL_REVISIONS:
        raise ValueError("Embedding revisions differ from retrieval pin")
    client = QdrantClient(url=url)
    try:
        server_version = client.info().version
        if server_version != "1.12.4":
            raise ValueError("Qdrant server version must remain 1.12.4")
        verify_index(client, pin, full=True)
        embedder = FastEmbedEmbedder()
        retrieval_identity = {
            "points_sha256": pin["points_sha256"],
            "pin_manifest_sha256": sha(pin_path),
            "server_version": server_version,
            "config_sha256": digest(pin["collection_config"]),
            "embedding_revisions": PINNED_MODEL_REVISIONS,
            "libs": {
                p: importlib.metadata.version(p)
                for p in ("fastembed", "qdrant-client", "onnxruntime")
            },
        }

        def identity():
            verify_index(client, pin, full=False)
            return {"planner": replay.response_identity(), "retriever": retrieval_identity}

        retriever = make_retriever_node(client, embedder)
        count = 0

        def logged_retriever(state):
            nonlocal count
            result = retriever(state)
            count += 1
            print(
                json.dumps(
                    {
                        "retrieved": count,
                        "id": state["task_id"],
                        "chunks": len(result.get("chunks", [])),
                    }
                ),
                flush=True,
            )
            return result

        report = export(
            prepared,
            source,
            output,
            planner=make_planner_node(replay, max_qubits=8, seed=1),
            retriever=logged_retriever,
            identity=identity,
            deficit_review=review,
            deficit_review_sha256=review_sha256,
            before_publish=lambda: verify_index(client, pin, full=True),
        )
        print(
            json.dumps({k: v for k, v in report.items() if k not in ("deficits", "environment")}),
            flush=True,
        )
        return report
    finally:
        client.close()


def main():
    parser = argparse.ArgumentParser()
    for name in ("prepared", "source", "workload", "responses", "pin", "review", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--review-sha256", required=True)
    parser.add_argument("--qdrant-url", default="http://qdrant:6333")
    args = parser.parse_args()
    execute(
        args.prepared,
        args.source,
        args.workload,
        args.responses,
        args.pin,
        args.review,
        args.review_sha256,
        args.out,
        args.qdrant_url,
    )


if __name__ == "__main__":
    main()
