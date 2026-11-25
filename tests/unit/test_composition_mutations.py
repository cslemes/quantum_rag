from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator

from bench.composition.mutations import targeted_mutations
from qcagent.validators.subspace import equivalent_subspace


def test_targeted_errors_change_action_without_changing_source():
    circuit = QuantumCircuit(3)
    circuit.ry(0.37, 0)
    circuit.cx(0, 1)
    circuit.rz(0.23, 1)
    original = Operator(circuit).data
    detected = set()
    for name, mutant in targeted_mutations(circuit):
        if not equivalent_subspace(Operator(mutant).data, original):
            detected.add(name.split(":")[0])
    assert detected == {"control_target_swap", "angle_sign", "order_swap"}
    assert equivalent_subspace(Operator(circuit).data, original)


def test_symmetric_control_swap_is_not_a_fault():
    circuit = QuantumCircuit(3)
    circuit.cz(0, 1)
    name, mutant = next(targeted_mutations(circuit))
    assert name.startswith("control_target_swap:")
    assert equivalent_subspace(Operator(mutant).data, Operator(circuit).data)
