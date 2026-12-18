# Quantum Error Correction Simulator

## Proposed Project Title

**Development of a Quantum Error Correction Simulator with Syndrome Detection, Decoding, and Noise Performance Analysis**

## 1. Problem Statement

Quantum computers use qubits to represent and process information. Unlike classical bits, qubits are highly sensitive to environmental disturbances, imperfect control operations, measurement effects, and interactions with unwanted degrees of freedom. These effects can change a quantum state and produce incorrect computation results.

Quantum error correction protects logical quantum information by distributing it across several physical qubits. This is fundamentally different from copying classical data. The no-cloning theorem prevents the creation of an exact independent copy of an unknown quantum state, and directly measuring that state would generally disturb it. Quantum error correction therefore uses specially designed entangled states and auxiliary qubits to obtain error information without measuring the logical information itself.

This project proposes a modular simulator that demonstrates classical repetition coding, three-qubit bit-flip and phase-flip codes, and the nine-qubit Shor code. The simulator will encode a logical qubit, inject controlled errors, extract syndrome information, decode the syndrome, apply conditional recovery operations, and evaluate performance under ideal and noisy simulation.

The project is educational and experimental. It aims to explain the quantum concepts, implement the circuits, test the decoder, and measure performance under explicitly defined assumptions. It does not claim to provide a new error-correction method or to reproduce the behavior of a fault-tolerant quantum computer.

## 2. Background and Motivation

Classical error correction uses redundancy and majority voting to recover information after a limited number of errors. Quantum error correction uses a similar principle of redundancy, but it must also preserve superposition and entanglement while handling errors that can be continuous rather than only discrete.

The Pauli operators provide a useful basis for describing common discrete errors:

- \(X\) is a bit-flip error.
- \(Z\) is a phase-flip error.
- \(Y = iXZ\) is a combined bit-flip and phase-flip error.

A three-qubit repetition code can correct one bit-flip error, while a different three-qubit repetition construction can correct one phase-flip error. The nine-qubit Shor code combines both forms of protection and can correct an arbitrary single-qubit Pauli error on one of its nine physical data qubits.

The motivation for this project is to connect the mathematics of quantum states and operators with executable quantum circuits. By implementing encoding, syndrome extraction, decoding, recovery, and noise analysis in separate modules, the project will make each part of the process observable and testable.

## 3. Precise Problem Definition

Given:

- one logical qubit in an arbitrary state
  \[
  |\psi\rangle = \alpha|0\rangle + \beta|1\rangle,
  \qquad |\alpha|^2 + |\beta|^2 = 1;
  \]
- a selected error-correction code;
- a controlled error model;
- a circuit simulator and, where applicable, a specified noise model;

the project will:

1. encode the logical state into a protected codeword;
2. inject one or more defined errors;
3. extract syndrome information using auxiliary qubits;
4. map each supported syndrome to a recovery operation;
5. apply recovery without directly measuring the encoded logical state;
6. compare the recovered logical state with the original state;
7. calculate and visualize error and recovery performance.

The central research question is:

> Under which explicitly stated error models and circuit assumptions can the implemented codes recover the logical information, and how does their performance compare with unencoded information?

## 4. Main Objective

To develop a reproducible Python simulator that demonstrates and evaluates classical and quantum error-correction techniques, with clear explanations of their circuit construction, syndrome decoding, recovery operations, assumptions, and experimental limitations.

## 5. Specific Objectives

1. Implement the classical three-bit repetition code and majority-voting decoder.
2. Implement the three-qubit bit-flip code and demonstrate correction of a single \(X\) error.
3. Implement the three-qubit phase-flip code and demonstrate correction of a single \(Z\) error.
4. Implement the nine-qubit Shor code and demonstrate correction of supported single-qubit \(X\), \(Y\), and \(Z\) errors.
5. Separate encoding, error injection, syndrome extraction, decoding, and recovery into reusable modules.
6. Use a syndrome lookup table to connect measured syndrome values with recovery operations.
7. Use Qiskit Aer to simulate ideal circuits and selected noisy circuits.
8. Measure logical recovery fidelity and logical error rate under controlled conditions.
9. Compare encoded and unencoded performance as physical error probability changes.
10. Produce clear plots and documented results that can be reproduced by another student.
11. Explain the underlying mathematics and circuit operation at a level suitable for a third-year engineering project.

## 6. Proposed Methodology

### 6.1 Classical Repetition Code

The input bit \(b\) is encoded as:

