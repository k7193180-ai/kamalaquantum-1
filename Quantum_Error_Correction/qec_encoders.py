"""Quantum encoders for the three-qubit bit-flip code."""

from __future__ import annotations

from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister


DATA_QUBITS = (0, 1, 2)
SYNDROME_QUBITS = (3, 4)


def prepare_logical_state(
    circuit: QuantumCircuit,
    qubit: int,
    theta: float,
    phi: float = 0.0,
    lam: float = 0.0,
) -> None:
    """Prepare one arbitrary qubit state with U(theta, phi, lambda)."""
    circuit.u(theta, phi, lam, qubit)


def encode_bit_flip(
    theta: float,
    phi: float = 0.0,
    lam: float = 0.0,
) -> QuantumCircuit:
    """Encode an arbitrary logical qubit with the three-qubit bit-flip code."""
    circuit = QuantumCircuit(5)
    prepare_logical_state(circuit, 0, theta, phi, lam)
    circuit.cx(0, 1)
    circuit.cx(0, 2)
    return circuit


def extract_bit_flip_syndrome(circuit: QuantumCircuit) -> None:
    """Measure Z0 Z1 and Z1 Z2 parity information."""
    circuit.cx(0, 3)
    circuit.cx(1, 3)
    circuit.cx(1, 4)
    circuit.cx(2, 4)


def build_bit_flip_circuit(
    *,
    theta: float,
    phi: float = 0.0,
    lam: float = 0.0,
    error_position: int | None = None,
) -> tuple[QuantumCircuit, QuantumRegister, ClassicalRegister]:
    """Build an ideal, measured syndrome-and-recovery demonstration circuit.

    The order of the two classical bits is ancilla 4 first, ancilla 3 second,
    so the resulting two-bit value is read from left to right as (q4, q3).
    """
    data = QuantumRegister(5, "q")
    syndrome = ClassicalRegister(2, "s")
    circuit = QuantumCircuit(data, syndrome)

    prepare_logical_state(circuit, 0, theta, phi, lam)
    circuit.cx(0, 1)
    circuit.cx(0, 2)

    if error_position is not None:
        if error_position not in DATA_QUBITS:
            raise ValueError("error_position must be 0, 1, or 2")
        circuit.x(error_position)

    extract_bit_flip_syndrome(circuit)
    circuit.measure(3, syndrome[0])
    circuit.measure(4, syndrome[1])

    with circuit.if_test((syndrome, 1)):
        circuit.x(0)
    with circuit.if_test((syndrome, 3)):
        circuit.x(1)
    with circuit.if_test((syndrome, 2)):
        circuit.x(2)

    return circuit, data, syndrome
