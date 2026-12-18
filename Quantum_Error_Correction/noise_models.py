"""Qiskit Aer noise-model helpers for project benchmarks."""

from __future__ import annotations

from qiskit_aer.noise import NoiseModel, depolarizing_error


def depolarizing_noise_model(
    physical_error_probability: float,
    *,
    include_two_qubit: bool = True,
) -> NoiseModel:
    """Create a local depolarizing model for one- and two-qubit gates."""
    if not 0.0 <= physical_error_probability <= 1.0:
        raise ValueError("physical_error_probability must be between 0 and 1")

    noise_model = NoiseModel()
    one_qubit = depolarizing_error(physical_error_probability, 1)
    noise_model.add_all_qubit_quantum_error(one_qubit, ["u", "h", "x", "z", "y"])

    if include_two_qubit:
        two_qubit = depolarizing_error(physical_error_probability, 2)
        noise_model.add_all_qubit_quantum_error(two_qubit, ["cx"])

    return noise_model
