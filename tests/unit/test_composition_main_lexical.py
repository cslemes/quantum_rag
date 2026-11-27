import copy
import importlib
import importlib.util
from pathlib import Path

import pytest

from bench.composition.schema import load_catalog

MODULE = "bench.composition.main_lexical"


def api():
    assert importlib.util.find_spec(MODULE) is not None, "main lexical policy is not implemented"
    return importlib.import_module(MODULE)


def test_policy_preserves_recall_and_selects_lowest_development_false_positive_rate():
    policy = api().calibrate_main_lexical(load_catalog(Path("bench/composition/catalog.yaml")))
    assert policy["positive_pairs"] == policy["negative_pairs"] == 30
    assert policy["recall"] == 1
    assert policy["false_positive_rate"] == min(
        candidate["false_positive_rate"] for candidate in policy["candidates"]
    )
    assert len(policy["candidates"]) >= 2
    assert policy["automatic_rejection"] is False
    assert policy["semantic_clearance"] is False


def test_final_text_cannot_change_policy_and_screening_cannot_mutate_it():
    module = api()
    catalog = load_catalog(Path("bench/composition/catalog.yaml"))
    policy = module.calibrate_main_lexical(catalog)
    frozen = copy.deepcopy(policy)
    final = next(t for t in catalog.tasks if t.public.id == catalog.partitions["test_B"][0])
    final.public.statement = "arbitrary final text never used for calibration"
    assert module.calibrate_main_lexical(catalog) == frozen
    result = module.screen_main_lexical(
        [{"id": "copy", "statement": final.public.statement}], catalog, policy
    )
    assert policy == frozen
    assert any(
        p["task_id"] == final.public.id and p["similarity"] == 1 for p in result["review_pairs"]
    )
    assert result["semantic_clearance"] is False
    assert result["policy_sha256"] == policy["policy_sha256"]


def test_changed_development_source_requires_new_policy():
    module = api()
    catalog = load_catalog(Path("bench/composition/catalog.yaml"))
    policy = module.calibrate_main_lexical(catalog)
    dev = next(t for t in catalog.tasks if t.public.id == catalog.partitions["dev_A"][0])
    dev.public.statement += " changed source"
    with pytest.raises(ValueError, match="development source"):
        module.screen_main_lexical([], catalog, policy)


def test_tampered_threshold_is_not_a_frozen_policy():
    module = api()
    catalog = load_catalog(Path("bench/composition/catalog.yaml"))
    policy = module.calibrate_main_lexical(catalog)
    policy["review_at"] = 1.01
    with pytest.raises(ValueError, match="policy digest"):
        module.screen_main_lexical([], catalog, policy)
