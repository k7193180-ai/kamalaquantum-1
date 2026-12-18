"""Three-bit classical repetition-code operations.

Encoding: 0 -> 000 and 1 -> 111.
Decoding: the majority of the three received bits.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np


@dataclass(frozen=True)
class SimulationResult:
    """Summary of an independent-bit Monte Carlo experiment."""

    error_probability: float
    trials: int
    failures: int
    simulated_failure_probability: float
    analytical_failure_probability: float

    @property
    def absolute_difference(self) -> float:
        return abs(
            self.simulated_failure_probability
            - self.analytical_failure_probability
        )


def encode(bit: int) -> tuple[int, int, int]:
    """Encode one classical bit as three identical copies."""
    if bit not in (0, 1):
        raise ValueError("bit must be 0 or 1")
    return (bit, bit, bit)


def majority_decode(received: Iterable[int]) -> int:
    """Decode a three-bit codeword using majority voting."""
    bits = tuple(received)
    if len(bits) != 3:
        raise ValueError("a three-bit repetition codeword has exactly 3 bits")
    if any(bit not in (0, 1) for bit in bits):
        raise ValueError("each received bit must be 0 or 1")
    return 1 if sum(bits) >= 2 else 0


def apply_bit_flip(
    codeword: tuple[int, int, int],
    positions: Iterable[int],
) -> tuple[int, int, int]:
    """Flip the codeword bits at the given zero-based positions."""
    result = list(codeword)
    used: set[int] = set()

    for position in positions:
        if position not in (0, 1, 2):
            raise ValueError("position must be 0, 1, or 2")
        if position in used:
            raise ValueError("positions must not contain duplicates")
        used.add(position)
        result[position] ^= 1

    return (result[0], result[1], result[2])


def analytical_failure_probability(error_probability: float) -> float:
    """Return the probability that two or three bits flip independently."""
    if not 0.0 <= error_probability <= 1.0:
        raise ValueError("error_probability must be between 0 and 1")
    p = error_probability
    return 3 * p**2 * (1 - p) + p**3


def simulate_independent_errors(
    error_probability: float,
    trials: int,
    *,
    seed: int = 2026,
) -> SimulationResult:
    """Monte Carlo estimate of decoding failure for both logical bits."""
    if not 0.0 <= error_probability <= 1.0:
        raise ValueError("error_probability must be between 0 and 1")
    if trials <= 0:
        raise ValueError("trials must be a positive integer")

    rng = np.random.default_rng(seed)
    failures = 0

    for original in (0, 1):
        flip_mask = rng.random((trials, 3)) < error_probability
        received = np.full((trials, 3), original, dtype=np.uint8)
        received ^= flip_mask
        decoded = np.sum(received, axis=1) >= 2
        failures += int(np.count_nonzero(decoded != (original == 1)))

    return SimulationResult(
        error_probability=error_probability,
        trials=trials * 2,
        failures=failures,
        simulated_failure_probability=failures / (trials * 2),
        analytical_failure_probability=analytical_failure_probability(
            error_probability
        ),
    )
