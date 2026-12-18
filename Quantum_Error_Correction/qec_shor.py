"""Nine-qubit Shor code encoding and syndrome operations."""

from __future__ import annotations

from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister


DATA_QUBITS = tuple(range(9))
ANCILLA_QUBITS = tuple(range(9, 17))
BLOCKS = ((0, 1, 2), (3, 4, 5), (6, 7, 8))


def encode_shor(
    theta: float,
    phi: float = 0.0,
    lam: float = 0.0,
) -> QuantumCircuit:
    """Encode one arbitrary qubit using the nine-qubit Shor code."""
    circuit = QuantumCircuit(9)
    circuit.u(theta, phi, lam, 0)

    circuit.cx(0, 3)
    circuit.cx(0, 6)

    circuit.h(0)
    circuit.h(3)
    circuit.h(6)

    circuit.cx(0, 1)
    circuit.cx(0, 2)
    circuit.cx(3, 4)
    circuit.cx(3, 5)
    circuit.cx(6, 7)
    circuit.cx(6, 8)

    return circuit


def inject_pauli_error(
    circuit: QuantumCircuit,
    qubit: int,
    pauli: str,
) -> None:
    """Inject X, Z, or Y onto one physical data qubit."""
    if qubit not in DATA_QUBITS:
        raise ValueError("qubit must be one of the nine data qubits")
    if pauli == "X":
        circuit.x(qubit)
    elif pauli == "Z":
        circuit.z(qubit)
    elif pauli == "Y":
        circuit.y(qubit)
    else:
        raise ValueError("pauli must be X, Y, or Z")


def extract_shor_syndrome(circuit: QuantumCircuit) -> None:
    """Extract six intra-block Z parities and two inter-block X parities."""
    bit_ancillas = (9, 10, 11, 12, 13, 14)
    ancilla_index = 0

    for block in BLOCKS:
        circuit.cx(block[0], bit_ancillas[ancilla_index])
        circuit.cx(block[1], bit_ancillas[ancilla_index])
        ancilla_index += 1

        circuit.cx(block[1], bit_ancillas[ancilla_index])
        circuit.cx(block[2], bit_ancillas[ancilla_index])
        ancilla_index += 1

    # Measure X-parity operators on block pairs. H on an ancilla and
    # H on its controlled data interaction implements X stabilizer parity.
    for ancilla, block_qubits in (
        (15, (0, 1, 2, 3, 4, 5)),
        (16, (3, 4, 5, 6, 7, 8)),
    ):
        circuit.h(ancilla)
        for qubit in block_qubits:
            circuit.cx(ancilla, qubit)
        circuit.h(ancilla)


def build_shor_circuit(
    *,
    theta: float,
    phi: float = 0.0,
    lam: float = 0.0,
    error_qubit: int | None = None,
    error_pauli: str = "X",
) -> tuple[QuantumCircuit, QuantumRegister, QuantumRegister, ClassicalRegister]:
    """Build a 17-qubit measured circuit for a Shor-code single-error test."""
    data = QuantumRegister(9, "d")
    ancilla = QuantumRegister(8, "a")
    syndrome = ClassicalRegister(8, "s")
    circuit = QuantumCircuit(data, ancilla, syndrome)

    circuit.u(theta, phi, lam, 0)
    circuit.cx(0, 3)
    circuit.cx(0, 6)
    circuit.h(0)
    circuit.h(3)
    circuit.h(6)
    circuit.cx(0, 1)
    circuit.cx(0, 2)
    circuit.cx(3, 4)
    circuit.cx(3, 5)
    circuit.cx(6, 7)
    circuit.cx(6, 8)

    if error_qubit is not None:
        inject_pauli_error(circuit, error_qubit, error_pauli)

    extract_shor_syndrome(circuit)
    for index, ancilla_qubit in enumerate(ANCILLA_QUBITS):
        circuit.measure(ancilla_qubit, syndrome[index])

    return circuit, data, ancilla, syndrome
