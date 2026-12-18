"""Unified automatic and manual quantum error-correction operations."""

from __future__ import annotations

from dataclasses import dataclass

from qiskit import ClassicalRegister, QuantumCircuit
from qiskit.quantum_info import (
    DensityMatrix,
    Statevector,
    partial_trace,
    state_fidelity,
)
from qiskit_aer import AerSimulator

from qec_encoders import encode_bit_flip
from qec_phase_encoders import encode_phase_flip
from qec_shor import (
    ANCILLA_QUBITS,
    build_shor_circuit,
    encode_shor,
    extract_shor_syndrome,
)
from recovery import RecoveryAction
from syndrome_decoder import decode_bit_flip_syndrome
from syndrome_shor import ShorSyndromeDecoder


SUPPORTED_CODES = ("bit-flip", "phase-flip", "shor")
SUPPORTED_PAULIS = ("X", "Y", "Z")


@dataclass(frozen=True)
class CorrectionResult:
    code: str
    pauli: str
    qubit: int
    mode: str
    syndrome: str | None
    detected_error: str | None
    detected_qubit: int | None
    correction: RecoveryAction
    fidelity_before: float
    fidelity_after: float
    successful: bool
    explanation: str


def _logical_state(theta: float, phi: float, lam: float) -> DensityMatrix:
    circuit = QuantumCircuit(1)
    circuit.u(theta, phi, lam, 0)
    return DensityMatrix(Statevector(circuit))


def run_controlled_correction(
    *,
    code: str,
    pauli: str,
    qubit: int,
    theta: float = 1.1,
    phi: float = 0.7,
    lam: float = 0.0,
    mode: str = "automatic",
    shots: int = 100,
    seed: int = 2026,
) -> CorrectionResult:
    """Run one controlled Pauli error and return real statevector fidelity values."""
    if code not in SUPPORTED_CODES:
        raise ValueError(f"code must be one of {SUPPORTED_CODES}")
    if pauli not in SUPPORTED_PAULIS:
        raise ValueError(f"pauli must be one of {SUPPORTED_PAULIS}")
    if mode not in ("automatic", "manual"):
        raise ValueError("mode must be 'automatic' or 'manual'")
    if shots <= 0:
        raise ValueError("shots must be positive")

    if code == "bit-flip":
        if pauli != "X":
            raise ValueError("three-qubit bit-flip code supports only X errors")
        if qubit not in range(3):
            raise ValueError("bit-flip qubit must be 0, 1, or 2")
        return _run_bit_flip(
            pauli,
            qubit,
            theta,
            phi,
            lam,
            mode,
            shots,
            seed,
        )

    if code == "phase-flip":
        if pauli != "Z":
            raise ValueError("three-qubit phase-flip code supports only Z errors")
        if qubit not in range(3):
            raise ValueError("phase-flip qubit must be 0, 1, or 2")
        return _run_phase_flip(
            pauli,
            qubit,
            theta,
            phi,
            lam,
            mode,
            shots,
            seed,
        )

    if qubit not in range(9):
        raise ValueError("Shor code qubit must be 0 through 8")
    return _run_shor(pauli, qubit, theta, phi, lam, mode, shots, seed)


def _run_bit_flip(
    pauli: str,
    qubit: int,
    theta: float,
    phi: float,
    lam: float,
    mode: str,
    shots: int,
    seed: int,
) -> CorrectionResult:
    target = partial_trace(
        Statevector(encode_bit_flip(theta, phi, lam)),
        [3, 4],
    )

    noisy = QuantumCircuit(5)
    noisy.compose(
        encode_bit_flip(theta, phi, lam),
        qubits=range(5),
        inplace=True,
    )
    noisy.x(qubit)
    noisy_state = partial_trace(Statevector(noisy), [3, 4])
    fidelity_before = float(state_fidelity(noisy_state, target))

    measured = QuantumCircuit(5)
    measured.compose(
        encode_bit_flip(theta, phi, lam),
        qubits=range(5),
        inplace=True,
    )
    measured.x(qubit)
    measured.cx(0, 3)
    measured.cx(1, 3)
    measured.cx(1, 4)
    measured.cx(2, 4)
    syndrome_register = ClassicalRegister(2, "syndrome")
    measured.add_register(syndrome_register)
    measured.measure(3, syndrome_register[0])
    measured.measure(4, syndrome_register[1])

    counts = (
        AerSimulator(method="statevector")
        .run(measured, shots=shots, seed_simulator=seed)
        .result()
        .get_counts()
    )
    syndrome = max(counts, key=counts.get).replace(" ", "")
    action = decode_bit_flip_syndrome(syndrome)

    corrected = QuantumCircuit(5)
    corrected.compose(
        encode_bit_flip(theta, phi, lam),
        qubits=range(5),
        inplace=True,
    )
    corrected.x(qubit)
    if mode == "automatic":
        if action.data_qubit is not None:
            corrected.x(action.data_qubit)
    corrected_state = partial_trace(Statevector(corrected), [3, 4])
    fidelity_after = float(state_fidelity(corrected_state, target))

    return CorrectionResult(
        code="bit-flip",
        pauli=pauli,
        qubit=qubit,
        mode=mode,
        syndrome=syndrome,
        detected_error=pauli if action.pauli != "I" else "I",
        detected_qubit=action.data_qubit,
        correction=(
            RecoveryAction(action.pauli, (action.data_qubit,))
            if action.data_qubit is not None
            else RecoveryAction("I")
        ),
        fidelity_before=fidelity_before,
        fidelity_after=fidelity_after,
        successful=fidelity_after >= 1.0 - 1e-12,
        explanation=(
            f"Z-parity checks identify X error q{action.data_qubit}."
            if action.data_qubit is not None
            else "The measured syndrome indicates no detected error."
        ),
    )


