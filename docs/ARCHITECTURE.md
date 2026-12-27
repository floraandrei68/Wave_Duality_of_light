# System Architecture

The application follows a **3-tier concentric layered architecture** adhering to the **Single Responsibility Principle (SRP)**, high cohesion, and low coupling:

```text
+-------------------------------------------------------+
|  GUI Layer (src/gui)                                  |
|  - MainWindow (controls, Tkinter loop)                |
|  - DoubleSlitCanvasRenderer (pure snapshot rendering) |
|                                                       |
|   +-----------------------------------------------+   |
|   |  Services Layer (src/services)                |   |
|   |  - SimulationConfig & SimulationSnapshot      |   |
|   |  - Strict Validators (validators.py)          |   |
|   |  - DoubleSlitSimulationService                |   |
|   |                                               |   |
|   |   +---------------------------------------+   |   |
|   |   |  Maths Framework (src/maths_framework)|   |   |
|   |   |  - complex_num.py                     |   |   |
|   |   |  - linear_algebra.py                  |   |   |
|   |   |  - pde_solver.py (FDTD & Simpson)     |   |   |
|   |   |  - distributions.py (CDF & sampling)  |   |   |
|   |   +---------------------------------------+   |   |
|   +-----------------------------------------------+   |
+-------------------------------------------------------+
Layer Responsibilities
Maths Framework (src/maths_framework/):

Zero dependency on GUI or service logic.

Independently unit-tested with custom assertions covering edge cases (NaN, Inf, singular matrices, CFL stability condition).

Services (src/services/):

Mediates between raw user inputs and the mathematical solver.

Validates every field and cross-field geometric constraint (e.g., preventing overlapping slits) before applying changes.

Emits immutable-style SimulationSnapshot frames to the GUI so the presentation layer never touches internal solver state.

GUI (src/gui/):

Purely responsible for capturing user interactions (sliders, radio buttons, checkboxes, buttons) and rendering SimulationSnapshot objects onto the 2D Tkinter canvas.