\[
0 \rightarrow 000,\qquad 1 \rightarrow 111.
\]

Independent bit-flip noise is applied to each physical bit. The decoder uses majority voting. The analytical failure probability for three independent bits with bit-flip probability \(p\) is:

\[
P_{\text{failure}} = 3p^2(1-p) + p^3.
\]

The implementation will compare this analytical value with a Monte Carlo simulation.

### 6.2 Three-Qubit Bit-Flip Code

The logical basis states are encoded as:

\[
|0_L\rangle = |000\rangle,\qquad |1_L\rangle = |111\rangle.
\]

For an arbitrary logical state:

\[
|\psi_L\rangle = \alpha|000\rangle + \beta|111\rangle.
\]

Two ancillary qubits measure the parity checks \(Z_0Z_1\) and \(Z_1Z_2\). Their syndrome identifies whether an \(X\) error occurred on qubit 0, 1, or 2. The recovery operation applies the corresponding \(X\) gate.

The expected syndrome mapping is:

| Error | Syndrome |
|---|---|
| No error | `00` |
| \(X\) on qubit 0 | `01` |
| \(X\) on qubit 1 | `11` |
| \(X\) on qubit 2 | `10` |

The exact ordering depends on the chosen ancilla and bit ordering and will be documented in the implementation.

### 6.3 Three-Qubit Phase-Flip Code

The phase-flip code is obtained by changing the basis of the bit-flip code:

\[
|0_L\rangle = |+++\rangle,\qquad |1_L\rangle = |---\rangle.
\]

Hadamard gates convert phase-flip errors into bit-flip errors in the computational basis. Two parity checks then identify a single \(Z\) error, and the corresponding \(Z\) recovery is applied.

The phase-flip code does not by itself correct arbitrary bit-flip errors. It protects against a single phase-flip error under the stated model.

### 6.4 Nine-Qubit Shor Code

The Shor code combines three blocks for phase-flip protection with three qubits in each block for bit-flip protection:

\[
|0_L\rangle =
\frac{(|000\rangle+|111\rangle)^{\otimes3}}{2\sqrt{2}},
\]

\[
|1_L\rangle =
\frac{(|000\rangle-|111\rangle)^{\otimes3}}{2\sqrt{2}}.
\]

The code is represented by nine physical data qubits and eight ancillary qubits for syndrome extraction. The ancillas measure block-level phase relationships and intra-block bit parity. A supported single-qubit error can then be identified and corrected.

The Shor code is not a general fault-tolerant implementation. The project will use it to demonstrate the correction of an arbitrary single-qubit Pauli error on one physical data qubit, subject to ideal syndrome extraction and the stated simulation assumptions.

### 6.5 Syndrome Decoding and Recovery

The implementation will use a decoder interface that receives a syndrome and returns a recovery action. The decoder will:

1. validate the syndrome length;
2. check whether the syndrome is in the supported lookup table;
3. return no recovery for the no-error syndrome;
4. return the corresponding physical-qubit operation for a supported error;
5. report an unsupported syndrome explicitly rather than silently guessing.

Recovery will be implemented as a conditional quantum operation where the installed Qiskit version supports dynamic circuit control flow. Otherwise, the project will use a clearly documented equivalent measurement-and-recovery strategy suitable for the simulator.

### 6.6 Noise Simulation

The initial noise model will use a depolarizing channel on selected single-qubit gates or on each physical qubit after a controlled error step. The project will distinguish between:

- ideal unitary simulation;
- deterministic injected Pauli errors;
- stochastic depolarizing noise;
- a reference unencoded qubit under the same physical error model.

The project will not claim that ideal simulator results predict hardware performance. Gate errors, readout errors, connectivity, crosstalk, leakage, and control imperfections will be discussed as hardware limitations.

### 6.7 Performance Evaluation

The project will report:

- logical recovery fidelity;
- logical error rate;
- physical error probability;
- number of shots;
- confidence intervals or standard errors where appropriate;
- the code and noise model used;
- the circuit depth and number of physical qubits;
- the encoding and recovery assumptions.

For a single known initial state, state fidelity may be estimated using a suitable Qiskit state-vector or density-matrix calculation. For repeated circuit execution, the logical error rate will be estimated from measured outcomes. The project will clearly identify which metric is being reported rather than treating every result as fidelity.

## 7. Project Scope

### Included

