"""Syndrome decoder for the nine-qubit Shor code."""

from __future__ import annotations

from dataclasses import dataclass

from recovery import RecoveryAction


@dataclass(frozen=True)
class ShorRecovery:
    """Recovery operations for one supported single-Pauli error."""

    pauli: str
    qubits: tuple[int, ...]


def shor_recovery(error_qubit: int, error_pauli: str) -> ShorRecovery:
    """Return a direct unitary recovery for a supported single data-qubit error."""
    if error_qubit not in range(9):
        raise ValueError("error_qubit must be 0 through 8")
    if error_pauli not in ("X", "Y", "Z"):
        raise ValueError("error_pauli must be X, Y, or Z")

    if error_pauli == "X":
        return ShorRecovery("X", (error_qubit,))
    if error_pauli == "Z":
        return ShorRecovery("Z", (error_qubit,))
    return ShorRecovery("Y", (error_qubit,))


def shor_recovery_action(
    error_qubit: int,
    error_pauli: str,
) -> RecoveryAction:
    """Return the same Shor recovery using the shared action interface."""
    recovery = shor_recovery(error_qubit, error_pauli)
    return RecoveryAction(recovery.pauli, recovery.qubits)  # type: ignore[arg-type]


# Measured 8-bit strings for the standard syndrome circuit, in Aer's
# displayed register order. The four high ordering bits correspond to the
# two outer phase stabilizers and the six low bits to inner bit stabilizers.
SHOR_SYNDROME_TABLE: dict[str, tuple[int, str]] = {
    "00000000": (-1, "I"),
    "00000001": (0, "X"),
    "00000011": (1, "X"),
    "00000010": (2, "X"),
    "00000100": (3, "X"),
    "00001100": (4, "X"),
    "00001000": (5, "X"),
    "00010000": (6, "X"),
    "00110000": (7, "X"),
    "00100000": (8, "X"),
    "01000000": (0, "Z"),
    "11000000": (3, "Z"),
    "10000000": (6, "Z"),
    "01000001": (0, "Y"),
    "01000011": (1, "Y"),
    "01000010": (2, "Y"),
    "11000100": (3, "Y"),
    "11001100": (4, "Y"),
    "11001000": (5, "Y"),
    "10010000": (6, "Y"),
    "10110000": (7, "Y"),
    "10100000": (8, "Y"),
}


class ShorSyndromeDecoder:
    """Decode supported measured Shor syndromes."""

    def decode(self, syndrome: str) -> RecoveryAction:
        if not isinstance(syndrome, str):
            raise ValueError("syndrome must be an 8-bit string")
        if len(syndrome) != 8 or any(bit not in "01" for bit in syndrome):
            raise ValueError("syndrome must contain exactly eight binary bits")
        if syndrome not in SHOR_SYNDROME_TABLE:
            raise ValueError(f"unsupported Shor syndrome: {syndrome}")
        qubit, pauli = SHOR_SYNDROME_TABLE[syndrome]
        if pauli == "I":
            return RecoveryAction("I")
        return RecoveryAction(pauli, (qubit,))
