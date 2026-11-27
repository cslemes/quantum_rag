"""Strict contracts for the composition experiment."""

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

Partition = Literal["test_A", "test_B", "test_C", "dev_A", "dev_B", "dev_C"]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class PublicTask(StrictModel):
    id: str = Field(min_length=1)
    statement: str = Field(min_length=1)
    n_qubits: int = Field(ge=3, le=8)
    assertions_text: str | None = None
    constraint: dict | None = None


class EvaluationTask(StrictModel):
    public: PublicTask
    group: Literal["A", "B", "C"]
    family: str = Field(min_length=1)
    schema_id: str = Field(min_length=1)
    oracle_kind: Literal["statevector", "unitary", "subspace", "distribution"]
    reference_path: str = Field(min_length=1)
    valid_inputs: list[int]

    @model_validator(mode="after")
    def check_inputs(self):
        if not self.valid_inputs or len(set(self.valid_inputs)) != len(self.valid_inputs):
            raise ValueError("valid_inputs must be nonempty and unique")
        if any(i < 0 or i >= 2**self.public.n_qubits for i in self.valid_inputs):
            raise ValueError("input outside register")
        return self


class Protocol(StrictModel):
    version: str = "composition-v1-draft"
    seed: int = 1
    max_attempts: int = Field(default=3, ge=1, le=3)
    max_new_tokens: int = Field(default=2048, gt=0)
    planner_max_tokens: int = Field(default=2048, gt=0)
    critic_max_tokens: int = Field(default=2048, gt=0)
    context_length: int = Field(default=16384, gt=0)
    decoding: Literal["greedy"] = "greedy"
    dtype: Literal["bf16"] = "bf16"
    profiles: dict[str, str] = Field(default_factory=dict)
    versions: dict[str, str] = Field(default_factory=dict)
    hashes: dict[str, str] = Field(default_factory=dict)
    partitions: dict[Partition, list[str]] = Field(default_factory=dict)

    @model_validator(mode="after")
    def unique_ids(self):
        ids = [item for items in self.partitions.values() for item in items]
        if len(ids) != len(set(ids)):
            raise ValueError("task IDs must be globally unique")
        return self


def load_protocol(path: Path) -> Protocol:
    return Protocol.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))


class Catalog(StrictModel):
    tasks: list[EvaluationTask]
    partitions: dict[Partition, list[str]]

    @model_validator(mode="after")
    def validate_partitions(self):
        by_id = {task.public.id: task for task in self.tasks}
        if len(by_id) != len(self.tasks):
            raise ValueError("duplicate task IDs")
        seen = []
        for split, count in (("test", 20), ("dev", 10)):
            for group in "ABC":
                key = f"{split}_{group}"
                ids = self.partitions.get(key, [])
                if len(ids) != count:
                    raise ValueError(f"{key} requires {count} tasks")
                if any(tid not in by_id or by_id[tid].group != group for tid in ids):
                    raise ValueError(f"wrong group or unknown task in {key}")
                seen.extend(ids)
        if len(set(seen)) != len(seen) or set(seen) != set(by_id):
            raise ValueError("partitions must cover every task exactly once")
        reserved_schemas = {by_id[i].schema_id for i in self.partitions["test_B"]}
        if len(reserved_schemas) < 5:
            raise ValueError("test_B requires at least five schemas")
        development = [
            by_id[i] for key, ids in self.partitions.items() if key.startswith("dev_") for i in ids
        ]
        if reserved_schemas & {t.schema_id for t in development}:
            raise ValueError("reserved schema occurs in development")
        families = [by_id[i].family for i in self.partitions["test_C"]]
        if len(set(families)) != 2 or any(families.count(f) != 10 for f in set(families)):
            raise ValueError("test_C requires two families of ten")
        if set(families) & {t.family for t in development}:
            raise ValueError("reserved family occurs in development")
        return self


def load_catalog(path: Path) -> Catalog:
    return Catalog.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
