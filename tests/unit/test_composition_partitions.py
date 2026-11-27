import pytest
from pydantic import ValidationError

from bench.composition.audit import audit_partitions
from bench.composition.schema import Catalog


def catalog_data():
    tasks = []
    partitions = {}
    for split, count in [("test", 20), ("dev", 10)]:
        for group in "ABC":
            ids = []
            for i in range(count):
                tid = f"{split}_{group}_{i}"
                family = f"{split}_heldout_{i // 10}" if group == "C" else f"skill_{i % 4}"
                if group == "C" and split == "dev":
                    family = f"dev_heldout_{i // 5}"
                tasks.append(
                    dict(
                        public=dict(id=tid, statement=f"Circuit {tid}", n_qubits=3),
                        group=group,
                        family=family,
                        schema_id=f"{split}_{group}_schema_{i % 5}",
                        oracle_kind="unitary",
                        reference_path=f"references/{tid}.qpy",
                        valid_inputs=list(range(8)),
                    )
                )
                ids.append(tid)
            partitions[f"{split}_{group}"] = ids
    return dict(tasks=tasks, partitions=partitions)


def test_complete_catalog():
    assert len(Catalog.model_validate(catalog_data()).tasks) == 90


@pytest.mark.parametrize(
    "fault", ["missing", "duplicate", "wrong_group", "shared_schema", "shared_family"]
)
def test_invalid_partition_rejected(fault):
    data = catalog_data()
    if fault == "missing":
        data["partitions"]["test_A"].pop()
    elif fault == "duplicate":
        data["partitions"]["dev_A"][0] = data["partitions"]["test_A"][0]
    elif fault == "wrong_group":
        data["tasks"][0]["group"] = "B"
    elif fault == "shared_schema":
        data["tasks"][80]["schema_id"] = data["tasks"][20]["schema_id"]
    else:
        data["tasks"][80]["family"] = data["tasks"][40]["family"]
    with pytest.raises(ValidationError):
        Catalog.model_validate(data)


def test_training_overlap_is_reported():
    catalog = Catalog.model_validate(catalog_data())
    task = catalog.tasks[20]
    rows = [
        dict(id="train", family="allowed", schema_id=task.schema_id, statement="different words")
    ]
    issues = audit_partitions(catalog, rows)
    assert any(i["reason"] == "reserved_schema" and i["training_id"] == "train" for i in issues)


def test_missing_training_metadata_is_not_clean_audit():
    catalog = Catalog.model_validate(catalog_data())
    with pytest.raises(ValueError, match="metadata"):
        audit_partitions(catalog, [{"id": "legacy"}])


def test_reserved_family_and_verbatim_task_rejected():
    catalog = Catalog.model_validate(catalog_data())
    task = catalog.tasks[40]
    issues = audit_partitions(
        catalog,
        [
            dict(
                id="train", family=task.family, schema_id="allowed", statement=task.public.statement
            )
        ],
    )
    assert {"reserved_family", "duplicate_statement"} <= {i["reason"] for i in issues}
