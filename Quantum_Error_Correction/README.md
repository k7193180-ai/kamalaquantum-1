# Quantum Error Correction Simulator

An educational Python project implementing classical and quantum repetition
codes with Qiskit 2.x. The project is organized progressively so each stage
can be understood and tested independently.

## Requirements

- Windows PowerShell
- Python 3.13 recommended
- Qiskit 2.x
- Qiskit Aer
- NumPy
- SciPy
- Matplotlib
- Scikit-learn

## Setup

```powershell
python -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install --upgrade pip
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
```

## Run the Project

Run every implemented demonstration:

```powershell
& ".\.venv\Scripts\python.exe" .\main.py
```

Run one stage:

```powershell
& ".\.venv\Scripts\python.exe" .\main.py 2
& ".\.venv\Scripts\python.exe" .\main.py 3
& ".\.venv\Scripts\python.exe" .\main.py 4
& ".\.venv\Scripts\python.exe" .\main.py 5
& ".\.venv\Scripts\python.exe" .\main.py 6
& ".\.venv\Scripts\python.exe" .\main.py 7
& ".\.venv\Scripts\python.exe" .\main.py 8
```

Stage 8 opens the interactive Tkinter dashboard:

```powershell
& ".\.venv\Scripts\python.exe" .\main.py 8
```

The dashboard provides controlled X/Z/Y tests, manual and automatic modes,
real statevector fidelity, success-rate analysis, code comparison, ML
decoder evaluation, and measured adaptive recommendations. It is a
simulator-only tool and does not claim real-hardware performance.

Additional modules support combined equal X/Y/Z Pauli noise, persistent
simulation history in `simulation_history.json`, code-comparison plots,
confusion-matrix plots, and measured performance graphs.

## Run Tests

```powershell
& ".\.venv\Scripts\python.exe" -m unittest discover -s tests -v
```

Final validation:

```powershell
& ".\.venv\Scripts\python.exe" .\validate_project.py
```

## Stage Guides

- [Project proposal](PROJECT_PROPOSAL.md)
- [Stage 2: Classical repetition code](STAGE2_GUIDE.md)
- [Stage 3: Quantum bit-flip code](STAGE3_GUIDE.md)
- [Stage 4: Quantum phase-flip code](STAGE4_GUIDE.md)
- [Stage 5: Nine-qubit Shor code](STAGE5_GUIDE.md)
- [Stage 6: Modular decoder and recovery](STAGE6_GUIDE.md)
- [Stage 7: Noise and performance analysis](STAGE7_GUIDE.md)

## Implementation Summary

| Stage | Implementation |
|---|---|
| 2 | Three-bit encoding, majority decoding, analytical probability |
| 3 | Three-qubit bit-flip encoding and syndrome recovery |
| 4 | Three-qubit phase-flip encoding using Hadamard basis |
| 5 | Nine-qubit Shor encoding and controlled Pauli tests |
| 6 | Shared syndrome/action interface and recovery validation |
| 7 | Independent-X Monte Carlo benchmark and depolarizing NoiseModel |
| 8 | Automatic correction, fidelity, comparison, ML, adaptive recommendation, and dashboard |

Final validation passes 45 focused tests, including all nine data positions
for controlled \(X\), \(Y\), and \(Z\) errors in the Shor stage and the
advanced dashboard modules.

## Important Interpretation

- The three-qubit bit-flip code protects against one controlled \(X\) error.
- The three-qubit phase-flip code protects against one controlled \(Z\) error.
- The Shor-code stage demonstrates one controlled Pauli error on a single
  physical data qubit.
- The independent-X benchmark is not a hardware threshold or a full
  fault-tolerant result.
- Syndrome extraction includes ideal ancilla assumptions unless stated
  otherwise.
- Aer and statevector simulator outcomes do not establish real-hardware
  performance.

## Module Overview

- `classical_repetition.py`: classical encoding and Monte Carlo analysis
- `qec_encoders.py`: three-qubit bit-flip encoding
- `qec_phase_encoders.py`: three-qubit phase-flip encoding
- `qec_shor.py`: nine-qubit Shor encoding and syndrome circuit
- `syndrome_decoder.py`: three-qubit modular decoder
- `syndrome_shor.py`: direct Shor Pauli recovery
- `recovery.py`: shared recovery action and circuit application
- `noise_models.py`: Qiskit Aer depolarizing NoiseModel
- `qec_benchmark.py`: independent-X encoded and unencoded benchmark
- `visualisation.py`: shared Matplotlib benchmark plots
- `stage2_demo.py` through `stage7_demo.py`: stage demonstrations
- `advanced_core.py`: unified automatic/manual correction and fidelity
- `performance_analysis.py`: measured corrected/uncorrected performance
- `code_comparison.py`: supported code comparison
- `combined_noise.py`: equal X/Y/Z combined-noise evaluation
- `adaptive_recommendation.py`: measured recommendation and manual override
- `ml_assisted_decoder.py`: held-out ML decoder evaluation
- `advanced_dashboard.py`: interactive Tkinter dashboard
- `simulation_history.py`: persistent simulation JSON history
- `advanced_visualisation.py`: advanced Matplotlib reports
- `tests/`: focused unit and statevector tests
