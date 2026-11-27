"""Structural overlap checks; semantic and lexical-near-duplicate checks are separate."""

import unicodedata

from bench.composition.schema import Catalog


def normalize_statement(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def audit_partitions(catalog: Catalog, training_metadata: list[dict]) -> list[dict]:
    """Refuse unknown provenance instead of calling an incomplete audit clean."""
    tasks = {task.public.id: task for task in catalog.tasks}
    reserved_schemas = {
        tasks[i].schema_id
        for key, ids in catalog.partitions.items()
        if key.endswith("_B")
        for i in ids
    }
    reserved_families = {
        tasks[i].family
        for key, ids in catalog.partitions.items()
        if key.endswith("_C")
        for i in ids
    }
    issues = []
    seen = set()
    for row in training_metadata:
        if any(
            not isinstance(row.get(k), str) or not row[k].strip()
            for k in ("id", "family", "schema_id", "statement")
        ):
            raise ValueError("training metadata requires id, family, schema_id, statement")
        if row["id"] in seen:
            raise ValueError("duplicate training metadata ID")
        seen.add(row["id"])
        for task in catalog.tasks:
            reasons = []
            if task.schema_id in reserved_schemas and row["schema_id"] == task.schema_id:
                reasons.append("reserved_schema")
            if task.family in reserved_families and row["family"] == task.family:
                reasons.append("reserved_family")
            if normalize_statement(row["statement"]) == normalize_statement(task.public.statement):
                reasons.append("duplicate_statement")
            for reason in reasons:
                issues.append(dict(task_id=task.public.id, training_id=row["id"], reason=reason))
    return issues
