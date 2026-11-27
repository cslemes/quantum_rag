"""Offline capacity probe. Synthetic text only; never a benchmark result."""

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
    report = dict(
        kind="context_capacity_probe",
        context_length=16384,
        max_new_tokens=2048,
        training=False,
        cases=[],
    )
    client = None
    try:
        import torch

        from qcagent.llm.transformers_client import TransformersClient

        with tempfile.TemporaryDirectory() as cache:
            client = TransformersClient(args.weights, cache_dir=Path(cache))
            model, tokenizer, _ = client._get_backend()
            system = "You are a helpful assistant."

            def prompt(repeats):
                return (
                    "Reference text follows.\n"
                    + "The item is zero.\n" * repeats
                    + "\nReply only OK."
                )

            def encode(text):
                return tokenizer.apply_chat_template(
                    [dict(role="system", content=system), dict(role="user", content=text)],
                    add_generation_prompt=True,
                    return_tensors="pt",
                    return_dict=True,
                )

            longest = None
            for target in (4096, 8192, 14336):
                per_line = len(tokenizer.encode("The item is zero.\n", add_special_tokens=False))
                low, high = 0, target // max(1, per_line)
                while low < high:
                    middle = (low + high + 1) // 2
                    if encode(prompt(middle))["input_ids"].shape[1] <= target:
                        low = middle
                    else:
                        high = middle - 1
                text = prompt(low)
                torch.cuda.reset_peak_memory_stats()
                start = time.perf_counter()
                response = client.generate(system=system, prompt=text, seed=1, max_tokens=2048)
                item = dict(
                    target_input_tokens=target,
                    input_tokens=response.input_tokens,
                    output_tokens=response.output_tokens,
                    finish=response.provenance["finish_reason"],
                    cache_hit=client.last_call_cache_hit,
                    elapsed_s=time.perf_counter() - start,
                    peak_allocated_bytes=torch.cuda.max_memory_allocated(),
                    peak_reserved_bytes=torch.cuda.max_memory_reserved(),
                )
                report["cases"].append(item)
                print(json.dumps(item), flush=True)
                longest = text
            # This deliberately suppresses early stopping to test worst-case KV growth.
            # It is capacity-only, separate from the natural-stopping client above.
            inputs = {key: value.to("cuda") for key, value in encode(longest).items()}
            torch.cuda.reset_peak_memory_stats()
            start = time.perf_counter()
            with torch.inference_mode():
                result = model.generate(
                    **inputs, do_sample=False, num_beams=1, min_new_tokens=2048, max_new_tokens=2048
                )
            report["forced_capacity"] = dict(
                input_tokens=inputs["input_ids"].shape[1],
                output_tokens=result.shape[1] - inputs["input_ids"].shape[1],
                min_new_tokens=2048,
                evaluation_result=False,
                elapsed_s=time.perf_counter() - start,
                peak_allocated_bytes=torch.cuda.max_memory_allocated(),
                peak_reserved_bytes=torch.cuda.max_memory_reserved(),
            )
            if report["forced_capacity"]["output_tokens"] != 2048:
                raise RuntimeError("Capacity probe stopped before reaching its output budget")
            report.update(
                status="passed",
                identity=client.response_identity(),
                device=torch.cuda.get_device_name(),
                cuda=torch.version.cuda,
            )
    except Exception as exc:
        report.update(status="failed", error=str(exc), traceback=traceback.format_exc())
    finally:
        if client is not None:
            client.close()
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(report), flush=True)
    if report["status"] != "passed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
