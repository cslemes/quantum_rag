"""Hash-bound local planner inference, isolated from the FastEmbed environment."""

import argparse
import hashlib
import json
import re
from pathlib import Path


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save(path, value):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(
        json.dumps(value, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8", newline="\n"
    )
    temporary.replace(path)


def prepare(prepared, source, review, review_sha256, output):
    # Import application-only dependencies only in the application environment.
    from bench.composition.main_export import _validate
    from qcagent.nodes.planner import PLANNER_SYSTEM_PROMPT

    prepared, source, output = map(Path, (prepared, source, output))
    rows, split = _validate(prepared, source, review, review_sha256)
    if output.exists():
        raise ValueError("Workload output must be new")
    output.mkdir(parents=True)
    # Longest statement first provides a deterministic capacity smoke without benchmark use.
    requests = [
        {
            "id": r["id"],
            "system": PLANNER_SYSTEM_PROMPT,
            "prompt": r["statement"],
            "seed": 1,
            "max_tokens": 2048,
        }
        for r in sorted(rows, key=lambda r: (-len(r["statement"]), r["id"]))
    ]
    (output / "requests.jsonl").write_text(
        "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in requests),
        encoding="utf-8",
        newline="\n",
    )
    manifest = {
        "count": len(rows),
        "requests_sha256": sha(output / "requests.jsonl"),
        "source_manifest_sha256": sha(source / "manifest.json"),
        "original_split_sha256": sha(prepared / "split.json"),
        "deficit_review_sha256": review_sha256,
        "effective_split": split,
        "planner_system_sha256": digest(PLANNER_SYSTEM_PROMPT),
        "implementation_sha256": sha(__file__),
    }
    save(output / "manifest.json", manifest)
    return manifest


def run(workload, output, client, limit=None):
    workload, output = Path(workload), Path(output)
    manifest = read(workload / "manifest.json")
    if sha(workload / "requests.jsonl") != manifest["requests_sha256"]:
        raise ValueError("Workload request hash mismatch")
    requests = [
        json.loads(s)
        for s in (workload / "requests.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    if (
        len(requests) != manifest["count"]
        or len({r["id"] for r in requests}) != len(requests)
        or any(not re.fullmatch(r"[A-Za-z0-9_-]+", r["id"]) for r in requests)
    ):
        raise ValueError("Invalid workload IDs/count")
    if limit is not None and limit <= 0:
        raise ValueError("Limit must be positive")
    runtime = json.loads(json.dumps(client.response_identity()))
    if not runtime:
        raise ValueError("Missing runtime identity")
    identity = {
        "runtime": runtime,
        "workload_sha256": sha(workload / "manifest.json"),
        "implementation_sha256": sha(__file__),
    }
    output.mkdir(parents=True, exist_ok=True)
    lock = output / "run.lock"
    with lock.open("x"):
        pass
    try:
        binding = output / "identity.json"
        if binding.exists():
            if read(binding) != identity:
                raise ValueError("Runtime/workload identity differs from existing run")
        else:
            if any(p.name != "run.lock" for p in output.iterdir()):
                raise ValueError("Unbound nonempty output")
            save(binding, identity)
        completed = 0
        for request in requests[:limit]:
            ident = request["id"]
            path = output / f"{ident}.json"
            request_hash = digest(request)
            if path.exists():
                receipt = read(path)
                if (
                    receipt.get("request_sha256") != request_hash
                    or receipt.get("identity_sha256") != digest(identity)
                    or receipt.get("response_sha256") != digest(receipt.get("response"))
                ):
                    raise ValueError("Existing receipt does not match workload/identity")
            else:
                args = {k: v for k, v in request.items() if k != "id"}
                response = client.generate(**args).model_dump(mode="json")
                if client.response_identity() != runtime:
                    raise ValueError("Runtime identity changed during inference")
                save(
                    path,
                    {
                        "id": ident,
                        "request_sha256": request_hash,
                        "identity_sha256": digest(identity),
                        "response": response,
                        "response_sha256": digest(response),
                    },
                )
            completed += 1
            print(
                json.dumps({"completed": completed, "total": len(requests), "id": ident}),
                flush=True,
            )
        if sha(workload / "manifest.json") != identity["workload_sha256"]:
            raise ValueError("Workload manifest changed during inference")
        if sha(workload / "requests.jsonl") != manifest["requests_sha256"]:
            raise ValueError("Workload requests changed during inference")
        summary = {
            "completed": completed,
            "total": len(requests),
            "complete": completed == len(requests),
            "identity_sha256": digest(identity),
        }
        save(output / "summary.json", summary)
        return summary
    finally:
        lock.unlink()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workload", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--weights", type=Path, required=True)
    parser.add_argument("--weights-sha256")
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    from qcagent.llm.transformers_client import TransformersClient

    client = TransformersClient(
        args.weights,
        expected_sha256=args.weights_sha256,
        context_length=16384,
        max_new_tokens=2048,
        cache_dir=args.out.parent / "planner-cache",
    )
    try:
        print(json.dumps(run(args.workload, args.out, client, args.limit)), flush=True)
    finally:
        client.close()


if __name__ == "__main__":
    main()
