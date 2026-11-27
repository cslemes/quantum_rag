"""Prepare/check main collection offline, or explicitly execute a sealed batch."""

import argparse
import json
import sys
from pathlib import Path


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("prepare", "check", "collect"))
    parser.add_argument("--prepared", type=Path, required=True)
    parser.add_argument("--batch", choices=("calibration", "remainder"), default="calibration")
    parser.add_argument("--authorize-spend", type=float)
    parser.add_argument("--env-file", type=Path, default=Path(".env"))
    args = parser.parse_args(argv)
    if __package__ in (None, ""):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from bench.composition.main_preparation import ROOT, prepare_main, verify_main

    if args.mode == "prepare":
        result = prepare_main(args.prepared)
    else:
        manifest = verify_main(args.prepared)
        if args.mode == "check":
            result = dict(
                counts=manifest["counts"],
                offline_gates_complete=True,
                live_quote_required=True,
                ready_for_paid_collection=False,
            )
        else:
            if args.authorize_spend is None:
                parser.error("collect requires explicit --authorize-spend (global, at most 10)")
            from bench.composition.budget import check_live_quote, fetch_quote
            from bench.composition.main_collection import collect_main
            from bench.composition.main_preparation import batch_manifest
            from qcagent.llm.profiles import build_client, get_profile

            profile = get_profile(manifest["profile"]["name"])
            if profile.model_dump(mode="json") != manifest["profile"]:
                raise ValueError("Teacher profile changed")
            folder = ROOT / "results/composition-main-collection-v1"
            if args.batch == "remainder":
                from bench.composition.main_preparation import require_calibration_ready

                require_calibration_ready(folder, manifest["manifest_sha256"])
            check_live_quote(manifest, fetch_quote(profile.model), profile)
            rows = [
                json.loads(line)
                for line in (args.prepared / f"{args.batch}.jsonl").read_text().splitlines()
            ]
            # Every main batch shares this canonical experiment ledger.
            folder = ROOT / "results/composition-main-collection-v1"
            result = collect_main(
                rows,
                manifest=batch_manifest(manifest, rows),
                profile=profile,
                out_dir=folder / args.batch,
                budget_dir=folder / "global-budget",
                baseline=manifest["baseline"],
                authorize_spend=args.authorize_spend,
                client_factory=lambda p: build_client(p, env_file=args.env_file),
            )
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
