"""Short offline GPU smoke; never trains or uses benchmark prompts."""

import argparse
import json
import tempfile
import time
import traceback
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--weights", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    start = time.perf_counter()
    client = None
    report = dict(kind="local_smoke", training=False)
    try:
        import torch

        from qcagent.llm.transformers_client import TransformersClient

        torch.cuda.reset_peak_memory_stats()
        with tempfile.TemporaryDirectory() as cache:
            client = TransformersClient(
                args.weights, context_length=1024, max_new_tokens=16, cache_dir=Path(cache)
            )
            response = client.generate(
                system="You are a helpful assistant.",
                prompt="Reply with only OK.",
                seed=1,
                max_tokens=16,
            )
        report.update(
            status="passed",
            response=response.model_dump(),
            cache_hit=client.last_call_cache_hit,
            device=torch.cuda.get_device_name(),
            cuda=torch.version.cuda,
            peak_allocated_bytes=torch.cuda.max_memory_allocated(),
        )
    except Exception as exc:
        report.update(status="failed", error=str(exc), traceback=traceback.format_exc())
    finally:
        if client is not None:
            client.close()
        report["elapsed_s"] = time.perf_counter() - start
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report), flush=True)
    if report["status"] != "passed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
