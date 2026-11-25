"""Combine evidence only when dataset and catalog identities agree."""

import argparse
import json
from pathlib import Path


def summarize(equal, embeddings, provenance):
    if len({r["source_sha256"] for r in (equal, embeddings, provenance)}) != 1:
        raise ValueError("Dataset hashes differ")
    if equal["catalog_sha256"] != embeddings["catalog_sha256"]:
        raise ValueError("Catalog hashes differ")
    confirmed = {pair[0] for key in ("semantic_matches", "exact_statements") for pair in equal[key]}
    confirmed.update(m["training_id"] for m in embeddings["matches"])
    unresolved = {m["id"] for r in (equal, embeddings) for m in r["failures"]}
    unresolved.update(provenance["unresolved"])
    return dict(
        source_sha256=equal["source_sha256"],
        catalog_sha256=equal["catalog_sha256"],
        registry_sha256=provenance["registry_sha256"],
        confirmed_overlap_ids=sorted(confirmed),
        unresolved_ids=sorted(unresolved),
        exclude_ids=sorted(confirmed | unresolved),
        reuse_cleared=False,
        recovered_provenance=len(provenance["recovered"]),
        reason="Reserved-schema mapping and arbitrary wire permutations are not certified. "
        "This manifest must be enforced by any future export; original data unchanged.",
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory", type=Path, default=Path("bench/composition"))
    directory = parser.parse_args().directory
    reports = [
        json.loads((directory / name).read_text())
        for name in (
            "training_overlap.json",
            "training_embeddings.json",
            "training_provenance.json",
        )
    ]
    result = summarize(*reports)
    (directory / "training_exclusions.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
