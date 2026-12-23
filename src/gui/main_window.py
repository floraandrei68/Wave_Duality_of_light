"""Main Tkinter window for the Double-Slit Experiment 2D Simulation."""

from __future__ import annotations
import tkinter as tk
from tkinter import messagebox, ttk
from src.gui.canvas_renderer import DoubleSlitCanvasRenderer
from src.services.models import SimulationConfig
from src.services.simulation_service import DoubleSlitSimulationService
from src.services.validators import ValidationError


class MainWindow:
    """Interactive desktop GUI binding user controls to DoubleSlitSimulationService."""

    def __init__(self, root: tk.Tk) -> None:
        """Builds widgets, initializes the service, and starts the animation loop."""
        self._root = root
        self._root.title("Double-Slit Experiment 2D — Wave-Particle Duality")
        self._root.resizable(False, False)

        self._service = DoubleSlitSimulationService()
        self._running = True
        self._cell_size = 6
        self._histogram_width = 170

        cfg = self._service.config
        canvas_w = cfg.grid_width * self._cell_size + self._histogram_width
        canvas_h = cfg.grid_height * self._cell_size

        # Main layout frames
        main_frame = ttk.Frame(root, padding=10)
        main_frame.grid(row=0, column=0, sticky="nsew")

        self._canvas = tk.Canvas(main_frame, width=canvas_w, height=canvas_h, bg="#0f192d", highlightthickness=0)
        self._canvas.grid(row=0, column=0, padx=(0, 12))
        self._renderer = DoubleSlitCanvasRenderer(self._canvas, self._cell_size, self._histogram_width)

        controls = ttk.LabelFrame(main_frame, text="Simulation Controls", padding=10)
        controls.grid(row=0, column=1, sticky="ns")

        # Control variables
        self._wavelength_var = tk.DoubleVar(value=cfg.wavelength)
        self._slit_sep_var = tk.IntVar(value=cfg.slit_separation)
        self._slit_width_var = tk.IntVar(value=cfg.slit_width)
        self._emission_var = tk.IntVar(value=cfg.emission_rate)
        self._num_slits_var = tk.IntVar(value=cfg.num_slits)
        self._detector_var = tk.BooleanVar(value=cfg.detector_active)

        row = 0
        row = self._add_slider(controls, row, "Wavelength (λ)", self._wavelength_var, 2.0, 18.0, 0.5)
        row = self._add_slider(controls, row, "Slit Separation", self._slit_sep_var, 6, 36, 1)
        row = self._add_slider(controls, row, "Slit Width", self._slit_width_var, 1, 10, 1)
        row = self._add_slider(controls, row, "Emission Rate (particles/frame)", self._emission_var, 0, 30, 1)

        # Slit count selector
        ttk.Label(controls, text="Open Slits:").grid(row=row, column=0, sticky="w", pady=(8, 2))
        row += 1
        slit_frame = ttk.Frame(controls)
        slit_frame.grid(row=row, column=0, sticky="w", pady=(0, 8))
        ttk.Radiobutton(slit_frame, text="1 Slit", variable=self._num_slits_var, value=1, command=self._apply_config).pack(side="left", padx=(0, 8))
        ttk.Radiobutton(slit_frame, text="2 Slits", variable=self._num_slits_var, value=2, command=self._apply_config).pack(side="left")
        row += 1

        # Which-way detector toggle
        ttk.Checkbutton(
            controls,
            text="Activate 'Which-Way' Detector\n(Collapses Interference)",
            variable=self._detector_var,
            command=self._apply_config,
        ).grid(row=row, column=0, sticky="w", pady=8)
        row += 1

        # Action buttons
        btn_frame = ttk.Frame(controls)
        btn_frame.grid(row=row, column=0, sticky="ew", pady=(12, 4))
        self._toggle_btn = ttk.Button(btn_frame, text="Pause", command=self._toggle_running)
        self._toggle_btn.pack(side="left", fill="x", expand=True, padx=(0, 4))
        ttk.Button(btn_frame, text="Reset", command=self._reset_simulation).pack(side="left", fill="x", expand=True, padx=(4, 0))
        row += 1

        # Status readout
        self._status_var = tk.StringVar(value="Running | Quantum Interference Mode")
        ttk.Label(controls, textvariable=self._status_var, foreground="#2f3542", wraplength=210).grid(
            row=row, column=0, sticky="w", pady=(12, 0)
        )

        self._tick()

    def _add_slider(
        self,
        parent: ttk.LabelFrame,
        row: int,
        label: str,
        variable: tk.Variable,
        min_val: float,
        max_val: float,
        resolution: float,
    ) -> int:
        """Helper to add a labeled Tkinter Scale slider bound to _apply_config."""
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky="w", pady=(6, 0))
        scale = tk.Scale(
            parent,
            from_=min_val,
            to=max_val,
            resolution=resolution,
            orient="horizontal",
            variable=variable,
            length=210,
            command=lambda _v: self._apply_config(),
        )
        scale.grid(row=row + 1, column=0, sticky="ew")
        return row + 2

    def _apply_config(self) -> None:
        """Reads GUI controls, validates them through the service, and updates state safely."""
        current = self._service.config
        candidate = SimulationConfig(
            wavelength=float(self._wavelength_var.get()),
            slit_separation=int(self._slit_sep_var.get()),
            slit_width=int(self._slit_width_var.get()),
            num_slits=int(self._num_slits_var.get()),
            detector_active=bool(self._detector_var.get()),
            emission_rate=int(self._emission_var.get()),
            grid_width=current.grid_width,
            grid_height=current.grid_height,
            barrier_x=current.barrier_x,
            screen_x=current.screen_x,
            damping=current.damping,
        )
        try:
            self._service.update_config(candidate)
            mode = "Classical (Detector ON)" if candidate.detector_active else "Quantum Interference"
            state = "Running" if self._running else "Paused"
            self._status_var.set(f"{state} | {mode}")
        except ValidationError as err:
            messagebox.showwarning("Invalid Parameter", str(err))

    def _toggle_running(self) -> None:
        """Pauses or resumes the simulation loop."""
        self._running = not self._running
        self._toggle_btn.config(text="Pause" if self._running else "Start")
        self._apply_config()

    def _reset_simulation(self) -> None:
        """Clears the wave field and resets particle hit counters."""
        self._service.reset()
        snapshot = self._service.step(num_substeps=1)
        self._renderer.render(snapshot)

    def _tick(self) -> None:
        """Advances one animation frame and reschedules itself."""
        if self._running:
            snapshot = self._service.step(num_substeps=2)
            self._renderer.render(snapshot)
        self._root.after(30, self._tick)