- Classical three-bit repetition code.
- Three-qubit bit-flip code.
- Three-qubit phase-flip code.
- Nine-qubit Shor code.
- Controlled X, Z, and Y error injection.
- Syndrome extraction and lookup-table decoding.
- Conditional recovery.
- Ideal and selected noisy Aer simulations.
- Reproducible plots and numerical summaries.
- A learning-oriented explanation of each circuit.

### Not Included

- A universal quantum error-correction code.
- Fault-tolerant gate design.
- Error-correction thresholds for arbitrary hardware.
- A complete stabilizer-code compiler.
- Quantum hardware execution as a required deliverable.
- Real-time control of physical quantum devices.
- Continuous-noise tomography or a full noise-characterization study.
- Claims of a new scientific result or an experimentally demonstrated quantum advantage.

## 8. Assumptions and Limitations

1. The initial implementation assumes perfect encoding, syndrome extraction, recovery, and measurement unless a noise model is explicitly enabled.
2. The three-qubit bit-flip code corrects one \(X\) error, not all possible quantum errors.
3. The three-qubit phase-flip code corrects one \(Z\) error, not all possible quantum errors.
4. The Shor code demonstration addresses an arbitrary single-qubit Pauli error on one physical data qubit under the specified ideal circuit assumptions.
5. Multiple errors may exceed the correction capability of a code.
6. Syndrome measurement can change the state if the circuit is incorrect, even though the intended measurement extracts only error information.
7. Numerical results depend on simulator settings, shot count, noise parameters, gate definitions, and qubit ordering.
8. A simulator result does not establish equivalent behavior on real quantum hardware.
9. The project compares code behavior under a selected model and does not claim a universal threshold.

## 9. Expected Outcomes

At completion, the project is expected to:

- demonstrate the role of redundancy in classical and quantum error correction;
- show how encoded logical information is distributed across physical qubits;
- demonstrate syndrome extraction without direct logical-state measurement;
- verify correct syndrome-to-recovery mappings for supported errors;
- distinguish bit-flip, phase-flip, and arbitrary single-Pauli protection;
- compare ideal and noisy simulation behavior;
- show how logical error rate changes with physical error probability;
- explain why a code can outperform an unencoded qubit only under its stated assumptions;
- provide reproducible, documented, and testable code;
- give the student a defensible explanation of the mathematics, circuits, and results.

## 10. Implementation Roadmap

### Stage 1: Problem Definition and Foundations

- Confirm the project scope and limitations.
- Review qubits, superposition, entanglement, Pauli operators, tensor products, and measurement.
- Define the mathematical notation used throughout the project.
- Complete this project proposal.

**Checkpoint:** Explain the problem, the no-cloning limitation, and the difference between bit-flip and phase-flip errors.

### Stage 2: Classical Repetition Code

- Implement encoding and majority voting.
- Add controlled bit-flip errors.
- Compare analytical and simulated failure probabilities.
- Write focused tests for zero, one, two, and three errors.

**Checkpoint:** Explain why majority voting corrects one error and why it fails for two or three errors.

**Stage 2 status:** Implemented in `classical_repetition.py`. Its demonstration and tests are in
`stage2_demo.py` and `tests/test_classical_repetition.py`. Run them with:

```powershell
& ".\.venv\Scripts\python.exe" -m unittest discover -s tests -v
& ".\.venv\Scripts\python.exe" .\stage2_demo.py
```

### Stage 3: Three-Qubit Bit-Flip Code

- Implement logical-state encoding.
- Construct parity-check syndrome extraction.
- Define and test the syndrome lookup table.
- Apply conditional recovery.
- Verify the recovered state for errors on each data qubit.

**Checkpoint:** Trace one circuit from initial state through encoding, error, syndrome, and recovery.

**Stage 3 status:** Implemented in `qec_encoders.py` and `syndrome_decoder.py`.
The demonstration and tests are in `stage3_demo.py` and
`tests/test_bit_flip_code.py`. Run them with:

```powershell
& ".\.venv\Scripts\python.exe" -m unittest discover -s tests -v
& ".\.venv\Scripts\python.exe" .\stage3_demo.py
```

### Stage 4: Three-Qubit Phase-Flip Code

- Implement the Hadamard-basis encoding.
- Extract phase-error syndromes.
- Apply and test \(Z\) recovery.
- Compare bit-flip and phase-flip code behavior.

**Checkpoint:** Explain why Hadamard gates change the error basis.

