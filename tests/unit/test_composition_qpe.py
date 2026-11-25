from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator

from bench.composition.build_catalog import build_catalog
from bench.composition.builders import build_reference, expected_action
from qcagent.validators.subspace import equivalent_subspace


def test_qpe_checks_all_inputs_and_rejects_output_preparation():
    catalog, params = build_catalog()
    for task in catalog.tasks:
        if task.family != "phase_estimation":
            continue
        n = task.public.n_qubits
        assert task.oracle_kind == "unitary"
        assert task.valid_inputs == list(range(2**n))
        shortcut = QuantumCircuit(n)
        value = params[task.public.id]["phase_numerator"] + (1 << (n - 1))
        for j in range(n):
            if (value >> j) & 1:
                shortcut.x(j)
        expected = expected_action(task, params[task.public.id])
        assert not equivalent_subspace(Operator(shortcut).data, expected)
        assert equivalent_subspace(
            Operator(build_reference(task, params[task.public.id])).data, expected
        )
