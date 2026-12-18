"""Stage 5 demonstration: nine-qubit Shor code."""

from __future__ import annotations

from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, partial_trace, state_fidelity
from qiskit_aer import AerSimulator

from qec_shor import (
    ANCILLA_QUBITS,
    BLOCKS,
    build_shor_circuit,
    encode_shor,
    extract_shor_syndrome,
)
from syndrome_shor import shor_recovery


def shor_statevector_test(
    *,
    theta: float,
    phi: float,
    error_qubit: int,
    error_pauli: str,
) -> float:
    """Return logical state fidelity after direct recovery."""
    circuit = QuantumCircuit(17)
    source = encode_shor(theta, phi)
    circuit.compose(
        source,
        qubits=range(9),
        front=True,
        inplace=True,
    )

    if error_pauli == "X":
        circuit.x(error_qubit)
    elif error_pauli == "Z":
        circuit.z(error_qubit)
    else:
        circuit.y(error_qubit)

    recovery = shor_recovery(error_qubit, error_pauli)
    for qubit in recovery.qubits:
        if recovery.pauli == "X":
            circuit.x(qubit)
        elif recovery.pauli == "Z":
            circuit.z(qubit)
        else:
            circuit.y(qubit)

    target = encode_shor(theta, phi)
    target_state = Statevector(target)
    recovered_state = Statevector(circuit)
    recovered_data = partial_trace(recovered_state, list(range(9, 17)))
    return float(state_fidelity(recovered_data, target_state))


def measured_syndrome(error_qubit: int, error_pauli: str) -> str:
    """Run a measured Shor circuit and return its classical syndrome."""
    circuit, _, _, _ = build_shor_circuit(
        theta=1.1,
        phi=0.7,
        error_qubit=error_qubit,
        error_pauli=error_pauli,
    )
    counts = (
        AerSimulator(method="statevector")
        .run(circuit, shots=100)
        .result()
        .get_counts()
    )
    return next(iter(counts))


def main() -> None:
    print("=== Nine-Qubit Shor Code ===")
    print("Blocks:", BLOCKS)

    theta = 1.1
    phi = 0.7
    failures = 0

    for pauli in ("X", "Y", "Z"):
        print(f"\n{pauli} errors:")
        fidelities = []
        for qubit in range(9):
            fidelity = shor_statevector_test(
                theta=theta,
                phi=phi,
                error_qubit=qubit,
                error_pauli=pauli,
            )
            fidelities.append(fidelity)
            if fidelity < 1.0 - 1e-12:
                failures += 1
            print(f"  q{qubit}: fidelity={fidelity:.12f}")
        print(f"  minimum fidelity: {min(fidelities):.12f}")

    print("\nExample measured syndromes:")
    for pauli, qubit in (("X", 0), ("X", 4), ("Z", 7), ("Y", 8)):
        print(f"  {pauli} on q{qubit}: {measured_syndrome(qubit, pauli)}")

    if failures:
        raise SystemExit(f"{failures} Shor recovery checks failed")

    print(
        "\nLimitation: direct recovery is verified for one controlled "
        "Pauli error per run. This is not fault-tolerant operation."
    )


if __name__ == "__main__":
    main()
