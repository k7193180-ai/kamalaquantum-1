"""Shared recovery-action types and validation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from qiskit import QuantumCircuit


Pauli = Literal["I", "X", "Y", "Z"]


@dataclass(frozen=True)
class RecoveryAction:
    """One validated recovery operation."""

    pauli: Pauli
    qubits: tuple[int, ...] = ()

    def is_empty(self) -> bool:
        return self.pauli == "I" and not self.qubits


def apply_recovery(
    circuit: QuantumCircuit,
    action: RecoveryAction,
) -> None:
    """Apply a validated recovery action to a circuit."""
    if action.pauli not in ("I", "X", "Y", "Z"):
        raise ValueError("unsupported Pauli recovery")
    if action.pauli == "I":
        if action.qubits:
            raise ValueError("I recovery cannot target qubits")
        return
    if not action.qubits:
        raise ValueError("non-I recovery requires at least one qubit")
    for qubit in action.qubits:
        if qubit not in range(circuit.num_qubits):
            raise ValueError(f"invalid recovery qubit: {qubit}")
        getattr(circuit, action.pauli.lower())(qubit)
