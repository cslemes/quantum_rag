import pytest
from qiskit.quantum_info import Operator, Statevector

from bench.composition.main_actions import expected_main_action
from bench.composition.main_references import build_main_reference
from bench.composition.main_requests import load_contracts, make_request
from qcagent.validators.subspace import equivalent_subspace


@pytest.mark.parametrize("cid", [c["id"] for c in load_contracts()])
@pytest.mark.parametrize("width", ["min", "max"])
def test_independent_reference_matches_full_contract(cid, width):
    c = next(c for c in load_contracts() if c["id"] == cid)
    row = make_request(cid, 3, c["n_qubits_min"] if width == "min" else 8)
    circuit = build_main_reference(row)
    assert circuit.num_qubits == row["n_qubits"] and circuit.num_clbits == 0
    action = (
        Statevector.from_instruction(circuit).data[:, None]
        if cid[0] == "S"
        else Operator(circuit).data[:, row["valid_inputs"]]
    )
    assert equivalent_subspace(action, expected_main_action(row))


def test_reference_phase_target_and_dirty_ancilla_mutations_fail():
    for cid in ("S02", "U05", "A04", "A06"):
        row = make_request(cid, 3)
        circuit = build_main_reference(row)
        if cid[0] == "A":
            circuit.x(row["n_qubits"] - 1)
        else:
            circuit.z(0)
        action = (
            Statevector.from_instruction(circuit).data[:, None]
            if cid[0] == "S"
            else Operator(circuit).data[:, row["valid_inputs"]]
        )
        assert not equivalent_subspace(action, expected_main_action(row))
