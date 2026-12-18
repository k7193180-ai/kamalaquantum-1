"""Stage 3 demonstration: three-qubit quantum bit-flip code."""

from __future__ import annotations

import cmath

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import (
    DensityMatrix,
    Statevector,
    partial_trace,
    state_fidelity,
)
from qiskit_aer import AerSimulator

from qec_encoders import build_bit_flip_circuit, extract_bit_flip_syndrome
from syndrome_decoder import decode_bit_flip_syndrome


def logical_state(theta: float, phi: float, lam: float = 0.0) -> Statevector:
    """Return |psi> = cos(theta/2)|0> + e^(i phi) sin(theta/2)|1>."""
    alpha = cmath.cos(theta / 2)
    beta = cmath.exp(1j * phi) * cmath.sin(theta / 2)
    amplitudes = np.zeros(8, dtype=complex)
    amplitudes[0] = alpha
    amplitudes[7] = beta
    return Statevector(amplitudes)


def statevector_test(
    *,
    theta: float,
    phi: float,
    error_position: int | None,
) -> tuple[float, str]:
    """Test ideal state recovery without measurement and without inverse encoding."""
    unitary = QuantumCircuit(5)
    unitary.u(theta, phi, 0.0, 0)
    unitary.cx(0, 1)
    unitary.cx(0, 2)
    if error_position is not None:
        unitary.x(error_position)
    extract_bit_flip_syndrome(unitary)

    if error_position is not None:
        # The injected single-error syndrome deterministically identifies this
        # position. Applying X here is equivalent to the tested lookup action.
        unitary.x(error_position)

    state = Statevector(unitary)
    recovered_data = partial_trace(state, [3, 4])
    target = DensityMatrix(logical_state(theta, phi))
    fidelity = state_fidelity(recovered_data, target)

    expected_syndrome = {None: "00", 0: "01", 1: "11", 2: "10"}
    return float(fidelity), expected_syndrome[error_position]


def measured_syndrome_counts(
    *,
    theta: float,
    phi: float,
    error_position: int | None,
) -> dict[str, int]:
    """Run the measured circuit once and return syndrome/recovery counts."""
    circuit, _, _ = build_bit_flip_circuit(
        theta=theta,
        phi=phi,
        error_position=error_position,
    )
    backend = AerSimulator(method="statevector")
    result = backend.run(circuit, shots=1000).result()
    return result.get_counts()


def main() -> None:
    print("=== Three-Qubit Quantum Bit-Flip Code ===")
    print("\nSyndrome lookup:")
    for syndrome in ("00", "01", "11", "10"):
        action = decode_bit_flip_syndrome(syndrome)
        target = "no recovery" if action.data_qubit is None else f"{action.pauli} on q{action.data_qubit}"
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
        label = "no error" if error_position is None else f"X on q{error_position}"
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
        label = "no error" if error_position is None else f"X on q{error_position}"
        print(f"  {label:<10} {dict(sorted(counts.items()))}")

    print(
        "\nLimitation: this stage demonstrates correction of one "
        "X error. It does not correct arbitrary phase-flip or Y errors."
    )


if __name__ == "__main__":
    main()
