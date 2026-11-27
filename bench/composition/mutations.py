"""Mutations derived from actual gates, with equivalent changes explicitly reported."""

from qiskit import QuantumCircuit


def targeted_mutations(circuit):
    n = circuit.num_qubits
    for index, instruction in enumerate(circuit.data):
        op = instruction.operation
        qs = [circuit.find_bit(q).index for q in instruction.qubits]
        if op.name in {"cx", "cp", "cry", "crz", "cz"} and len(qs) == 2:
            mutant = circuit.copy()
            mutant.data[index] = instruction.replace(
                qubits=(mutant.qubits[qs[1]], mutant.qubits[qs[0]])
            )
            yield f"control_target_swap:{index}:{op.name}", mutant
        if op.name in {"p", "cp", "rx", "ry", "rz", "rzz"}:
            mutant = QuantumCircuit(n)
            for j, item in enumerate(circuit.data):
                gate = item.operation.inverse() if j == index else item.operation
                mutant.append(gate, [circuit.find_bit(q).index for q in item.qubits])
            yield f"angle_sign:{index}:{op.name}", mutant
    for index in range(len(circuit.data) - 1):
        mutant = circuit.copy()
        first, second = mutant.data[index], mutant.data[index + 1]
        mutant.data[index], mutant.data[index + 1] = second, first
        yield f"order_swap:{index}", mutant
