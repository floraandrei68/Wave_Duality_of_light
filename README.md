# Double-Slit Experiment 2D Simulation

A 2D desktop simulation illustrating the **wave-particle duality** of light and electrons in the classic Double-Slit Experiment. Built entirely in Python using a **custom-built mathematical framework** (no NumPy/SciPy for core computations) and a strict **3-tier layered architecture**.

## Key Features
- **Custom Maths Framework (`src/maths_framework`)**:
  - `ComplexNumber`: Full complex arithmetic, polar form, Euler's formula, modulus, and phase.
  - `Vector` & `Matrix` + `solve_tridiagonal`: Linear algebra primitives and Thomas algorithm.
  - `WaveSolver2D` & `simpson_integrate`: 2D FDTD scalar wave equation solver and Simpson's 1/3 numerical integration.
  - Probability distributions & **Inverse Transform Sampling** (`normalize_distribution`, `compute_cdf`, `sample_index_from_cdf`).
- **Validation & Business Logic (`src/services`)**:
  - Strict input validation (`ValidationError`) preventing crashes regardless of malformed inputs.
  - `DoubleSlitSimulationService` managing 1 or 2 slits, wave emission, classical "which-way" detector collapse, and particle detection.
- **Interactive 2D GUI (`src/gui`)**:
  - Real-time wave amplitude visualization, slit barrier, detector badge, discrete particle hits, and intensity overlay histogram.
  - Built with Python's standard `tkinter` library (zero external runtime dependencies).

## Prerequisites
- **Python 3.10+** (with standard `tkinter` support included on Windows/macOS).
- `coverage` package *(only required to regenerate test coverage reports)*.

## Installation & Running

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/](https://github.com/)<YOUR_USERNAME>/<YOUR_REPO_NAME>.git
   cd <YOUR_REPO_NAME>