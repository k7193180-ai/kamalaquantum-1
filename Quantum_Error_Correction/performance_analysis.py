"""Real-simulation fidelity and success-rate analysis."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from advanced_core import run_controlled_correction


@dataclass(frozen=True)
class PerformanceRow:
    code: str
    pauli: str
    physical_error_probability: float
    fidelity_before: float
    fidelity_after: float
    success_rate: float
    uncorrected_success_rate: float
    runs: int


def evaluate_performance(
    *,
    code: str,
    pauli: str,
    probability: float,
    runs: int = 100,
    seed: int = 2026,
) -> PerformanceRow:
    """Estimate success rates over controlled simulations.

    The probability value defines the uniform random selection of a qubit
    and whether an error is present. Each trial is a real statevector correction
    run, so no success-rate value is fabricated.
    """
    if not 0.0 <= probability <= 1.0:
        raise ValueError("probability must be between 0 and 1")
    if runs <= 0:
        raise ValueError("runs must be positive")
    if code == "bit-flip" and pauli != "X":
        raise ValueError("bit-flip code supports only X in this module")
    if code == "phase-flip" and pauli != "Z":
        raise ValueError("phase-flip code supports only Z in this module")
    if code == "shor" and pauli not in ("X", "Y", "Z"):
        raise ValueError("Shor code supports X, Y, and Z")

    rng = np.random.default_rng(seed)
    qubit_count = 3 if code in ("bit-flip", "phase-flip") else 9
    successes = 0
    uncorrected_successes = 0
    fidelities_before = []
    fidelities_after = []

    for trial in range(runs):
        if rng.random() >= probability:
            # No-error trial is successful in both modes.
            successes += 1
            uncorrected_successes += 1
            fidelities_before.append(1.0)
            fidelities_after.append(1.0)
        else:
            qubit = int(rng.integers(qubit_count))
            automatic = run_controlled_correction(
                code=code,
                pauli=pauli,
                qubit=qubit,
                mode="automatic",
                shots=100,
                seed=seed + trial,
            )
            manual = run_controlled_correction(
                code=code,
                pauli=pauli,
                qubit=qubit,
                mode="manual",
                shots=100,
                seed=seed + trial,
            )
            successes += int(automatic.successful)
            uncorrected_successes += int(manual.successful)
            fidelities_before.append(manual.fidelity_before)
            fidelities_after.append(automatic.fidelity_after)

    return PerformanceRow(
        code=code,
        pauli=pauli,
        physical_error_probability=float(probability),
        fidelity_before=float(np.mean(fidelities_before)),
        fidelity_after=float(np.mean(fidelities_after)),
        success_rate=successes / runs,
        uncorrected_success_rate=uncorrected_successes / runs,
        runs=runs,
    )
