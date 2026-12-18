"""Stage 7 noise-model and performance benchmark demonstration."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

from noise_models import depolarizing_noise_model
from qec_benchmark import aer_bit_flip_success_rate, benchmark_x_error_rates
from visualisation import plot_benchmark


def plot_x_benchmark(
    probabilities: tuple[float, ...],
    *,
    shots: int,
    seed: int,
    output_path: Path,
) -> None:
    rows = benchmark_x_error_rates(probabilities, shots, seed=seed)

    plot_benchmark(rows, output_path)


def main() -> None:
    print("=== Stage 7: Noise and Performance Analysis ===")

    probabilities = (0.01, 0.02, 0.05, 0.10, 0.20)
    shots = 100_000
    rows = benchmark_x_error_rates(probabilities, shots, seed=2026)

    print("\nIndependent-X Monte Carlo comparison:")
    print("p | unencoded | three-qubit encoded")
    for row in rows:
        print(
            f"{row.physical_error_probability:.2f} | "
            f"{row.unencoded_error_rate:.6f} | "
            f"{row.encoded_error_rate:.6f}"
        )

    for probability in (0.01, 0.10):
        model = depolarizing_noise_model(probability)
        print(
            f"\nDepolarizing NoiseModel created for p={probability:.2f}: "
            f"{len(model.to_dict()['errors'])} registered error entries"
        )

    print("\nAer bit-flip recovery success rates:")
    for position in (None, 0, 1, 2):
        success = aer_bit_flip_success_rate(
            0.01,
            error_position=position,
            shots=5000,
            seed=2026,
        )
        label = "no error" if position is None else f"X on q{position}"
        print(f"  {label:<10} success={success:.6f}")

    output_path = Path("stage7_benchmark.png")
    plot_x_benchmark(
        probabilities,
        shots=shots,
        seed=2026,
        output_path=output_path,
    )
    print(f"\nPlot written to: {output_path.resolve()}")

    print(
        "\nInterpretation: the encoded model is only compared for independent "
        "X noise and ideal majority recovery. It does not include syndrome "
        "gate noise, ancilla noise, measurement noise, or fault-tolerance."
    )


if __name__ == "__main__":
    main()
