"""Controlled physical-error benchmarks for encoded and unencoded states."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from qiskit import ClassicalRegister, QuantumCircuit
from qiskit_aer import AerSimulator

from noise_models import depolarizing_noise_model

@dataclass(frozen=True)
class BenchmarkRow:
    physical_error_probability: float
    unencoded_error_rate: float
    encoded_error_rate: float


def unencoded_x_error_rate(
    physical_error_probability: float,
    shots: int,
    *,
    seed: int = 2026,
) -> float:
    """Estimate |0>-basis corruption by one independent X channel."""
    if not 0.0 <= physical_error_probability <= 1.0:
        raise ValueError("physical_error_probability must be between 0 and 1")
    if shots <= 0:
        raise ValueError("shots must be positive")

    rng = np.random.default_rng(seed)
    x_count = int(np.count_nonzero(rng.random(shots) < physical_error_probability))
    return x_count / shots


def encoded_independent_x_error_rate(
    physical_error_probability: float,
    shots: int,
    *,
    seed: int = 2026,
) -> float:
    """Monte Carlo estimate for independent X noise on three data qubits."""
    if not 0.0 <= physical_error_probability <= 1.0:
        raise ValueError("physical_error_probability must be between 0 and 1")
    if shots <= 0:
        raise ValueError("shots must be positive")

    rng = np.random.default_rng(seed)
    flip_counts = rng.random((shots, 3)) < physical_error_probability
    logical_error = np.count_nonzero(flip_counts, axis=1) >= 2
    return float(np.count_nonzero(logical_error) / shots)


def benchmark_x_error_rates(
    probabilities: tuple[float, ...],
    shots: int,
    *,
    seed: int = 2026,
) -> list[BenchmarkRow]:
    """Compare unencoded and three-qubit X-noise behavior."""
    rows = []
    for index, probability in enumerate(probabilities):
        rows.append(
            BenchmarkRow(
                physical_error_probability=probability,
                unencoded_error_rate=unencoded_x_error_rate(
                    probability,
                    shots,
                    seed=seed + index,
                ),
                encoded_error_rate=encoded_independent_x_error_rate(
                    probability,
                    shots,
                    seed=seed + 1000 + index,
                ),
            )
        )
    return rows


def aer_bit_flip_success_rate(
    physical_error_probability: float,
    *,
    error_position: int | None,
    shots: int = 20_000,
    seed: int = 2026,
) -> float:
    """Run a measured 3-qubit bit-flip circuit with Aer depolarizing noise."""
    if not 0.0 <= physical_error_probability <= 1.0:
        raise ValueError("physical_error_probability must be between 0 and 1")
    if shots <= 0:
        raise ValueError("shots must be positive")
    if error_position not in (None, 0, 1, 2):
        raise ValueError("error_position must be None, 0, 1, or 2")

    data = QuantumCircuit(5)
    data.cx(0, 1)
    data.cx(0, 2)
    if error_position is not None:
        data.x(error_position)

    data.cx(0, 3)
    data.cx(1, 3)
    data.cx(1, 4)
    data.cx(2, 4)

    syndrome = ClassicalRegister(2, "s")
    data.add_register(syndrome)
    data.measure(3, syndrome[0])
    data.measure(4, syndrome[1])

    with data.if_test((syndrome, 1)):
        data.x(0)
    with data.if_test((syndrome, 3)):
        data.x(1)
    with data.if_test((syndrome, 2)):
        data.x(2)

    measured_data = ClassicalRegister(3, "d")
    data.add_register(measured_data)
    data.measure(0, measured_data[0])
    data.measure(1, measured_data[1])
    data.measure(2, measured_data[2])

    backend = AerSimulator(
        method="statevector",
        noise_model=depolarizing_noise_model(
            physical_error_probability,
        ),
    )
    counts = backend.run(
        data,
        shots=shots,
        seed_simulator=seed,
    ).result().get_counts()

    successful = 0
    for bitstring, count in counts.items():
        # Qiskit prints classical-register groups from last-added first.
        # Count 000 on the data-register suffix.
        if bitstring.replace(" ", "").endswith("000"):
            successful += count
    return successful / shots