def _run_phase_flip(
    pauli: str,
    qubit: int,
    theta: float,
    phi: float,
    lam: float,
    mode: str,
    shots: int,
    seed: int,
) -> CorrectionResult:
    target = partial_trace(
        Statevector(encode_phase_flip(theta, phi, lam)),
        [3, 4],
    )

    noisy = QuantumCircuit(5)
    noisy.compose(
        encode_phase_flip(theta, phi, lam),
        qubits=range(5),
        inplace=True,
    )
    noisy.z(qubit)
    noisy_state = partial_trace(Statevector(noisy), [3, 4])
    fidelity_before = float(state_fidelity(noisy_state, target))

    measured = QuantumCircuit(5)
    measured.compose(
        encode_phase_flip(theta, phi, lam),
        qubits=range(5),
        inplace=True,
    )
    measured.z(qubit)
    for data_qubit in range(3):
        measured.h(data_qubit)
    measured.cx(0, 3)
    measured.cx(1, 3)
    measured.cx(1, 4)
    measured.cx(2, 4)
    syndrome_register = ClassicalRegister(2, "syndrome")
    measured.add_register(syndrome_register)
    measured.measure(3, syndrome_register[0])
    measured.measure(4, syndrome_register[1])
    counts = (
        AerSimulator(method="statevector")
        .run(measured, shots=shots, seed_simulator=seed)
        .result()
        .get_counts()
    )
    syndrome = max(counts, key=counts.get).replace(" ", "")
    action = decode_bit_flip_syndrome(syndrome)

    corrected = QuantumCircuit(5)
    corrected.compose(
        encode_phase_flip(theta, phi, lam),
        qubits=range(5),
        inplace=True,
    )
    corrected.z(qubit)
    if mode == "automatic":
        for data_qubit in range(3):
            corrected.h(data_qubit)
        if action.data_qubit is not None:
            corrected.x(action.data_qubit)
        for data_qubit in range(3):
            corrected.h(data_qubit)
    corrected_state = partial_trace(Statevector(corrected), [3, 4])
    fidelity_after = float(state_fidelity(corrected_state, target))

    return CorrectionResult(
        code="phase-flip",
        pauli=pauli,
        qubit=qubit,
        mode=mode,
        syndrome=syndrome,
        detected_error="Z" if action.data_qubit is not None else "I",
        detected_qubit=action.data_qubit,
        correction=(
            RecoveryAction("Z", (action.data_qubit,))
            if action.data_qubit is not None
            else RecoveryAction("I")
        ),
        fidelity_before=fidelity_before,
        fidelity_after=fidelity_after,
        successful=fidelity_after >= 1.0 - 1e-12,
        explanation=(
            f"The Z error on q{qubit} appears as a bit-flip syndrome "
            f"{syndrome}; H-basis recovery restores q{action.data_qubit}."
            if action.data_qubit is not None
            else f"No recovery was detected for syndrome {syndrome}."
        ),
    )


def _run_shor(
    pauli: str,
    qubit: int,
    theta: float,
    phi: float,
    lam: float,
    mode: str,
    shots: int,
    seed: int,
) -> CorrectionResult:
    circuit, _, _, _ = build_shor_circuit(
        theta=theta,
        phi=phi,
        error_qubit=qubit,
        error_pauli=pauli,
    )
    counts = (
        AerSimulator(method="statevector")
        .run(circuit, shots=shots, seed_simulator=seed)
        .result()
        .get_counts()
    )
    syndrome = next(iter(sorted(counts, key=counts.get, reverse=True))).replace(" ", "")

    decoder = ShorSyndromeDecoder()
    action = decoder.decode(syndrome)

    target = Statevector(encode_shor(theta, phi, lam))
    noisy_circuit = QuantumCircuit(17)
    noisy_circuit.compose(
        encode_shor(theta, phi, lam),
        qubits=range(9),
        inplace=True,
    )
    if pauli == "X":
        noisy_circuit.x(qubit)
    elif pauli == "Z":
        noisy_circuit.z(qubit)
    else:
        noisy_circuit.y(qubit)
    noisy_state = partial_trace(Statevector(noisy_circuit), list(range(9, 17)))
    fidelity_before = float(state_fidelity(noisy_state, target))

    corrected_circuit = noisy_circuit.copy()
    if mode == "automatic":
        for correction_qubit in action.qubits:
            getattr(corrected_circuit, action.pauli.lower())(correction_qubit)
    corrected_state = partial_trace(
        Statevector(corrected_circuit),
        list(range(9, 17)),
    )
    fidelity_after = float(state_fidelity(corrected_state, target))

    return CorrectionResult(
        code="shor",
        pauli=pauli,
        qubit=qubit,
        mode=mode,
        syndrome=syndrome,
        detected_error=action.pauli if action.pauli != "I" else "I",
        detected_qubit=action.qubits[0] if action.qubits else None,
        correction=action,
        fidelity_before=fidelity_before,
        fidelity_after=fidelity_after,
        successful=fidelity_after >= 1.0 - 1e-12,
        explanation=(
            f"Shor stabilizer syndrome {syndrome} identified "
            f"{action.pauli} on q{action.qubits[0]}."
            if action.qubits
            else f"Syndrome {syndrome} indicated no correction."
        ),
    )
