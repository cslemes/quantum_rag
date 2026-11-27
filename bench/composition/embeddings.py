"""Exact spectator-preserving embeddings with explicit qubit mappings."""

import numpy as np


def embed_indices(values, wires):
    values = np.asarray(values, dtype=int)
    result = np.zeros_like(values)
    for bit, wire in enumerate(wires):
        result |= ((values >> bit) & 1) << wire
    return result


def embedded_action(matrix, width, wires, valid_inputs):
    matrix = np.asarray(matrix)
    if matrix.shape != (2 ** len(wires), 2 ** len(wires)):
        raise ValueError("Expected a square action for the mapped qubits")
    if len(set(wires)) != len(wires) or any(w < 0 or w >= width for w in wires):
        raise ValueError("Invalid qubit mapping")
    inputs = np.asarray(valid_inputs, dtype=int)
    local = np.zeros_like(inputs)
    for bit, wire in enumerate(wires):
        local |= ((inputs >> wire) & 1) << bit
    mask = sum(1 << w for w in wires)
    rows = embed_indices(np.arange(matrix.shape[0]), wires)
    action = np.zeros((2**width, len(inputs)), dtype=complex)
    for column, value in enumerate(inputs):
        action[rows | (value & ~mask), column] = matrix[:, local[column]]
    return action
