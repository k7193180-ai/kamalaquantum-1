# Stage 4: Three-Qubit Quantum Phase-Flip Code

## 1. Logical Encoding

The phase-flip code protects

\[
|\psi\rangle=\alpha|0\rangle+\beta|1\rangle
\]

with

\[
|\psi_L\rangle=\alpha|+++ \rangle+\beta|---\rangle.
\]

The circuit prepares the arbitrary state on qubit 0, creates the
three-qubit computational GHZ state with CNOT gates, and applies
Hadamard gates to all three data qubits:

```text
U(q0) -> CX(q0,q1) -> CX(q0,q2) -> H(q0,q1,q2)
```

The result is exactly the \(|+++\rangle\) and \(|---\rangle\)
superposition representation.

## 2. Why Hadamards Are Needed

The Pauli relation

\[
HXH=Z,\qquad HZH=X
\]

allows the phase-flip code to reuse bit-flip parity checks. Before syndrome
measurement, Hadamard gates convert each \(Z\) error into an \(X\)-like
error in the computational basis. The parity circuits then identify the
changed qubit.

## 3. Syndrome Mapping

The measured register is `(ancilla4, ancilla3)`:

| Error | Syndrome | Recovery in H basis |
|---|---|---|
| No error | `00` | Identity |
| \(Z\) on q0 | `01` | \(X\) on q0 |
| \(Z\) on q1 | `11` | \(X\) on q1 |
| \(Z\) on q2 | `10` | \(X\) on q2 |

The \(X\) operation is applied after the basis-change Hadamards. Applying
final Hadamard gates conjugates it back to the required \(Z\) recovery:

\[
HXH=Z.
\]

## 4. Circuit Operation

For one error:

1. Prepare and encode the arbitrary logical state.
2. Apply a controlled \(Z\) error to one data qubit.
3. Apply Hadamards to move to the computational representation.
4. CNOT the data and parity ancillas.
5. Measure the ancillas.
6. Apply the conditional \(X\) operation in this basis.
7. Apply Hadamards again to return to the phase-code basis.

The ancillas do not directly measure the logical state.

## 5. Run and Interpret

```powershell
& ".\.venv\Scripts\python.exe" -m unittest discover -s tests -v
& ".\.venv\Scripts\python.exe" .\stage4_demo.py
```

Verified statevector fidelity is `1.000000000000` for no error and for a
single \(Z\) error on each data qubit.

Aer measured one supported syndrome with every 1000-shot run:

| Error | Syndrome |
|---|---|
| No error | `00` |
| Qubit 0 | `01` |
| Qubit 1 | `11` |
| Qubit 2 | `10` |

## 6. Limitations

This stage demonstrates correction of one phase-flip error only. It does not
correct arbitrary bit-flip or \(Y\) errors. Ideal statevector and Aer results
also do not include gate imperfections or real-hardware noise.
