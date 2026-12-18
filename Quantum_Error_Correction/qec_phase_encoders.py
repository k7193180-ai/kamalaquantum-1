"""Three-qubit phase-flip code encoding and syndrome extraction."""

from __future__ import annotations

from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister


DATA_QUBITS = (0, 1, 2)
SYNDROME_QUBITS = (3, 4)


def encode_phase_flip(
    theta: float,
    phi: float = 0.0,
    lam: float = 0.0,
) -> QuantumCircuit:
    """Encode alpha|0>+beta|1> as alpha|+++>+beta|--->."""
    circuit = QuantumCircuit(5)
    circuit.u(theta, phi, lam, 0)
    circuit.cx(0, 1)
    circuit.cx(0, 2)
    circuit.h(0)
    circuit.h(1)
    circuit.h(2)
    return circuit


def extract_phase_flip_syndrome(circuit: QuantumCircuit) -> None:
    """Convert phase errors to bit-flip errors, then measure parity."""
    for qubit in DATA_QUBITS:
        circuit.h(qubit)
    circuit.cx(0, 3)
    circuit.cx(1, 3)
    circuit.cx(1, 4)
    circuit.cx(2, 4)


def build_phase_flip_circuit(
    *,
    theta: float,
    phi: float = 0.0,
    lam: float = 0.0,
    error_position: int | None = None,
) -> tuple[QuantumCircuit, QuantumRegister, ClassicalRegister]:
    """Build a measured syndrome-and-recovery circuit for one Z error."""
    data = QuantumRegister(5, "q")
    syndrome = ClassicalRegister(2, "s")
    circuit = QuantumCircuit(data, syndrome)

    circuit.u(theta, phi, lam, 0)
    circuit.cx(0, 1)
    circuit.cx(0, 2)
    for qubit in DATA_QUBITS:
        circuit.h(qubit)

    if error_position is not None:
        if error_position not in DATA_QUBITS:
            raise ValueError("error_position must be 0, 1, or 2")
        circuit.z(error_position)

    extract_phase_flip_syndrome(circuit)
    circuit.measure(3, syndrome[0])
    circuit.measure(4, syndrome[1])

    # After the H basis change, Z errors appear as X errors.
    with circuit.if_test((syndrome, 1)):
        circuit.x(0)
    with circuit.if_test((syndrome, 3)):
        circuit.x(1)
    with circuit.if_test((syndrome, 2)):
        circuit.x(2)

    # Returning the data qubits to the phase-code basis conjugates X back
    # to Z, completing recovery of the original encoded state.
    for qubit in DATA_QUBITS:
        circuit.h(qubit)

    return circuit, data, syndrome
