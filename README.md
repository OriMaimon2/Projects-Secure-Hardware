# Projects-Secure-Hardware

Comprehensive coursework repository for secure hardware topics, including:

1. Entropy and mutual-information analysis for random generators (MATLAB).
2. Side-channel dimensionality reduction and key-recovery attacks (Python + ChipWhisperer data).
3. True random number generation (TRNG) and post-processing from hardware noise (C/Python).

The repository mixes theory-oriented scripts, practical measurement code, and experiment artifacts used in secure hardware labs.

## Repository Layout

```text
Projects-Secure-Hardware/
  Information Theory & Entropy Analysis in Secure Hardware/
    3.2.m
    HW1.pdf

  Secure Hardware PCA & LDA Dimensionality Reduction/
    Applied.py
    Q3_thoretical.py
    hw3.py
    code.c
    <assignment PDF>

  TRNG Implementation Physical Randomness & Post-Processing/
    main.c
    mainPyhton.py
    SeqStatistics.png
    <project PDF>
```

## Module 1: Information Theory & Entropy Analysis

Path: `Information Theory & Entropy Analysis in Secure Hardware/3.2.m`

### What it does

`3.2.m` evaluates the quality of four RNG constructions (`RNG1` ... `RNG4`) by computing:

- Shannon entropy of 4-bit outputs.
- Mutual information between consecutive 4-bit states.
- A normalized quality score:

```text
score = (Entropy - Mutual_Info) / 4
```

### Method summary

- Enumerates all 16 possible 4-bit seeds.
- Generates a long output sequence (`L = 100000`) per seed.
- Builds a histogram over 16 symbols (4-bit outputs interpreted as integers).
- Computes entropy from empirical probabilities.
- Builds joint transition statistics for adjacent outputs.
- Computes mutual information from the joint and marginal distributions.
- Averages results over all seeds.

### Expected output

The script prints four scalar values in MATLAB workspace:

- `score1`
- `score2`
- `score3`
- `score4`

Higher score generally indicates better unpredictability and lower temporal dependence.

### Notes

- `RNG1`, `RNG2`, `RNG3`, and `RNG4` must exist on MATLAB path.
- This script focuses on statistical/information-theoretic metrics, not cryptographic proof of security.

## Module 2: PCA/LDA Side-Channel Analysis

Path: `Secure Hardware PCA & LDA Dimensionality Reduction/`

### What it does

This module contains side-channel analysis pipelines for AES-like leakage:

- Feature extraction and point-of-interest (POI) selection using SNR/LDA/PCA.
- Profiling and key ranking using Gaussian Template (GT) modeling.
- A small theoretical LDA toy example.
- ChipWhisperer firmware (`code.c`) for measurement capture.

### Files and roles

- `Applied.py`
  - Main analysis script over `.npy` trace datasets.
  - Loads profiling traces and secret/attack traces.
  - Supports SNR/LDA/PCA-style feature reduction.
  - Runs GT-based key ranking and additional experiment sections.

- `Q3_thoretical.py`
  - Small synthetic example for LDA projection behavior and visualization.

- `hw3.py`
  - ChipWhisperer capture and processing script.
  - Acquires traces, extracts noisy bits, and applies post-processing.

- `code.c`
  - SimpleSerial AES target firmware for ChipWhisperer.
  - Supports plaintext encryption command (`'p'`) and key update command (`'k'`).

### Data assumptions

`Applied.py` expects data files in this relative layout:

```text
3500x100/
  traces 3500x100/
    subkey_0.npy ... subkey_15.npy
  secret traces 3500x100/
    secret_subkey_0.npy ... secret_subkey_15.npy
```

The arrays are assumed to contain repeated traces per key/plaintext class.

### Main implemented techniques

- Hamming-weight leakage model with AES S-box.
- SNR-based POI selection (currently active in `leak(...)`).
- LDA and PCA helper implementations for dimensionality reduction.
- Gaussian template scoring over key hypotheses.

