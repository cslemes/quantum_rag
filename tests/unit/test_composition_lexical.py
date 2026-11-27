from pathlib import Path

from bench.composition.lexical import calibrate_lexical, screen_lexical
from bench.composition.schema import load_catalog

CATALOG = Path("bench/composition/catalog.yaml")


def test_calibration_uses_reviewed_contract_pairs_across_all_development_tasks():
    catalog = load_catalog(CATALOG)
    report = calibrate_lexical(catalog)
    dev = {i for key, ids in catalog.partitions.items() if key.startswith("dev_") for i in ids}
    assert set(report["task_ids"]) == dev
    assert report["positive_pairs"] == report["negative_pairs"] == 30
    assert report["label_basis"] == "reviewed_exact_contract_development_paraphrases"
    assert report["recall"] == 1
    assert 0 <= report["false_positive_rate"] <= 1
    assert len(report["paraphrases_sha256"]) == 64
    assert report["fixture_sha256"] == report["paraphrases_sha256"]
    assert report["validation_status"] == "validated_development_fixture"
    assert report["automatic_rejection"] is False


def test_final_text_and_schema_changes_cannot_tune_threshold():
    catalog = load_catalog(CATALOG)
    before = calibrate_lexical(catalog)
    final = {i for key, ids in catalog.partitions.items() if key.startswith("test_") for i in ids}
    for task in catalog.tasks:
        if task.public.id in final:
            task.public.statement = "Deliberately changed final statement"
            task.schema_id = "changed_final_schema"
    assert calibrate_lexical(catalog) == before


def test_exact_copy_is_queued_even_if_task_is_in_final_partition():
    catalog = load_catalog(CATALOG)
    task = next(t for t in catalog.tasks if t.public.id == catalog.partitions["test_B"][0])
    result = screen_lexical([dict(id="copy", statement=task.public.statement)], catalog)
    assert any(
        p["training_id"] == "copy" and p["task_id"] == task.public.id and p["similarity"] == 1
        for p in result["review_pairs"]
    )
    assert result["calibration"]["automatic_rejection"] is False


def test_calibration_digest_tracks_development_text():
    catalog = load_catalog(CATALOG)
    before = calibrate_lexical(catalog)
    task = next(t for t in catalog.tasks if t.public.id == catalog.partitions["dev_A"][0])
    task.public.statement += " Additional wording."
    assert calibrate_lexical(catalog)["source_sha256"] != before["source_sha256"]
