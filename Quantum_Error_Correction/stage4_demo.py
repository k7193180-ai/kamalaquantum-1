"""Stage 4 demonstration: three-qubit quantum phase-flip code."""

from __future__ import annotations

from qiskit import QuantumCircuit
from qiskit.quantum_info import (
    DensityMatrix,
    Statevector,
    partial_trace,
    state_fidelity,
)
from qiskit_aer import AerSimulator

from qec_phase_encoders import (
    DATA_QUBITS,
    build_phase_flip_circuit,
)
from syndrome_decoder import decode_phase_flip_syndrome


def logical_phase_density(theta: float, phi: float) -> DensityMatrix:
    """Return the target logical phase-code density matrix."""
    unitary = QuantumCircuit(5)
    unitary.u(theta, phi, 0.0, 0)
    unitary.cx(0, 1)
    unitary.cx(0, 2)
    for qubit in DATA_QUBITS:
        unitary.h(qubit)
    return partial_trace(Statevector(unitary), [3, 4])


def statevector_test(
    *,
    theta: float,
    phi: float,
    error_position: int | None,
) -> tuple[float, str]:
    """Recover an arbitrary state after no error or one Z error."""
    circuit = QuantumCircuit(5)
    circuit.u(theta, phi, 0.0, 0)
    circuit.cx(0, 1)
    circuit.cx(0, 2)
    for qubit in DATA_QUBITS:
        circuit.h(qubit)

    if error_position is not None:
        circuit.z(error_position)

    for qubit in DATA_QUBITS:
        circuit.h(qubit)
    circuit.cx(0, 3)
    circuit.cx(1, 3)
    circuit.cx(1, 4)
    circuit.cx(2, 4)

    if error_position is not None:
        circuit.x(error_position)

    for qubit in DATA_QUBITS:
        circuit.h(qubit)

    recovered_data = partial_trace(Statevector(circuit), [3, 4])
    target = logical_phase_density(theta, phi)
    fidelity = state_fidelity(recovered_data, target)
    expected_syndrome = {None: "00", 0: "01", 1: "11", 2: "10"}
    return float(fidelity), expected_syndrome[error_position]


def measured_syndrome_counts(
    *,
    theta: float,
    phi: float,
    error_position: int | None,
) -> dict[str, int]:
    circuit, _, _ = build_phase_flip_circuit(
        theta=theta,
        phi=phi,
        error_position=error_position,
    )
    return (
        AerSimulator(method="statevector")
        .run(circuit, shots=1000)
        .result()
        .get_counts()
    )


def main() -> None:
    print("=== Three-Qubit Quantum Phase-Flip Code ===")
    print("\nSyndrome lookup:")
    for syndrome in ("00", "01", "11", "10"):
        action = decode_phase_flip_syndrome(syndrome)
        target = (
            "no recovery"
            if action.data_qubit is None
            else f"X on q{action.data_qubit} in H basis"
        )
        print(f"  {syndrome} -> {target}")

    theta = 1.1
    phi = 0.7
    print(
        "\nIdeal statevector test:"
        f" theta={theta:.3f}, phi={phi:.3f}"
    )
    for error_position in (None, 0, 1, 2):
        fidelity, syndrome = statevector_test(
            theta=theta,
            phi=phi,
            error_position=error_position,
        )
        label = "no error" if error_position is None else f"Z on q{error_position}"
        print(
            f"  {label:<10} expected syndrome {syndrome}; "
            f"data-state fidelity={fidelity:.12f}"
        )

    print("\nMeasured Aer counts (1000 shots):")
    for error_position in (None, 0, 1, 2):
        counts = measured_syndrome_counts(
            theta=theta,
            phi=phi,
            error_position=error_position,
        )
        label = "no error" if error_position is None else f"Z on q{error_position}"
        print(f"  {label:<10} {dict(sorted(counts.items()))}")

    print(
        "\nLimitation: this stage demonstrates correction of one Z error."
        "\nIt does not correct arbitrary X or Y errors."
    )


if __name__ == "__main__":
    main()
