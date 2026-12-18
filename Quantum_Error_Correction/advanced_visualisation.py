"""Matplotlib reports for advanced measured QEC results."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


def plot_code_comparison(
    rows,
    *,
    output_path: str | Path,
) -> Path:
    """Plot measured success and corrected fidelity by code."""
    figure, (success_axis, fidelity_axis) = plt.subplots(
        1,
        2,
        figsize=(11, 4.5),
    )
    names = [row.code for row in rows]
    success = [row.result.success_rate for row in rows]
    fidelity = [row.result.fidelity_after for row in rows]

    success_axis.bar(names, success, color="#4C78A8")
    success_axis.set_ylim(0.0, 1.0)
    success_axis.set_title("Measured Success Rate")
    success_axis.set_ylabel("Success fraction")
    success_axis.grid(axis="y", alpha=0.25)

    fidelity_axis.bar(names, fidelity, color="#F58518")
    fidelity_axis.set_ylim(0.0, 1.0)
    fidelity_axis.set_title("Mean Corrected Fidelity")
    fidelity_axis.set_ylabel("Fidelity")
    fidelity_axis.grid(axis="y", alpha=0.25)

    figure.tight_layout()
    path = Path(output_path)
    figure.savefig(path, dpi=150)
    plt.close(figure)
    return path


def plot_performance(
    probabilities,
    uncorrected_success,
    corrected_success,
    *,
    output_path: str | Path,
) -> Path:
    """Plot actual uncorrected and corrected success across probabilities."""
    figure, axis = plt.subplots(figsize=(8, 5))
    axis.plot(probabilities, uncorrected_success, marker="o", label="Uncorrected")
    axis.plot(probabilities, corrected_success, marker="o", label="Corrected")
    axis.set_xlabel("Physical error probability")
    axis.set_ylabel("Success rate")
    axis.set_ylim(0.0, 1.0)
    axis.set_title("Measured Correction Performance")
    axis.grid(True, alpha=0.3)
    axis.legend()
    figure.tight_layout()

    path = Path(output_path)
    figure.savefig(path, dpi=150)
    plt.close(figure)
    return path


def plot_confusion_matrix(
    labels,
    matrix,
    *,
    output_path: str | Path,
) -> Path:
    """Plot an ML confusion matrix from a real held-out evaluation."""
    figure, axis = plt.subplots(figsize=(10, 8))
    matrix_array = np.asarray(matrix)
    image = axis.imshow(matrix_array, cmap="Blues")
    axis.set_xticks(range(len(labels)), labels=labels, rotation=75, ha="right")
    axis.set_yticks(range(len(labels)), labels=labels)
    axis.set_xlabel("Predicted")
    axis.set_ylabel("Actual")
    axis.set_title("ML Decoder Confusion Matrix")
    figure.colorbar(image, ax=axis)
    figure.tight_layout()

    path = Path(output_path)
    figure.savefig(path, dpi=150)
    plt.close(figure)
    return path
