from pathlib import Path

from bench.composition.schema import load_catalog

ROOT = Path(__file__).resolve().parents[2]


def test_concrete_catalog_has_complete_explicit_requests():
    catalog = load_catalog(ROOT / "bench/composition/catalog.yaml")
    assert len(catalog.tasks) == 90
    assert len({t.public.statement for t in catalog.tasks}) == 90
    assert {t.public.n_qubits for t in catalog.tasks} >= {3, 4, 5, 6, 7, 8}
    for task in catalog.tasks:
        assert len(task.public.statement) > 150
        assert "little-endian" in task.public.statement
        assert "qc" in task.public.statement
        assert task.reference_path.endswith(".qpy")
        assert task.valid_inputs
        if task.oracle_kind == "statevector":
            assert task.valid_inputs == [0]
