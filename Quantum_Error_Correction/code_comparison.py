"""Measured comparison of supported quantum error-correction codes."""

from __future__ import annotations

from dataclasses import dataclass

from performance_analysis import PerformanceRow, evaluate_performance


CODE_DETAILS = {
    "bit-flip": {
        "physical_qubits": 3,
        "ancillas": 2,
        "supported_errors": ("X",),
        "scope": "One controlled X error",
    },
    "phase-flip": {
        "physical_qubits": 3,
        "ancillas": 2,
        "supported_errors": ("Z",),
        "scope": "One controlled Z error",
    },
    "shor": {
        "physical_qubits": 9,
        "ancillas": 8,
        "supported_errors": ("X", "Y", "Z"),
        "scope": "One controlled X, Y, or Z error",
    },
}


@dataclass(frozen=True)
class CodeComparisonRow:
    code: str
    physical_qubits: int
    ancillas: int
    supported_scope: str
    result: PerformanceRow


def compare_codes(
    *,
    pauli: str,
    probability: float,
    runs: int = 30,
    seed: int = 2026,
) -> list[CodeComparisonRow]:
    """Measure applicable codes under the same probability and seed settings."""
    if pauli not in ("X", "Y", "Z"):
        raise ValueError("pauli must be X, Y, or Z")

    applicable = [
        code
        for code, details in CODE_DETAILS.items()
        if pauli in details["supported_errors"]
    ]
    rows = []
    for index, code in enumerate(applicable):
        details = CODE_DETAILS[code]
        result = evaluate_performance(
            code=code,
            pauli=pauli,
            probability=probability,
            runs=runs,
            seed=seed + index * 1000,
        )
        rows.append(
            CodeComparisonRow(
                code=code,
                physical_qubits=int(details["physical_qubits"]),
                ancillas=int(details["ancillas"]),
                supported_scope=str(details["scope"]),
                result=result,
            )
        )
    return rows
