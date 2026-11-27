import pytest
from pydantic import ValidationError

from bench.composition.schema import Protocol, PublicTask


@pytest.mark.parametrize("n", [3, 8])
def test_supported_width(n):
    assert PublicTask(id="a", statement="Prepare state", n_qubits=n).n_qubits == n


@pytest.mark.parametrize("n", [2, 9])
def test_unsupported_width(n):
    with pytest.raises(ValidationError):
        PublicTask(id="a", statement="Prepare state", n_qubits=n)


def test_public_task_rejects_reference():
    with pytest.raises(ValidationError):
        PublicTask(id="a", statement="Prepare state", n_qubits=3, reference_path="secret")


def test_protocol_rejects_extra_attempts():
    with pytest.raises(ValidationError):
        Protocol(max_attempts=4)


def test_protocol_rejects_duplicate_ids():
    with pytest.raises(ValidationError):
        Protocol(partitions={"test_A": ["a"], "dev_A": ["a"]})


def test_protocol_rejects_unknown_partition():
    with pytest.raises(ValidationError):
        Protocol(partitions={"unknown": ["a"]})
