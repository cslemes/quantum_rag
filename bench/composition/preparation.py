"""Seal an audited offline pilot; authorization is always a separate operation."""

import hashlib
import importlib.metadata
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, value):
    Path(path).write_bytes(
        (json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()
    )


def seal_bundle(out, manifest):
    out = Path(out)
    dump(out / "collection_manifest.json", manifest)
    dump(out / "seal.json", {"manifest_sha256": sha(out / "collection_manifest.json")})


def _contained(root, name):
    target = (root / name).resolve()
    if not target.is_relative_to(root.resolve()):
        raise ValueError("Artifact path escapes preparation root")
    return target


def verify_preparation(prepared, *, root=ROOT):
    out = Path(prepared)
    seal = json.loads((out / "seal.json").read_text(encoding="utf-8"))
    if sha(out / "collection_manifest.json") != seal["manifest_sha256"]:
        raise ValueError("Prepared manifest changed")
    manifest = json.loads((out / "collection_manifest.json").read_text(encoding="utf-8"))
    if (
        manifest.get("ready_for_paid_collection") is not True
        or manifest.get("authorization_granted") is not False
    ):
        raise ValueError("Preparation is not eligible; it cannot grant spending authority")
    for base, entries in (
        (Path(root), manifest["source_sha256"]),
        (out, manifest["bundle_sha256"]),
    ):
        for name, expected in entries.items():
            target = _contained(base, name)
            if not target.is_file() or sha(target) != expected:
                raise ValueError(f"Prepared evidence changed: {name}")
    rows = [
        json.loads(line)
        for line in (out / "requests.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    if len(rows) != manifest["target_count"] or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Prepared request count changed")
    return rows, manifest


def verify_semantic_sources(report):
    from bench.composition.pilot_semantic import audit_runtime_versions, audit_source_hashes

    if report.get("source_sha256") != audit_source_hashes():
        raise ValueError("Semantic audit dependencies changed or are unrecorded")
    if report.get("runtime_versions") != audit_runtime_versions():
        raise ValueError("Semantic audit runtime dependencies changed or are unrecorded")


def prepare_pilot(
    out, *, catalog_path, protocol_path, quote_path, semantic_path, schema_path, price_caps=None
):
    from qiskit import qpy
    from qiskit.quantum_info import Operator

    from bench.composition.budget import check_live_quote, collection_budget
    from bench.composition.builders import expected_action
    from bench.composition.pilot import build_pilot
    from bench.composition.pilot_preflight import preflight_pilot
    from bench.composition.schema import load_catalog, load_protocol
    from qcagent.llm.profiles import get_profile
    from qcagent.validators.subspace import equivalent_subspace

    out = Path(out)
    if out.exists():
        raise FileExistsError(out)
    catalog_path, protocol_path = Path(catalog_path), Path(protocol_path)
    quote_path, semantic_path, schema_path = map(Path, (quote_path, semantic_path, schema_path))
    rows = build_pilot()
    profile = get_profile("teacher-deepseek-v4.1-flash-1017")
    protocol = load_protocol(protocol_path)
    preflight = preflight_pilot(rows, catalog_path)
    semantic = json.loads(semantic_path.read_text(encoding="utf-8"))
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    quote = json.loads(quote_path.read_text(encoding="utf-8"))
    expected_hashes = dict(
        rows_sha256=hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest(),
        catalog_sha256=sha(catalog_path),
        parameters_sha256=sha(catalog_path.with_name("parameters.json")),
    )
    for label, report in (("semantic", semantic), ("schema", schema)):
        if report.get("status") != "pass":
            raise ValueError(f"{label} audit has not passed")
        hashes = report.get("hashes", report)
        if any(hashes.get(key) != value for key, value in expected_hashes.items()):
            raise ValueError(f"{label} audit evidence changed")
    verify_semantic_sources(semantic)
    if semantic["hashes"].get("audit_source_sha256") != sha(
        catalog_path.with_name("pilot_semantic.py")
    ):
        raise ValueError("Semantic auditor changed since audit")
    if any(semantic.get(key) for key in ("overlaps", "duplicates", "failures")):
        raise ValueError("Semantic audit contains unresolved findings")
    if preflight["status"] == "blocked":
        raise ValueError("Pilot preflight blocked")
    calibration = preflight["lexical_screening"]["calibration"]
    if calibration.get("validation_status") != "validated_development_fixture":
        raise ValueError("Independent development lexical validation is incomplete")
    if set(schema.get("assessed_schema_ids", [])) != {r["schema_id"] for r in rows}:
        raise ValueError("Schema review does not cover the pilot")
    # Recheck the files that will actually serve as references, not newly built substitutes.
    catalog = load_catalog(catalog_path)
    by_id = {task.public.id: task for task in catalog.tasks}
    reserved = {
        by_id[i].schema_id
        for key, ids in catalog.partitions.items()
        if key.endswith("_B")
        for i in ids
    }
    reviewed = set(schema.get("reserved_B_review", {})) | set(
        schema.get("reserved_development_B_review", {})
    )
    if not reserved <= reviewed:
        raise ValueError("Reserved development/final schema review is incomplete")
    parameters = json.loads(catalog_path.with_name("parameters.json").read_text())
    references = {}
    for task in catalog.tasks:
        target = _contained(catalog_path.parent, task.reference_path)
        with target.open("rb") as stream:
            (circuit,) = qpy.load(stream)
        if circuit.num_qubits != task.public.n_qubits or not equivalent_subspace(
            Operator(circuit).data[:, task.valid_inputs],
            expected_action(task, parameters[task.public.id]),
        ):
            raise ValueError(f"Reference does not match independent action: {task.public.id}")
        references[str(target.relative_to(ROOT))] = sha(target)
    budget = collection_budget(
        quote,
        max_calls=600,
        max_input_tokens=4096,
        max_tokens=2048,
        headroom=profile.max_tokens_headroom,
        price_caps=price_caps,
    )
    manifest = dict(
        version="composition-pilot-collection-v1",
        target_count=200,
        max_attempts=3,
        max_calls=600,
        max_tokens=2048,
        max_input_tokens=4096,
        price_upper_usd_per_mtok=budget["price_upper_usd_per_mtok"],
        seed=protocol.seed,
        canonical_slug=quote["model"]["canonical_slug"],
        accepted_served_models=[profile.model, quote["model"]["canonical_slug"]],
        profile=profile.model_dump(mode="json"),
        budget=budget,
        provider_price_guard=dict(
            prompt=budget["price_upper_usd_per_mtok"][0],
            completion=budget["price_upper_usd_per_mtok"][1],
            request=0,
        ),
        ready_for_paid_collection=True,
        authorization_granted=False,
        scientific_scope=semantic["scope"],
        expected_groups={str(i): 50 for i in range(1, 5)},
        versions={
            name: importlib.metadata.version(name) for name in ("qiskit", "numpy", "pydantic")
        },
    )
    check_live_quote(manifest, quote, profile)
    out.mkdir(parents=True)
    (out / "requests.jsonl").write_bytes(
        "".join(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n" for r in rows).encode()
    )
    preflight.update(
        status="ready_for_authorization",
        ready_for_paid_collection=True,
        pending=[],
        semantic_audit="semantic_audit.json",
        schema_review="schema_review.json",
        lexical_adjudication=(
            "Flags reviewed against exact semantic audit and schema review; "
            "no equivalence found within declared scope."
        ),
        authorization_granted=False,
        api_calls=0,
        teacher_completions=0,
    )
    dump(out / "preflight.json", preflight)
    dump(out / "semantic_audit.json", semantic)
    dump(out / "schema_review.json", schema)
    dump(out / "teacher_quote.json", quote)
    dump(out / "budget.json", budget)
    dump(
        out / "benchmark_manifest.json",
        dict(
            catalog_sha256=sha(catalog_path),
            parameters_sha256=expected_hashes["parameters_sha256"],
            references=references,
            partitions=catalog.partitions,
            frozen_for_pilot_exclusion=True,
            evaluation_runtime_frozen=False,
            note="Exclusion/reference freeze; evaluation runtime freezes before final inference.",
        ),
    )
    paths = [
        catalog_path,
        catalog_path.with_name("parameters.json"),
        protocol_path,
        ROOT / "generator_profiles.yaml",
        quote_path,
        semantic_path,
        schema_path,
        catalog_path.with_name("development_paraphrases.json"),
    ]
    paths += list((ROOT / "bench/composition").glob("*.py"))
    paths += list((ROOT / "src/qcagent/distill").glob("*.py"))
    paths += list((ROOT / "src/qcagent/llm").glob("*.py"))
    paths += list((ROOT / "src/qcagent/validators").glob("*.py"))
    paths += [ROOT / "scripts/composition_dataset.py", ROOT / "src/qcagent/nodes/generator.py"]
    manifest["source_sha256"] = {str(p.resolve().relative_to(ROOT)): sha(p) for p in paths}
    manifest["source_sha256"].update(references)
    manifest["bundle_sha256"] = {p.name: sha(p) for p in out.iterdir() if p.is_file()}
    seal_bundle(out, manifest)
    verify_preparation(out)
    return manifest
