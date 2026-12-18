"""Adaptive code selection based on measured simulation performance."""

from __future__ import annotations

from dataclasses import dataclass

from code_comparison import compare_codes
from performance_analysis import evaluate_performance


@dataclass(frozen=True)
class Recommendation:
    recommended_code: str
    pauli: str
    probability: float
    success_rate: float
    fidelity_after: float
    physical_qubits: int
    support: str
    explanation: str


def recommend_code(
    *,
    pauli: str,
    probability: float,
    runs: int = 30,
    seed: int = 2026,
) -> tuple[Recommendation, list]:
    """Rank measured candidates by success, corrected fidelity, and qubit cost."""
    rows = compare_codes(
        pauli=pauli,
        probability=probability,
        runs=runs,
        seed=seed,
    )
    if not rows:
        raise ValueError("no applicable code was available")

    def rank(row) -> tuple[float, float, int]:
        return (
            row.result.success_rate,
            row.result.fidelity_after,
            -row.physical_qubits,
        )

    best = max(rows, key=rank)
    explanation = (
        f"Among {len(rows)} applicable code(s), {best.code} produced "
        f"{best.result.success_rate:.4f} measured success and "
        f"{best.result.fidelity_after:.6f} mean corrected fidelity "
        f"using {best.physical_qubits} physical data qubits."
    )
    return (
        Recommendation(
            recommended_code=best.code,
            pauli=pauli,
            probability=probability,
            success_rate=best.result.success_rate,
            fidelity_after=best.result.fidelity_after,
            physical_qubits=best.physical_qubits,
            support=best.supported_scope,
            explanation=explanation,
        ),
        rows,
    )


def apply_recommendation(
    *,
    recommendation: Recommendation,
    override_code: str | None = None,
    runs: int = 30,
    seed: int = 2026,
) -> Recommendation:
    """Allow a user to override a measured recommendation explicitly."""
    if override_code is None:
        return recommendation
    if override_code not in ("bit-flip", "phase-flip", "shor"):
        raise ValueError("override code must be bit-flip, phase-flip, or shor")
    if override_code == "bit-flip" and recommendation.pauli != "X":
        raise ValueError("bit-flip override supports only X errors")
    if override_code == "phase-flip" and recommendation.pauli != "Z":
        raise ValueError("phase-flip override supports only Z errors")

    measured = evaluate_performance(
        code=override_code,
        pauli=recommendation.pauli,
        probability=recommendation.probability,
        runs=runs,
        seed=seed,
    )

    return Recommendation(
        recommended_code=override_code,
        pauli=recommendation.pauli,
        probability=recommendation.probability,
        success_rate=measured.success_rate,
        fidelity_after=measured.fidelity_after,
        physical_qubits={
            "bit-flip": 3,
            "phase-flip": 3,
            "shor": 9,
        }[override_code],
        support="User override; measured ranking remains available",
        explanation=(
            f"User manually overridden recommendation from "
            f"{recommendation.recommended_code} to {override_code}. "
            f"The original measured ranking was "
            f"{recommendation.success_rate:.4f} success and "
            f"{recommendation.fidelity_after:.6f} fidelity."
        ),
    )
