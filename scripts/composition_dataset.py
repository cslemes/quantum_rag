"""Prepare, seal and explicitly authorize the audited composition pilot."""

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--catalog", type=Path, default=Path("bench/composition/catalog.yaml"))
    parser.add_argument("--protocol", type=Path, default=Path("bench/composition/protocol.yaml"))
    parser.add_argument("--target-count", type=int, default=200)
    parser.add_argument("--out", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--prepare", action="store_true")
    parser.add_argument("--prepared", type=Path)
    parser.add_argument("--quote", type=Path, default=Path("bench/composition/teacher_quote.json"))
    parser.add_argument(
        "--semantic-audit",
        type=Path,
        default=Path("bench/composition/pilot-v2-draft/semantic_audit.json"),
    )
    parser.add_argument(
        "--schema-review", type=Path, default=Path("bench/composition/schema_review.json")
    )
    parser.add_argument("--env-file", type=Path, default=Path(".env"))
    parser.add_argument("--authorize-spend", type=float)
    parser.add_argument("--price-caps", type=float, nargs=2, metavar=("INPUT", "OUTPUT"))
    args = parser.parse_args(argv)
    if not args.dry_run and not args.prepare:
        if (
            args.authorize_spend is None
            or not math.isfinite(args.authorize_spend)
            or args.authorize_spend <= 0
        ):
            raise SystemExit(
                "Paid collection requires explicit positive finite spending authorization."
            )
        if args.prepared is None:
            raise SystemExit("Paid collection requires --prepared with a sealed audited bundle.")
    if __package__ in (None, ""):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    if args.prepare:
        from bench.composition.preparation import prepare_pilot

        manifest = prepare_pilot(
            args.out,
            catalog_path=args.catalog,
            protocol_path=args.protocol,
            quote_path=args.quote,
            semantic_path=args.semantic_audit,
            schema_path=args.schema_review,
            price_caps=args.price_caps,
        )
        print(
            json.dumps(
                dict(
                    status="ready_for_authorization",
                    budget=manifest["budget"],
                    ready_for_paid_collection=True,
                    authorization_granted=False,
                ),
                indent=2,
            )
        )
        return
    if not args.dry_run:
        from bench.composition.budget import check_live_quote, fetch_quote
        from bench.composition.collection import collect_pilot
        from bench.composition.preparation import verify_preparation
        from qcagent.llm.profiles import build_client, get_profile

        rows, manifest = verify_preparation(args.prepared)
        if args.target_count != manifest["target_count"]:
            raise SystemExit("Target count differs from prepared pilot")
        profile = get_profile(manifest["profile"]["name"])
        if profile.model_dump(mode="json") != manifest["profile"]:
            raise SystemExit("Teacher profile changed since preparation")
        check_live_quote(manifest, fetch_quote(profile.model), profile)
        summary = collect_pilot(
            rows,
            manifest=manifest,
            profile=profile,
            out_dir=args.out,
            authorize_spend=args.authorize_spend,
            client_factory=lambda p: build_client(p, env_file=args.env_file),
        )
        print(json.dumps(summary, indent=2))
        if not summary["complete"]:
            raise SystemExit(2)
        return
    if args.target_count != 200:
        raise SystemExit("This draft pilot has exactly 200 requests, 50 per group.")
    if __package__ in (None, ""):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from bench.composition.pilot import build_pilot
    from bench.composition.pilot_preflight import preflight_pilot
    from bench.composition.schema import load_protocol

    protocol = load_protocol(args.protocol)
    rows = build_pilot()
    report = preflight_pilot(rows, args.catalog)
    serialized = "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows)
    report.update(
        dry_run=True,
        api_calls=0,
        teacher_completions=0,
        requests_sha256=hashlib.sha256(serialized.encode()).hexdigest(),
        protocol_sha256=hashlib.sha256(args.protocol.read_bytes()).hexdigest(),
        protocol=protocol.model_dump(),
        frozen=False,
    )
    # Refuse accidental replacement of an existing preparation run.
    args.out.mkdir(parents=True, exist_ok=False)
    (args.out / "requests.jsonl").write_bytes(serialized.encode("utf-8"))
    (args.out / "preflight.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    text = [
        "# Piloto proposto — não contém respostas do professor",
        "",
        "200 pedidos, 50 por grupo. Rascunho não liberado para coleta paga.",
        "",
    ]
    for row in rows:
        text.extend(
            [
                f"## {row['id']} — grupo {row['skill_group']}",
                "",
                f"Esquema: `{row['schema_id']}`",
                "",
                row["statement"],
                "",
            ]
        )
    (args.out / "REQUESTS.md").write_text("\n".join(text), encoding="utf-8")
    print(
        json.dumps(
            {
                k: v
                for k, v in report.items()
                if k not in ("lexical_nearest", "lexical_screening", "protocol")
            },
            indent=2,
        )
    )
    if report["status"] == "blocked":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