**Stage 4 status:** Implemented in `qec_phase_encoders.py` and
`syndrome_decoder.py`. The demonstration and tests are in `stage4_demo.py`
and `tests/test_phase_flip_code.py`. Run them with:

```powershell
& ".\.venv\Scripts\python.exe" -m unittest discover -s tests -v
& ".\.venv\Scripts\python.exe" .\stage4_demo.py
```

### Stage 5: Nine-Qubit Shor Code

- Implement the nested block encoding.
- Construct the eight-ancilla syndrome extraction.
- Define supported syndrome mappings.
- Test \(X\), \(Y\), and \(Z\) errors on each physical data qubit.

**Checkpoint:** Explain how the code combines bit-flip and phase-flip protection.

**Stage 5 status:** Implemented in `qec_shor.py` and `syndrome_shor.py`.
The demonstration and tests are in `stage5_demo.py` and
`tests/test_shor_code.py`. Run them with:

```powershell
& ".\.venv\Scripts\python.exe" -m unittest discover -s tests -v
& ".\.venv\Scripts\python.exe" .\stage5_demo.py
```

### Stage 6: Modular Decoder and Recovery

- Refactor repeated logic into reusable interfaces.
- Validate malformed or unsupported syndromes.
- Add tests for every supported syndrome.
- Document the chosen control-flow approach.

**Checkpoint:** Demonstrate that the decoder is independent of the circuit construction.

**Stage 6 status:** Implemented shared `SyndromeDecoder` and `RecoveryAction`
interfaces in `syndrome_decoder.py` and `recovery.py`. The compatibility
lookup remains available for existing Stage 3 and Stage 4 demonstrations.

### Stage 7: Noise and Performance Analysis

- Add a documented depolarizing-noise model.
- Compare ideal and noisy simulations.
- Measure encoded and unencoded performance.
- Generate plots with labels, units, assumptions, and shot counts.

**Checkpoint:** Interpret a graph without overstating the result.

**Stage 7 status:** Implemented in `noise_models.py`,
`qec_benchmark.py`, and `stage7_demo.py`. The benchmark generates
`stage7_benchmark.png` and is tested in `tests/test_noise_benchmark.py`.

### Stage 8: Documentation and Validation

- Add installation and execution instructions.
- Document every experiment and its result.
- Run all tests from a clean environment.
- Review claims against the implemented experiments.
- Prepare a final oral explanation of the architecture and results.

**Checkpoint:** Defend every major implementation choice and identify the limitations of the project.

**Stage 8 status:** Added `README.md`, `main.py`, `validate_project.py`,
and `.gitignore`. Final validation uses the complete unittest suite.

## 11. Proposed Project Structure

```text
quantum_error_correction/
├── qec_encoders.py
├── error_injector.py
├── syndrome_decoder.py
├── recovery.py
├── noise_models.py
├── qec_benchmark.py
├── visualisation.py
├── main.py
├── tests/
└── PROJECT_PROPOSAL.md
```

The structure is intentionally small:

- `qec_encoders.py` constructs the classical and quantum encodings.
- `error_injector.py` adds controlled Pauli or noise-model errors.
- `syndrome_decoder.py` maps syndrome measurements to recovery actions.
- `recovery.py` applies the selected quantum recovery operations.
- `noise_models.py` creates Qiskit Aer noise configurations.
- `qec_benchmark.py` executes and measures experiments.
- `visualisation.py` creates plots and summaries.
- `main.py` provides a reproducible demonstration entry point.
- `tests/` verifies encoding, syndrome mappings, recovery, and numerical behavior.

## 12. Reference Basis

The project will use established documentation and educational material as its reference basis, including:

- IBM Quantum Learning resources for Qiskit and quantum computing fundamentals.
- Official Qiskit documentation for circuit construction, Aer simulation, and dynamic circuits.
- Standard quantum-information textbooks and peer-reviewed material on quantum error correction.
- The original Shor code publication and established stabilizer-code treatments.

Specific references will be added to the final report only after confirming the exact edition, title, authors, publication details, and relevant section. No unsupported claim or invented citation will be included.

## 13. Stage 1 Completion Criteria

Stage 1 is complete when the student can:

1. explain the problem in their own words;
2. distinguish quantum errors from classical errors;
3. state why direct copying and direct measurement are unsuitable for protecting an unknown quantum state;
4. define the project objectives and scope;
5. describe the proposed stages without using implementation code;
6. identify the assumptions that will be tested experimentally;
7. explain why the project does not claim universal error correction or hardware-level fault tolerance.