## Module 3: TRNG from Physical/Concurrent Noise + Post-Processing

Path: `TRNG Implementation Physical Randomness & Post-Processing/`

### What it does

Two implementations explore entropy extraction and conditioning:

- `main.c`: multithreaded C generator with mutex-protected shared-state updates.
- `mainPyhton.py`: equivalent Python threading prototype.

Both:

- Create a raw bit stream from repeated shared-state updates.
- Apply simple XOR pair folding as post-processing.

Additionally, ChipWhisperer-based generation in `hw3.py` (Module 2) implements:

- Von Neumann extraction.
- Multi-pass XOR folding.
- Output files for randomness testing workflows.

### Artifacts

- `SeqStatistics.png` appears to be a statistical-results figure for generated data.

## Prerequisites

## Python

Recommended Python version: `3.9+`

Install packages used by scripts:

```bash
pip install numpy scipy matplotlib tqdm chipwhisperer timeit2
```

Notes:

- `chipwhisperer` is only required for hardware capture scripts (`hw3.py`).
- For offline analysis (`Applied.py`, `Q3_thoretical.py`), `numpy/scipy/matplotlib/tqdm` are sufficient.

## C Firmware / C Programs

- GCC/Clang toolchain for local C examples (`main.c`).
- ChipWhisperer build environment for target firmware (`code.c`), including SimpleSerial support and AES helper headers.

## MATLAB

- MATLAB environment for `3.2.m` and any RNG helper functions on path.

## Quick Start

### 1) Entropy and MI scoring (MATLAB)

1. Open MATLAB in:
   `Information Theory & Entropy Analysis in Secure Hardware/`
2. Ensure `RNG1..RNG4` are available.
3. Run `3.2.m`.
4. Inspect `score1..score4`.

### 2) Side-channel analysis (Python)

1. Place trace datasets in expected `3500x100/...` folders.
2. Open terminal in:
   `Secure Hardware PCA & LDA Dimensionality Reduction/`
3. Run:

```bash
python Applied.py
```

4. Review printed key rankings and generated plots.

For toy theoretical visualization:

```bash
python Q3_thoretical.py
```

### 3) TRNG prototype (software-only)

Open terminal in:
`TRNG Implementation Physical Randomness & Post-Processing/`

Run Python prototype:

```bash
python mainPyhton.py
```

Compile/run C prototype (Linux-like toolchain):

```bash
gcc -pthread -O2 main.c -o trng_demo
./trng_demo
```

### 4) ChipWhisperer capture + bitstream extraction

Open terminal in:
`Secure Hardware PCA & LDA Dimensionality Reduction/`

Run:

```bash
python hw3.py
```

This performs trace capture (device-dependent), post-processes bit strings, and writes output text files for further statistical testing.

## Typical Workflow Across Modules

1. Build/flash target firmware (`code.c`) on ChipWhisperer target.
2. Capture traces and generate conditioned bitstrings (`hw3.py`).
3. Evaluate randomness using external suites (for example NIST STS).
4. Analyze leakage/attacks with profiling scripts (`Applied.py`).
5. Compare with information-theoretic scoring (`3.2.m`) for RNG variants.

## Limitations and Caveats

- This is an academic/lab repository; scripts are optimized for experimentation, not production hardening.
- Some scripts assume specific local dataset shapes and folder names.
- Hardware-dependent code requires exact ChipWhisperer setup and compatible firmware.
- Statistical passing is not a standalone proof of cryptographic security.

## Suggested Improvements

1. Add pinned dependency files (`requirements.txt` and MATLAB notes).
2. Add command-line arguments for dataset paths and hyperparameters.
3. Save structured outputs (JSON/CSV) in addition to console logs.
4. Add automated checks for data-shape validation before running analysis.
5. Separate hardware-capture and offline-analysis pipelines more cleanly.

## License and Academic Use

No explicit license file is currently included in this folder. Treat the contents as academic coursework material unless a license is added.
