# Double-Slit Experiment 2D Simulation

A 2D desktop simulation illustrating the **wave-particle duality** of light and electrons in the classic Double-Slit Experiment, built in Python using a custom-built mathematical framework and a strict 3-tier layered architecture.

## Architecture Overview
1. **Maths Framework (`src/maths_framework`)**: Built from scratch (complex numbers, linear algebra, finite-difference PDE wave solver, probability sampling).
2. **Services (`src/services`)**: Business logic, physics state management, and strict input validation.
3. **GUI (`src/gui`)**: Interactive 2D visualization built with Python's standard `tkinter`.

## Status
- [x] Project setup and repository structure
- [ ] Custom Maths Framework
- [ ] Validation & Simulation Services
- [ ] 2D Interactive GUI
- [ ] Unit/Integration Tests (>= 99% coverage) & Documentation