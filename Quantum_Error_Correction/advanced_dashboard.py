"""Dependency-light Tkinter dashboard for the advanced QEC system."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
import json

from advanced_core import run_controlled_correction
from adaptive_recommendation import apply_recommendation, recommend_code
from code_comparison import compare_codes
from ml_assisted_decoder import evaluate_ml_decoder
from performance_analysis import evaluate_performance
from combined_noise import evaluate_combined_noise
from advanced_visualisation import (
    plot_code_comparison,
    plot_confusion_matrix,
    plot_performance,
)
from simulation_history import append_history


class QuantumErrorDashboard:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Adaptive Quantum Error Correction Dashboard")
        self.root.geometry("1050x720")
        self.history: list[str] = []

        controls = ttk.Frame(root, padding=12)
        controls.pack(side=tk.LEFT, fill=tk.Y)

        self.code = tk.StringVar(value="bit-flip")
        self.pauli = tk.StringVar(value="X")
        self.qubit = tk.StringVar(value="0")
        self.mode = tk.StringVar(value="automatic")
        self.probability = tk.StringVar(value="0.10")
        self.override_code = tk.StringVar(value="measured")

        self._add_select(controls, "Correction code", self.code, ("bit-flip", "phase-flip", "shor"))
        self._add_select(controls, "Error type", self.pauli, ("X", "Y", "Z"))
        self._add_select(controls, "Affected qubit", self.qubit, tuple(str(i) for i in range(9)))
        self._add_select(controls, "Correction mode", self.mode, ("automatic", "manual"))
        ttk.Label(controls, text="Noise probability").pack(anchor=tk.W)
        ttk.Entry(controls, textvariable=self.probability, width=12).pack(pady=(0, 8))
        ttk.Label(controls, text="Recommendation override").pack(anchor=tk.W)
        ttk.Combobox(
            controls,
            textvariable=self.override_code,
            values=("measured", "bit-flip", "phase-flip", "shor"),
            state="readonly",
            width=20,
        ).pack(pady=(0, 8))

        ttk.Button(controls, text="Run Automatic/Manual Test", command=self.run_test).pack(fill=tk.X, pady=4)
        ttk.Button(controls, text="Run Performance Analysis", command=self.run_performance).pack(fill=tk.X, pady=4)
        ttk.Button(controls, text="Compare Correction Codes", command=self.run_comparison).pack(fill=tk.X, pady=4)
        ttk.Button(controls, text="Adaptive Recommendation", command=self.run_recommendation).pack(fill=tk.X, pady=4)
        ttk.Button(controls, text="Train/Test ML Decoder", command=self.run_ml).pack(fill=tk.X, pady=4)
        ttk.Button(controls, text="Evaluate Combined Noise", command=self.run_combined_noise).pack(fill=tk.X, pady=4)
        ttk.Button(controls, text="Show Simulation History", command=self.show_history).pack(fill=tk.X, pady=4)

        output_frame = ttk.Frame(root, padding=12)
        output_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        ttk.Label(output_frame, text="Simulation Output", font=("TkDefaultFont", 12, "bold")).pack(anchor=tk.W)
        self.output = tk.Text(output_frame, width=92, height=38)
        self.output.pack(fill=tk.BOTH, expand=True)

    def _add_select(
        self,
        parent: ttk.Frame,
        label: str,
        variable: tk.StringVar,
        values: tuple[str, ...],
    ) -> None:
        ttk.Label(parent, text=label).pack(anchor=tk.W)
        ttk.Combobox(parent, textvariable=variable, values=values, state="readonly", width=20).pack(pady=(0, 8))

    def append(self, text: str) -> None:
        self.output.insert(tk.END, text + "\n")
        self.output.see(tk.END)
        self.history.append(text)

    def run_test(self) -> None:
        try:
            qubit = int(self.qubit.get())
            code = self.code.get()
            if code in ("bit-flip", "phase-flip") and qubit > 2:
                raise ValueError(
                    f"{code} code supports affected qubits 0, 1, and 2"
                )
            result = run_controlled_correction(
                code=code,
                pauli=self.pauli.get(),
                qubit=qubit,
                mode=self.mode.get(),
            )
            self.append(
                f"[Controlled Test] code={result.code}, error={result.pauli}@q{result.qubit}, "
                f"mode={result.mode}"
            )
            self.append(f"syndrome={result.syndrome}, detected={result.detected_error}@q{result.detected_qubit}")
            self.append(f"correction={result.correction.pauli} qubits={result.correction.qubits}")
            self.append(f"fidelity_before={result.fidelity_before:.12f}")
            self.append(f"fidelity_after={result.fidelity_after:.12f}")
            self.append(f"successful={result.successful}")
            self.append(result.explanation)
            append_history(
                {
                    "module": "controlled-test",
                    "code": result.code,
                    "pauli": result.pauli,
                    "qubit": result.qubit,
                    "mode": result.mode,
                    "syndrome": result.syndrome,
                    "fidelity_before": result.fidelity_before,
                    "fidelity_after": result.fidelity_after,
                    "successful": result.successful,
                }
            )
        except (ValueError, RuntimeError) as exc:
            self.append(f"ERROR: {exc}")

    def run_performance(self) -> None:
        try:
            probability = float(self.probability.get())
            row = evaluate_performance(
                code=self.code.get(),
                pauli=self.pauli.get(),
                probability=probability,
                runs=30,
            )
            self.append(
                f"[Performance] code={row.code}, p={row.physical_error_probability:.4f}, "
                f"runs={row.runs}"
            )
            self.append(f"uncorrected success={row.uncorrected_success_rate:.4f}")
            self.append(f"corrected success={row.success_rate:.4f}")
            self.append(f"mean fidelity before={row.fidelity_before:.6f}")
            self.append(f"mean fidelity after={row.fidelity_after:.6f}")
            probabilities = (
                0.0,
                probability * 0.5,
                probability,
                min(1.0, probability * 1.5),
            )
            uncorrected = []
            corrected = []
            for index, sample_probability in enumerate(probabilities):
                sample = evaluate_performance(
                    code=self.code.get(),
                    pauli=self.pauli.get(),
                    probability=sample_probability,
                    runs=10,
                    seed=2026 + index,
                )
                uncorrected.append(sample.uncorrected_success_rate)
                corrected.append(sample.success_rate)
            plot_performance(
                probabilities,
                uncorrected,
                corrected,
                output_path="advanced_performance.png",
            )
            append_history(
                {
                    "module": "performance",
                    "code": row.code,
                    "pauli": row.pauli,
                    "probability": row.physical_error_probability,
                    "uncorrected_success": row.uncorrected_success_rate,
                    "corrected_success": row.success_rate,
                    "fidelity_before": row.fidelity_before,
                    "fidelity_after": row.fidelity_after,
                }
            )
            self.append("plot=advanced_performance.png")
        except (ValueError, RuntimeError) as exc:
            self.append(f"ERROR: {exc}")

    def run_comparison(self) -> None:
        try:
            probability = float(self.probability.get())
            rows = compare_codes(
                pauli=self.pauli.get(),
                probability=probability,
                runs=20,
            )
            self.append("[Code Comparison]")
            for row in rows:
                self.append(
                    f"{row.code}: physical_qubits={row.physical_qubits}, "
                    f"ancillas={row.ancillas}, success={row.result.success_rate:.4f}, "
                    f"fidelity_after={row.result.fidelity_after:.6f}"
                )
            append_history(
                {
                    "module": "code-comparison",
                    "pauli": self.pauli.get(),
                    "probability": probability,
                    "rows": [
                        {
                            "code": row.code,
                            "physical_qubits": row.physical_qubits,
                            "success_rate": row.result.success_rate,
                            "fidelity_after": row.result.fidelity_after,
                        }
                        for row in rows
                    ],
                }
            )
            plot_code_comparison(rows, output_path="advanced_code_comparison.png")
            self.append("plot=advanced_code_comparison.png")
        except (ValueError, RuntimeError) as exc:
            self.append(f"ERROR: {exc}")

    def run_recommendation(self) -> None:
        try:
            recommendation, _ = recommend_code(
                pauli=self.pauli.get(),
                probability=float(self.probability.get()),
                runs=20,
            )
            override = self.override_code.get()
            recommendation = apply_recommendation(
                recommendation=recommendation,
                override_code=None if override == "measured" else override,
            )
            self.append("[Adaptive Recommendation]")
            self.append(recommendation.explanation)
            self.append(f"recommended={recommendation.recommended_code}")
            self.append(f"support={recommendation.support}")
        except (ValueError, RuntimeError) as exc:
            self.append(f"ERROR: {exc}")

    def run_ml(self) -> None:
        try:
            result = evaluate_ml_decoder(test_size=0.30)
            self.append("[ML-Assisted Decoder]")
            self.append(f"train patterns={result.train_patterns}, test patterns={result.test_patterns}")
            self.append(f"ML accuracy={result.model_accuracy:.4f}")
            self.append(f"traditional lookup accuracy={result.traditional_accuracy:.4f}")
            self.append("ML decoder uses a held-out 30% test split and decision-tree training.")
            append_history(
                {
                    "module": "ml-decoder",
                    "model_accuracy": result.model_accuracy,
                    "traditional_accuracy": result.traditional_accuracy,
                    "train_patterns": result.train_patterns,
                    "test_patterns": result.test_patterns,
                }
            )
            plot_confusion_matrix(
                result.labels,
                result.confusion,
                output_path="advanced_ml_confusion_matrix.png",
            )
            self.append("plot=advanced_ml_confusion_matrix.png")
        except (ValueError, RuntimeError, ImportError) as exc:
            self.append(f"ERROR: {exc}")

    def run_combined_noise(self) -> None:
        try:
            probability = float(self.probability.get())
            row = evaluate_combined_noise(
                code=self.code.get(),
                probability=probability,
                runs=30,
            )
            self.append(
                f"[Combined Noise] code={row.code}, p={row.probability:.4f}, "
                f"X/Y/Z={row.x_probability:.4f}/{row.y_probability:.4f}/{row.z_probability:.4f}"
            )
            self.append(f"success={row.success_rate:.4f}")
            self.append(f"mean fidelity before={row.mean_fidelity_before:.6f}")
            self.append(f"mean fidelity after={row.mean_fidelity_after:.6f}")
            append_history(
                {
                    "module": "combined-noise",
                    "code": row.code,
                    "probability": row.probability,
                    "success_rate": row.success_rate,
                    "fidelity_before": row.mean_fidelity_before,
                    "fidelity_after": row.mean_fidelity_after,
                }
            )
        except (ValueError, RuntimeError) as exc:
            self.append(f"ERROR: {exc}")

    def show_history(self) -> None:
        from simulation_history import load_history

        try:
            history = load_history()
            self.append("[Simulation History]")
            if not history:
                self.append("No saved simulations.")
                return
            for record in history[-10:]:
                self.append(str(record))
        except (ValueError, json.JSONDecodeError) as exc:
            self.append(f"ERROR: {exc}")


def main() -> None:
    root = tk.Tk()
    QuantumErrorDashboard(root)
    root.mainloop()


if __name__ == "__main__":
    main()
