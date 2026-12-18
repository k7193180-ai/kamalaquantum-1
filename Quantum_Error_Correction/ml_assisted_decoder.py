"""Machine-learning-assisted syndrome decoding trained on real simulations."""

from __future__ import annotations

from dataclasses import dataclass

from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

from advanced_core import run_controlled_correction


@dataclass(frozen=True)
class MLEvaluation:
    model_accuracy: float
    traditional_accuracy: float
    train_patterns: int
    test_patterns: int
    labels: tuple[str, ...]
    confusion: list[list[int]]
    traditional_rows: int


def syndrome_features(syndrome: str, code: str = "unknown") -> list[int]:
    """Convert a syndrome and code context to a fixed-width feature vector."""
    if not syndrome or any(bit not in "01" for bit in syndrome):
        raise ValueError("syndrome must contain only binary digits")
    bits = [int(bit) for bit in syndrome]
    padded = bits + [0] * (8 - len(bits))
    code_value = {"bit-flip": 0, "phase-flip": 1, "shor": 2}.get(code, -1)
    return padded + [code_value]


def build_ml_training_data(seed: int = 2026) -> tuple[list[list[int]], list[str], list[str]]:
    """Generate separated syndrome observations through real Qiskit simulations."""
    features: list[list[int]] = []
    labels: list[str] = []
    syndromes: list[str] = []

    for pauli, code, qubits in (
        ("X", "bit-flip", (0, 1, 2)),
        ("Z", "phase-flip", (0, 1, 2)),
        ("X", "shor", tuple(range(9))),
        ("Y", "shor", tuple(range(9))),
        ("Z", "shor", (0, 3, 6)),
    ):
        for qubit in qubits:
            result = run_controlled_correction(
                code=code,
                pauli=pauli,
                qubit=qubit,
                shots=100,
                seed=seed + qubit + (0 if pauli == "X" else 100),
            )
            if result.syndrome is not None:
                label = f"{code}:{pauli}@q{qubit}"
                features.append(syndrome_features(result.syndrome, code))
                labels.append(label)
                syndromes.append(result.syndrome)

    # Preserve one unique syndrome-pattern class per label. Phase and bit
    # no-error syndromes legitimately overlap, so no duplicates are leaked
    # by representing repeated identical observations in the training split.
    return features, labels, syndromes


def evaluate_ml_decoder(
    *,
    test_size: float = 0.30,
    seed: int = 2026,
) -> MLEvaluation:
    """Train and test a decision-tree decoder on observed syndrome patterns."""
    features, labels, syndromes = build_ml_training_data(seed)
    # Remove duplicate feature/label observations before splitting. This
    # prevents the test set from containing the exact same learned pattern
    # and avoids reporting memorization as generalization.
    unique_rows: dict[tuple[tuple[int, ...], str], None] = {}
    for feature, label in zip(features, labels):
        unique_rows[(tuple(feature), label)] = None
    unique_features = [list(feature_label[0]) for feature_label in unique_rows]
    unique_labels = [feature_label[1] for feature_label in unique_rows]

    if len(set(unique_labels)) < 2:
        raise RuntimeError("insufficient syndrome classes for ML evaluation")

    x_train, x_test, y_train, y_test = train_test_split(
        unique_features,
        unique_labels,
        test_size=test_size,
        random_state=seed,
    )
    model = DecisionTreeClassifier(random_state=seed)
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)

    # Traditional syndrome lookup: re-run each held-out scenario and apply
    # the code's lookup table. This is independent of the ML model.
    traditional_correct = 0
    for expected_label in y_test:
        code, rest = expected_label.split(":", 1)
        pauli, qubit_text = rest.split("@", 1)
        qubit = int(qubit_text[1:])
        result = run_controlled_correction(
            code=code,
            pauli=pauli,
            qubit=qubit,
            shots=100,
            seed=seed,
        )
        if pauli == "Z" and code == "shor":
            expected_detected = (0, 3, 6)[qubit // 3]
        else:
            expected_detected = qubit
        traditional_correct += int(result.detected_qubit == expected_detected)

    traditional_accuracy = traditional_correct / len(y_test)
    label_names = sorted(set(labels))
    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=label_names,
    )

    return MLEvaluation(
        model_accuracy=float(accuracy_score(y_test, predictions)),
        traditional_accuracy=float(traditional_accuracy),
        train_patterns=len(x_train),
        test_patterns=len(x_test),
        labels=tuple(label_names),
        confusion=matrix.astype(int).tolist(),
        traditional_rows=len(y_test),
    )
