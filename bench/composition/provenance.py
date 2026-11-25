"""Recover original generation parameters without inventing composition labels."""

import re


def recover_provenance(rows, records):
    registry = {}
    conflicts = set()
    for record in records:
        key = record["id"]
        if key in registry and registry[key] != record:
            conflicts.add(key)
        registry[key] = record
    recovered, unresolved = [], []
    for row in rows:
        record = registry.get(row["id"])
        prompt = "\n".join(m["content"] for m in row["messages"] if m["role"] == "user")
        match = re.search(r"## Task\s*\n(.*?)\n## Requirements", prompt, re.S)
        statement = match.group(1).split("\n\nThe requirements below")[0].strip() if match else ""
        if (
            not record
            or row["id"] in conflicts
            or record.get("family") != row["family"]
            or record.get("statement") != statement
            or record.get("verdict") != "pass"
            or not record.get("params")
        ):
            unresolved.append(row["id"])
            continue
        recovered.append(
            {
                k: record.get(k)
                for k in ("id", "family", "variation_key", "params", "oracle_kind", "gate_version")
            }
        )
    return dict(
        recovered=recovered,
        unresolved=unresolved,
        schema_exclusion_certified=False,
        note="Recovered generation provenance is not a mapping to reserved composition schemas.",
    )


def verify_templates(provenance, records):
    import hashlib
    import inspect
    from pathlib import Path

    from qcagent.distill.families import PRODUCTION_FAMILIES, Variation

    families = {f.name: f for f in PRODUCTION_FAMILIES}
    registry = {r["id"]: r for r in records}
    verified, mismatches = [], []
    for row in provenance["recovered"]:
        family = families.get(row["family"])
        variation = Variation(row["family"], 0, row["params"])
        if (
            family is None
            or variation.key != row["variation_key"]
            or family.statement(variation) != registry[row["id"]]["statement"]
        ):
            mismatches.append(row["id"])
        else:
            verified.append(row["id"])
    return dict(
        verified_ids=verified,
        mismatches=mismatches,
        generator_source_sha256={
            name: hashlib.sha256(Path(inspect.getfile(type(family))).read_bytes()).hexdigest()
            for name, family in families.items()
        },
    )


def main():
    import argparse
    import hashlib
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser()
    parser.add_argument("--training", type=Path, required=True)
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    report = recover_provenance(
        [json.loads(line) for line in args.training.read_text().splitlines()],
        [json.loads(line) for line in args.registry.read_text().splitlines()],
    )
    report["template_verification"] = verify_templates(
        report, [json.loads(line) for line in args.registry.read_text().splitlines()]
    )
    report.update(
        source_sha256=hashlib.sha256(args.training.read_bytes()).hexdigest(),
        registry_sha256=hashlib.sha256(args.registry.read_bytes()).hexdigest(),
    )
    args.out.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(dict(recovered=len(report["recovered"]), unresolved=report["unresolved"])))


if __name__ == "__main__":
    main()
