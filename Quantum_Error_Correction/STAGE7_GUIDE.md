# Stage 7: Noise and Performance Analysis

## 1. Two Separate Noise Models

The project now has two related but distinct experiments:

1. **Independent-X Monte Carlo benchmark**
   - each of three data bits flips independently with probability \(p\);
   - the encoded decoder is ideal majority voting;
   - the encoded logical error occurs with two or three flips;
   - the unencoded logical error occurs with one flip.

2. **Qiskit Aer depolarizing NoiseModel**
   - one-qubit depolarizing noise is attached to supported one-qubit gates;
   - two-qubit depolarizing noise is attached to CNOT gates;
   - this model is created and validated but is not used as the plotted
     Monte Carlo result.

Keeping these separate prevents the project from claiming that the plotted
curve is an Aer depolarizing-state simulation.

## 2. Independent-X Formula

For the three-qubit repetition code, the encoded logical error probability is:

\[
P_{\text{logical}}
=3p^2(1-p)+p^3.
\]

The unencoded X-error probability is simply \(p\).

The Monte Carlo estimate independently samples three flips for each of
100,000 or 200,000 trials, depending on the chosen run.

## 3. Example Results

The 100,000-shot Stage 7 run produced:

| p | Unencoded | Three-qubit encoded |
|---|---|---|
| 0.01 | 0.010430 | 0.000280 |
| 0.02 | 0.020090 | 0.001180 |
| 0.05 | 0.048860 | 0.007270 |
| 0.10 | 0.099490 | 0.027790 |
| 0.20 | 0.198260 | 0.105050 |

These values are experimental Monte Carlo observations, not universal
hardware or threshold predictions.

## 4. Generate the Plot

```powershell
& ".\.venv\Scripts\python.exe" .\stage7_demo.py
```

The plot is written to:

```text
stage7_benchmark.png
```

Run the tests with:

```powershell
& ".\.venv\Scripts\python.exe" -m unittest discover -s tests -v
& ".\.venv\Scripts\python.exe" -m unittest tests.test_noise_benchmark -v
```

## 5. Assumptions and Limitations

The Stage 7 comparison assumes:

- ideal encoding;
- independent data-qubit X errors;
- ideal syndrome extraction;
- ideal recovery;
- zero ancilla, measurement, or gate noise;
- no \(Y\) or \(Z\) errors in the Monte Carlo model.

The created depolarizing model is a separate model for later Aer simulation.
It does not yet prove performance for depolarizing noise because the current
plotted benchmark is only independent-X noise.
