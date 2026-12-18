"""Syndrome lookup and decoding for the three-qubit bit-flip code."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import ClassVar

from recovery import RecoveryAction as SharedRecoveryAction


class SyndromeDecoder(ABC):
    """Syndrome-to-recovery interface."""

    @abstractmethod
    def decode(self, syndrome: str) -> SharedRecoveryAction:
        raise NotImplementedError


class BitFlipSyndromeDecoder(SyndromeDecoder):
    table: ClassVar[dict[str, SharedRecoveryAction]] = {
        "00": SharedRecoveryAction("I"),
        "01": SharedRecoveryAction("X", (0,)),
        "11": SharedRecoveryAction("X", (1,)),
        "10": SharedRecoveryAction("X", (2,)),
    }

    def decode(self, syndrome: str) -> SharedRecoveryAction:
        if not isinstance(syndrome, str):
            raise ValueError("syndrome must be a string")
        if len(syndrome) != 2 or any(bit not in "01" for bit in syndrome):
            raise ValueError("syndrome must contain exactly two binary bits")
        try:
            return self.table[syndrome]
        except KeyError as exc:
            raise ValueError(f"unsupported syndrome: {syndrome}") from exc


@dataclass(frozen=True)
class RecoveryAction:
    """A recovery operation selected by a syndrome."""

    syndrome: str
    data_qubit: int | None
    pauli: str


BIT_FLIP_SYNDROME_TABLE = {
    "00": RecoveryAction("00", None, "I"),
    "01": RecoveryAction("01", 0, "X"),
    "11": RecoveryAction("11", 1, "X"),
    "10": RecoveryAction("10", 2, "X"),
}


def normalize_bit_flip_syndrome(syndrome: str) -> str:
    """Return a two-bit syndrome or raise for unsupported input."""
    BitFlipSyndromeDecoder().decode(syndrome)
    return syndrome


def decode_bit_flip_syndrome(syndrome: str) -> RecoveryAction:
    """Map a bit-flip syndrome to one recovery operation."""
    normalized = normalize_bit_flip_syndrome(syndrome)
    try:
        return BIT_FLIP_SYNDROME_TABLE[normalized]
    except KeyError as exc:
        raise ValueError(f"unsupported syndrome: {normalized}") from exc


def decode_phase_flip_syndrome(syndrome: str) -> RecoveryAction:
    """Map a phase-flip syndrome to the corresponding X recovery in H basis."""
    return decode_bit_flip_syndrome(syndrome)
