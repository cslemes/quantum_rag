"""Deterministic request split and calibration selection before teacher outcomes."""

import hashlib
import json
from collections import defaultdict
from pathlib import Path


def _rank(row, salt):
    return hashlib.sha256(f"1:{salt}:{row['id']}".encode()).hexdigest()


def split_requests(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["schema_id"]].append(row)
    if len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Duplicate IDs")
    train, validation = [], []
    for schema, selected in sorted(groups.items()):
        if len(selected) != 100:
            raise ValueError("Exactly 100 audited requests per contract required")
        pilot = sorted(
            (r for r in selected if not r["id"].startswith("main_")),
            key=lambda r: _rank(r, "split"),
        )
        new = sorted(
            (r for r in selected if r["id"].startswith("main_")), key=lambda r: _rank(r, "split")
        )
        # 50/50 origins cannot divide five validation slots exactly; alternate
        # deterministic 2/3 assignments by schema, without consulting outcomes.
        pcount = 0 if not pilot else 2 + int(hashlib.sha256(schema.encode()).hexdigest(), 16) % 2
        valid = pilot[:pcount] + new[: 5 - pcount]
        chosen = {r["id"] for r in valid}
        validation.extend(chosen)
        train.extend(r["id"] for r in selected if r["id"] not in chosen)
    return dict(
        seed=1,
        train=sorted(train),
        validation=sorted(validation),
        unit="audited_unique_functional_request",
        missing_response_policy="report_deficit_without_replacement",
    )


def calibration_requests(rows):
    groups = defaultdict(list)
    for row in rows:
        if row["id"].startswith("main_"):
            groups[row["schema_id"]].append(row)
    output = []
    for _, selected in sorted(groups.items()):
        # Width extrema plus seeded parameter-space samples, no response-driven replacement.
        ordered = sorted(selected, key=lambda r: (r["n_qubits"], _rank(r, "calibration")))
        if len(ordered) < 4:
            raise ValueError("Insufficient new requests for calibration")
        picked = [ordered[0], ordered[-1]]
        others = sorted(
            (r for r in ordered if r not in picked), key=lambda r: _rank(r, "calibration-interior")
        )

        def score(row):
            p = row["params"]
            if "theta_num" in p:
                return p["theta_num"] / p["theta_den"]
            if "weights" in p:
                return sum(p["weights"])
            if "theta_nums" in p:
                return sum(p["theta_nums"]) / p["theta_den"]
            return p.get("mask", p.get("add", 0))

        others.sort(key=lambda r: (score(r), _rank(r, "calibration-interior")))
        output.extend(picked + [others[0], others[-1]])
    return output


ROOT = Path(__file__).resolve().parents[2]
AUDIT = ROOT / "results/composition-main-offline-v2"
SCHEMA = ROOT / "docs/superpowers/reports/2026-11-19-main-schema-review.json"
LEXICAL = ROOT / "results/composition-main-lexical-v1/policy.json"
PILOT = ROOT / "results/composition-pilot-complete-v1"


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def _load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _rows(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines()]


def _line_ending_shas(path):
    """sha256 of the file as read, with LF endings and with CRLF endings.

    The recorded hashes were taken on a Windows checkout where some files had CRLF and others LF
    (core.autocrlf); a fresh clone has LF everywhere (.gitattributes). Line endings are not
    content, so any of the three spellings matches; any other byte change still fails.
    """
    raw = Path(path).read_bytes()
    lf = raw.replace(b"\r\n", b"\n")
    return {hashlib.sha256(b).hexdigest() for b in (raw, lf, lf.replace(b"\n", b"\r\n"))}


def _check_hashes(base, hashes):
    for name, expected in hashes.items():
        target = (base / name).resolve()
        if not target.is_relative_to(base.resolve()) or expected not in _line_ending_shas(target):
            raise ValueError(f"Source/artifact hash mismatch: {name}")


def reconciled_completions(events):
    completed = {}
    for event in events:
        if event["event"] != "completed":
            continue
        prior = completed.get(event["request_id"])
        if prior is not None:
            if (
                not event.get("reconciliation")
                or not prior["accounting_halt"]
                or event["charged_usd"] != prior["charged_usd"]
            ):
                raise ValueError("Undocumented or cost-changing pilot reconciliation")
        completed[event["request_id"]] = event
    return list(completed.values())


