# User Manual — Double-Slit Experiment 2D Simulation

## 1. Launching the Application
Run the simulator from the project root directory:
```bash
python -m src.main
The main window opens with the 2D wave simulation canvas on the left, the particle hit histogram on the right, and the interactive control panel along the far right.

2. Observing Quantum Interference (2 Slits, Detector OFF)
Ensure Open Slits is set to 2 Slits.

Leave Activate 'Which-Way' Detector unchecked.

Wait a few seconds for the wave emitted from the purple beam gun to pass through both slits and reach the yellow detection screen.

Observe the alternating bright and dark interference fringes forming in the wave field and reflected in the cyan histogram bars and white intensity curve.

3. Adjusting Simulation Parameters
Use the sliders in the Simulation Controls panel to experiment in real time:

Wavelength (λ): Increases or decreases the distance between wave crests (2.0 – 18.0). Shorter wavelengths produce narrower, more closely spaced interference fringes.

Slit Separation: Changes the vertical distance between the two slits (6 – 36).

Slit Width: Changes the opening size of each slit (1 – 10).

Emission Rate: Controls how many individual photons/electrons hit the screen per frame (0 – 30).

(If a slider combination would cause the slits to overlap or exceed the grid bounds, the app displays a warning dialog instead of crashing.)

4. Single-Slit Mode (1 Slit)
Select the 1 Slit radio button.

Click Reset to clear previous hits.

Observe a single central diffraction peak forming on the detection screen instead of multi-fringe interference.

5. Activating the 'Which-Way' Detector (Wave Collapse)
Switch back to 2 Slits.

Check Activate 'Which-Way' Detector (Collapses Interference).

Click Reset to clear the old histogram.

A red DETECTOR ON indicator appears above the barrier, and the histogram switches to orange bars displaying the classical sum of two peaks (no interference pattern).

6. Pause, Resume, and Reset
Pause / Start: Freezes or resumes the simulation loop without losing current data.

Reset: Clears the wave field and resets the screen hit counter back to 0.