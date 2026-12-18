"""Combined Pauli-noise simulation and adaptive code evaluation."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, partial_trace, state_fidelity

from advanced_core import run_controlled_correction
from qec_encoders import encode_bit_flip
from qec_phase_encoders import encode_phase_flip


@dataclass(frozen=True)
class CombinedNoiseRow:
    code: str
    probability: float
    x_probability: float
    y_probability: float
    z_probability: float
    runs: int
    success_rate: float
    mean_fidelity_before: float
    mean_fidelity_after: float
    corrected_runs: int


def _unsupported_fidelity(code: str, pauli: str, qubit: int) -> tuple[float, float]:
    """Measure an unsupported Pauli without applying a correction."""
    if code == "bit-flip":
        source = encode_bit_flip(1.1, 0.7)
    elif code == "phase-flip":
        source = encode_phase_flip(1.1, 0.7)
    else:
        raise ValueError("Shor unsupported-fidelity helper is not required")

    circuit = QuantumCircuit(5)
    circuit.compose(source, qubits=range(5), inplace=True)
    if pauli == "X":
        circuit.x(qubit)
    elif pauli == "Z":
        circuit.z(qubit)
    elif pauli == "Y":
        circuit.y(qubit)

    target = partial_trace(Statevector(source), [3, 4])
    noisy = partial_trace(Statevector(circuit), [3, 4])
    fidelity = float(state_fidelity(noisy, target))
    return fidelity, fidelity


def evaluate_combined_noise(
    *,
    code: str,
    probability: float,
    runs: int = 30,
    seed: int = 2026,
) -> CombinedNoiseRow:
    """Evaluate a depolarizing-style equal X/Y/Z Pauli channel.

    Probability is split equally among X, Y, and Z. The equal distribution
    is explicit and avoids inventing a hardware-specific noise model.
    """
    if code not in ("bit-flip", "phase-flip", "shor"):
        raise ValueError("code must be bit-flip, phase-flip, or shor")
    if not 0.0 <= probability <= 1.0:
        raise ValueError("probability must be between 0 and 1")
    if runs <= 0:
        raise ValueError("runs must be positive")

    rng = np.random.default_rng(seed)
    qubit_count = 3 if code in ("bit-flip", "phase-flip") else 9
    paulis = ("X", "Y", "Z")
    pauli_probability = probability / 3.0
    successes = 0
    fidelity_before = []
    fidelity_after = []
    corrected_runs = 0

    for trial in range(runs):
        if rng.random() >= probability:
            successes += 1
            fidelity_before.append(1.0)
            fidelity_after.append(1.0)
            continue

        channel_choice = int(rng.integers(3))
        pauli = paulis[channel_choice]
        qubit = int(rng.integers(qubit_count))

        if (code == "bit-flip" and pauli != "X") or (
            code == "phase-flip" and pauli != "Z"
        ):
            fidelity_before_value, fidelity_after_value = _unsupported_fidelity(
                code,
                pauli,
                qubit,
            )
            fidelity_before.append(fidelity_before_value)
            fidelity_after.append(fidelity_after_value)
            continue

        automatic = run_controlled_correction(
            code=code,
            pauli=pauli,
            qubit=qubit,
            mode="automatic",
            shots=100,
            seed=seed + trial,
        )
        successes += int(automatic.successful)
        fidelity_before.append(automatic.fidelity_before)
        fidelity_after.append(automatic.fidelity_after)
        corrected_runs += 1

    return CombinedNoiseRow(
        code=code,
        probability=float(probability),
        x_probability=pauli_probability,
        y_probability=pauli_probability,
        z_probability=pauli_probability,
        runs=runs,
        success_rate=successes / runs,
        mean_fidelity_before=float(np.mean(fidelity_before)),
        mean_fidelity_after=float(np.mean(fidelity_after)),
        corrected_runs=corrected_runs,
    )