def pilot_baseline():
    """Reconcile original journals, including unknown charges; no inferred zero cost."""
    from decimal import Decimal

    from bench.composition.main_audit import load_verified_pilot

    load_verified_pilot(PILOT)
    manifest = _load(PILOT / "manifest.json")
    amounts = {}
    for folder, evidence in manifest["sources"].items():
        journal = ROOT / "results" / folder / "collection_journal.jsonl"
        if not journal.resolve().is_relative_to((ROOT / "results").resolve()):
            raise ValueError("Invalid pilot source")
        if _sha(journal) != evidence["journal_sha256"]:
            raise ValueError("Pilot journal hash mismatch")
        events = _rows(journal)
        reserved = [e for e in events if e["event"] == "reserved"]
        completed = reconciled_completions(events)
        if (
            len({e["request_id"] for e in reserved}) != len(reserved)
            or len({e["request_id"] for e in completed}) != len(completed)
            or {e["request_id"] for e in reserved} != {e["request_id"] for e in completed}
        ):
            raise ValueError("Pilot journal needs reconciliation")
        if any(e["accounting_halt"] for e in completed):
            raise ValueError("Pilot accounting unresolved")
        charges = [Decimal(str(e["charged_usd"])) for e in completed]
        if any(not x.is_finite() or x < 0 for x in charges):
            raise ValueError("Invalid pilot charge")
        amounts[folder] = float(sum(charges))
    if abs(sum(amounts.values()) - manifest["budget_accounted_usd"]) > 1e-12:
        raise ValueError("Pilot journal total differs")
    return amounts


