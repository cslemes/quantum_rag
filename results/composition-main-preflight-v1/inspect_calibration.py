"""Offline descriptive circuit coverage; no student inference or teacher calls."""
import io
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from qiskit import qpy, transpile
from qcagent.validators.sandbox import WorkerPool
from qcagent.validators.static import check_static


def main():
    folder = ROOT / "results/composition-main-collection-v1/calibration"
    rows = [json.loads(line) for line in (folder / "accepted.jsonl").read_text().splitlines()]
    details = []
    with WorkerPool(size=1) as pool:
        for row in rows:
            result = check_static(row["completion"], None, pool)
            if not result.executed or not result.transpiled or not result.circuit_qpy:
                raise RuntimeError(f"Previously accepted code failed replay: {row['id']}")
            (circuit,) = qpy.load(io.BytesIO(result.circuit_qpy))
            raw_counts = dict(Counter(i.operation.name for i in circuit.data))
            item = dict(id=row["id"], schema_id=row["schema_id"], skill_group=row["skill_group"],
                        n_qubits=circuit.num_qubits, raw_instruction_counts=raw_counts)
            if row["skill_group"] == "4":
                flat = transpile(circuit, basis_gates=["u", "cx"], optimization_level=0)
                active = [instruction for instruction in flat.data
                          if instruction.operation.name != "barrier"
                          and any(flat.find_bit(q).index == circuit.num_qubits - 1
                                  for q in instruction.qubits)]
                item.update(ancilla_touched=bool(active), ancilla_gate_count=len(active))
            details.append(item)
    ancillary = [r for r in details if r["skill_group"] == "4"]
    report = dict(
        inspected=len(details), ancilla_contracts=len(ancillary),
        ancilla_touched=sum(r["ancilla_touched"] for r in ancillary),
        raw_unitary_gate_solutions=sum("unitary" in r["raw_instruction_counts"] for r in details),
        raw_state_synthesis_solutions=sum(
            bool({"initialize", "state_preparation", "isometry"} & r["raw_instruction_counts"].keys())
            for r in details),
        limitation="Descriptive circuit usage after transpilation, not proof of compute/uncompute learning. Functional cleanliness was checked independently by the collector.",
        details=details,
    )
    (folder / "circuit_coverage.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k:v for k,v in report.items() if k != "details"}, indent=2))


if __name__ == "__main__":
    main()
