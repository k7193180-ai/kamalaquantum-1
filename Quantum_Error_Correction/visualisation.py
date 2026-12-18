"""Shared plotting helpers for project demonstrations."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

from qec_benchmark import BenchmarkRow


def plot_benchmark(
    rows: list[BenchmarkRow],
    output_path: str | Path,
) -> Path:
    """Plot unencoded and repetition-code logical error rates."""
    figure, axis = plt.subplots(figsize=(8, 5))
    axis.plot(
        [row.physical_error_probability for row in rows],
        [row.unencoded_error_rate for row in rows],
        marker="o",
        label="Unencoded X error",
    )
    axis.plot(
        [row.physical_error_probability for row in rows],
        [row.encoded_error_rate for row in rows],
        marker="o",
        label="Three-qubit encoded logical error",
    )
    axis.set_xlabel("Physical bit-flip probability")
    axis.set_ylabel("Estimated logical error rate")
    axis.set_title("Three-Qubit Repetition Code under Independent X Noise")
    axis.grid(True, alpha=0.3)
    axis.legend()
    figure.tight_layout()

    path = Path(output_path)
    figure.savefig(path, dpi=150)
    plt.close(figure)
    return path
