from bench.composition.provenance import recover_provenance


def test_registry_requires_id_family_and_exact_statement():
    statement = "Build a circuit."
    row = dict(
        id="a",
        family="qft",
        messages=[
            dict(
                role="user",
                content="## Task\n\n"
                + statement
                + "\n\nThe requirements below were extracted.\n## Requirements\n",
            )
        ],
    )
    record = dict(
        id="a",
        family="qft",
        statement=statement,
        params=dict(inverse=True),
        variation_key="v",
        verdict="pass",
    )
    result = recover_provenance([row], [record])
    assert result["recovered"][0]["params"] == {"inverse": True}
    assert result["unresolved"] == []
    assert not result["schema_exclusion_certified"]
    record["statement"] = "Other circuit."
    assert recover_provenance([row], [record])["unresolved"] == ["a"]


def test_conflicting_registry_records_are_unresolved():
    row = dict(id="a", family="qft", messages=[])
    records = [dict(id="a", params={"x": i}) for i in range(2)]
    assert recover_provenance([row], records)["unresolved"] == ["a"]


def test_combined_evidence_rejects_stale_hash_and_unions_exclusions():
    import pytest

    from bench.composition.summarize_audit import summarize

    equal = dict(
        source_sha256="s",
        catalog_sha256="c",
        semantic_matches=[["a", "task"]],
        exact_statements=[],
        failures=[],
    )
    embeddings = dict(
        source_sha256="s",
        catalog_sha256="c",
        matches=[dict(training_id="b")],
        failures=[dict(id="x")],
    )
    provenance = dict(source_sha256="s", registry_sha256="r", recovered=[], unresolved=["y"])
    result = summarize(equal, embeddings, provenance)
    assert result["exclude_ids"] == ["a", "b", "x", "y"]
    assert result["reuse_cleared"] is False
    embeddings["catalog_sha256"] = "stale"
    with pytest.raises(ValueError, match="Catalog hashes"):
        summarize(equal, embeddings, provenance)


def test_template_reproduction_checks_parameters_and_statement():
    from bench.composition.provenance import verify_templates
    from qcagent.distill.families import QFT, Variation

    variation = Variation("qft", 0, dict(m=3, targets=[0, 1, 2], inverse=True, swaps=True))
    row = dict(id="a", family="qft", params=variation.params, variation_key=variation.key)
    record = dict(id="a", statement=QFT().statement(variation))
    assert verify_templates(dict(recovered=[row]), [record])["verified_ids"] == ["a"]
    row["params"]["inverse"] = False
    assert verify_templates(dict(recovered=[row]), [record])["mismatches"] == ["a"]
