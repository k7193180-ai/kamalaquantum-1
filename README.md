# kamalaquantum-1
# Quantum Error Correction Simulator

A Python-based Quantum Error Correction Simulator designed to demonstrate how quantum information can be protected against errors using quantum error correction codes.

This project explores different quantum error correction techniques, including bit-flip codes, phase-flip codes, and the nine-qubit Shor code. It also includes syndrome detection, automatic error correction, quantum noise simulation, and performance analysis.

## 🎯 Project Objectives

- Understand and implement fundamental quantum error correction techniques.
- Detect and identify errors using syndrome measurements.
- Automatically correct quantum errors.
- Simulate quantum noise and analyse its impact on quantum information.
- Compare the performance of different quantum error correction codes.
- Explore decoding techniques and improve error correction performance.

## ✨ Key Features

### 1. Bit-Flip Error Correction
- Implements the three-qubit bit-flip code.
- Simulates bit-flip errors using Pauli-X gates.
- Detects errors using syndrome measurements.
- Applies correction operations to recover the encoded state.

### 2. Phase-Flip Error Correction
- Implements the three-qubit phase-flip code.
- Simulates phase-flip errors using Pauli-Z gates.
- Demonstrates phase error detection and correction.

### 3. Nine-Qubit Shor Code
- Implements the nine-qubit Shor error correction code.
- Combines bit-flip and phase-flip error protection.
- Demonstrates correction of arbitrary single-qubit Pauli errors under ideal conditions.

### 4. Syndrome Detection and Decoding
- Extracts error syndromes.
- Identifies possible error locations.
- Decodes syndrome measurements to determine correction operations.

### 5. Automatic Error Correction
- Applies appropriate correction gates based on decoded syndromes.
- Demonstrates the recovery of encoded quantum information.

### 6. Quantum Noise Simulation
- Simulates different quantum noise conditions.
- Studies the effect of noise on quantum circuits.
- Evaluates error correction under noisy conditions.

### 7. Performance Analysis
- Evaluates quantum error correction performance.
- Compares encoded and unencoded quantum systems.
- Analyses the impact of noise on quantum information.

### 8. Visualization and Interactive Dashboard
- Provides simulation results and performance visualizations.
- Helps understand error detection, correction, and simulation outcomes.

## 🛠️ Technologies Used

- **Programming Language:** Python
- **Quantum Computing Framework:** Qiskit
- **Quantum Simulation:** Qiskit Aer
- **Numerical Computing:** NumPy, SciPy
- **Data Visualization:** Matplotlib

## 📂 Project Structure

The project is organized into different modules for quantum encoding, error detection, correction, noise simulation, and performance evaluation.

Important files include:

- `main.py` – Main project entry point.
- `qec_encoders.py` – Quantum error correction encoding.
- `qec_phase_encoders.py` – Phase-flip encoding.
- `qec_shor.py` – Nine-qubit Shor code.
- `syndrome_decoder.py` – Syndrome decoding.
- `recovery.py` – Error recovery operations.
- `noise_models.py` – Quantum noise models.
- `combined_noise.py` – Combined noise simulation.
- `performance_analysis.py` – Performance evaluation.
- `qec_benchmark.py` – Benchmarking.
- `README.md` – Project documentation.

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.13
- Visual Studio Code (recommended)
- Basic knowledge of Python and quantum computing

### Step 1: Clone the Repository

```bash
git clone https://github.com/k7193180-ai/kamalaquantum-1.git
```

### Step 2: Navigate to the Project Directory

```bash
cd kamalaquantum-1
```

### Step 3: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the environment on Windows:

```bash
.venv\Scripts\activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Run the Project

```bash
python main.py
```

## 📊 Expected Outcomes

- Understanding of quantum bit-flip and phase-flip errors.
- Implementation of quantum error correction codes.
- Detection of errors through syndrome measurements.
- Recovery of encoded quantum information.
- Analysis of quantum noise and error correction performance.

## 🚀 Future Enhancements

- Explore additional quantum error correction codes.
- Improve decoding strategies.
- Extend noise models and simulation scenarios.
- Compare error correction performance under different noise conditions.
- Explore quantum error correction on real quantum hardware.

## 🎓 Project Information

**Project Title:** Development of a Quantum Error Correction Simulator with Syndrome Detection, Decoding and Noise Performance Analysis.

**Domain:** Quantum Computing

**Project Type:** Independent Project

Focus Areas:

Quantum Error Correction

Quantum Circuit Simulation

Syndrome Detection and Decoding

Quantum Noise Modelling

Performance Analysis

## 👩‍💻 Author

**Kamala**

Computer Science and Engineering Student

**College:** Adichunchanagiri Institute of Technology, Chikkamagaluru, Karnataka.

GitHub: [k7193180-ai](https://github.com/k7193180-ai)

---

*This project is developed as a learning initiative to explore quantum computing, quantum noise, and quantum error correction techniques.*