def prepare_main(output):
    from bench.composition.main_actions import identify
    from bench.composition.main_audit import load_verified_pilot
    from bench.composition.main_lexical import screen_main_lexical
    from bench.composition.main_requests import load_contracts
    from bench.composition.schema import load_catalog
    from qcagent.llm.profiles import get_profile

    output = Path(output)
    if output.exists():
        raise ValueError("Preparation output must be new")
    from bench.composition.pilot_semantic import audit_runtime_versions

    audit = _load(AUDIT / "audit.json")
    if audit_runtime_versions() != audit["runtime_versions"]:
        raise ValueError("Audit runtime versions changed")
    _check_hashes(ROOT, audit["source_sha256"])
    _check_hashes(AUDIT, audit["artifacts_sha256"])
    expected_ids = {c["id"] for c in load_contracts()}
    if (
        audit["status"] != "needs_schema_review"
        or audit["failures"]
        or audit["deficits"]
        or audit["counts"] != {cid: 100 for cid in expected_ids}
    ):
        raise ValueError("Incomplete semantic evidence")
    rows = _rows(AUDIT / "admitted.jsonl")
    pilot = load_verified_pilot(PILOT)
    by_id = {r["id"]: r for r in rows}
    if len(rows) != 2400 or len(by_id) != 2400 or any(by_id.get(r["id"]) != r for r in pilot):
        raise ValueError("Pilot/admitted metadata differs")
    for row in rows:
        identify(row)
    review = _load(SCHEMA)
    _check_hashes(ROOT, review["source_sha256"])
    if (
        review["status"] != "pass"
        or review["blockers"]
        or len(review["contracts"]) != 24
        or {c["id"] for c in review["contracts"]} != expected_ids
        or any(c["status"] != "pass" for c in review["contracts"])
    ):
        raise ValueError("Reserved-schema review incomplete")
    policy = _load(LEXICAL)  # Already fitted and frozen before screening final statements.
    screen = screen_main_lexical(
        rows, load_catalog(ROOT / "bench/composition/catalog.yaml"), policy
    )
    split = split_requests(rows)
    calibration = calibration_requests(rows)
    ids = {r["id"] for r in calibration}
    new = [r for r in rows if r["id"].startswith("main_")]
    remainder = [r for r in new if r["id"] not in ids]
    if len(new) != 2200 or len(calibration) != 96 or len(remainder) != 2104:
        raise ValueError("Main batch distribution differs")
    previous = _load(ROOT / "bench/composition/pilot-ready-v7/collection_manifest.json")
    profile = get_profile(previous["profile"]["name"])
    if profile.model_dump(mode="json") != previous["profile"]:
        raise ValueError("Teacher profile changed")
    baseline = pilot_baseline()
    source = set((ROOT / "bench/composition").glob("*.py"))
    source.update((ROOT / "src/qcagent").rglob("*.py"))
    source.update(ROOT / name for name in audit["source_sha256"])
    source.update(ROOT / name for name in review["source_sha256"])
    source.update(
        [
            SCHEMA,
            LEXICAL,
            ROOT / "generator_profiles.yaml",
            ROOT / "scripts/composition_main.py",
            ROOT / "bench/composition/development_paraphrases.json",
            PILOT / "manifest.json",
            ROOT / "bench/composition/pilot-ready-v7/collection_manifest.json",
        ]
    )
    source.update(ROOT / "results" / name / "collection_journal.jsonl" for name in baseline)
    manifest = dict(
        version="composition-main-preparation-v1",
        runtime_versions=audit["runtime_versions"],
        counts=dict(all=2400, new=2200, calibration=96, remainder=2104),
        baseline=baseline,
        global_ceiling_usd=10,
        profile=previous["profile"],
        canonical_slug=previous["canonical_slug"],
        accepted_served_models=previous["accepted_served_models"],
        price_upper_usd_per_mtok=previous["price_upper_usd_per_mtok"],
        max_attempts=3,
        max_tokens=2048,
        max_input_tokens=4096,
        seed=1,
        budget=previous["budget"],
        offline_gates_complete=True,
        ready_for_paid_collection=False,
        live_quote_required=True,
        paid_calls_made=0,
        lexical_disposition="advisory_only; complete-schema and exact-instance audits govern",
        lexical_false_positive_rate=policy["false_positive_rate"],
        source_sha256={str(p.relative_to(ROOT)): _sha(p) for p in sorted(source)},
    )
    # No stale pilot aggregate figures in the main budget configuration.
    manifest["budget"] = {
        k: v for k, v in previous["budget"].items() if k not in ("max_calls", "all_calls_upper_usd")
    }
    output.mkdir(parents=True, exist_ok=False)
    for name, selected in (
        ("requests", rows),
        ("calibration", calibration),
        ("remainder", remainder),
    ):
        (output / f"{name}.jsonl").write_text(
            "".join(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n" for r in selected),
            encoding="utf-8",
        )
    for name, value in (
        ("split", split),
        ("schema_review", review),
        ("lexical_policy", policy),
        ("lexical_screen", screen),
        ("semantic_audit", audit),
    ):
        (output / f"{name}.json").write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    manifest["bundle_sha256"] = {p.name: _sha(p) for p in sorted(output.iterdir())}
    manifest["manifest_sha256"] = _digest(manifest)
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def verify_main(folder):
    from bench.composition.pilot_semantic import audit_runtime_versions

    folder = Path(folder)
    manifest = _load(folder / "manifest.json")
    if audit_runtime_versions() != manifest["runtime_versions"]:
        raise ValueError("Audit runtime versions changed")
    if manifest["manifest_sha256"] != _digest(
        {k: v for k, v in manifest.items() if k != "manifest_sha256"}
    ):
        raise ValueError("Manifest hash mismatch")
    _check_hashes(ROOT, manifest["source_sha256"])
    _check_hashes(folder, manifest["bundle_sha256"])
    if manifest["baseline"] != pilot_baseline():
        raise ValueError("Pilot baseline changed")
    if not manifest["offline_gates_complete"] or manifest["global_ceiling_usd"] != 10:
        raise ValueError("Preparation not ready")
    return manifest


def batch_manifest(manifest, rows):
    result = dict(manifest, target_count=len(rows), max_calls=3 * len(rows))
    per_call = manifest["budget"]["per_call_upper_usd"]
    result["budget"] = dict(
        manifest["budget"], max_calls=3 * len(rows), all_calls_upper_usd=3 * len(rows) * per_call
    )
    return result


def require_calibration_ready(folder, preparation_sha256):
    path = Path(folder) / "calibration/main_summary.json"
    if not path.exists():
        raise ValueError("Complete calibration before the remaining collection")
    report = _load(path)
    if (
        not report.get("complete")
        or report.get("target_count") != 96
        or report.get("preparation_sha256") != preparation_sha256
    ):
        raise ValueError(
            "Calibration incomplete or belongs to another preparation; review required"
        )
