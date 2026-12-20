"""Data models for the Double-Slit Experiment simulation service layer."""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Tuple


@dataclass
class SimulationConfig:
    """Validated configuration parameters for the double-slit experiment.

    Attributes:
        wavelength: Wavelength of the light/electron wave (arbitrary grid units, 2.0 - 20.0).
        slit_separation: Vertical center-to-center distance between the two slits (6 - 40).
        slit_width: Opening height of each slit in grid cells (1 - 12).
        num_slits: Number of open slits (1 or 2).
        detector_active: If True, a 'which-way' observer collapses interference at the slits.
        emission_rate: Number of particles detected per simulation update (0 - 50).
        grid_width: Horizontal resolution of the 2D wave grid.
        grid_height: Vertical resolution of the 2D wave grid.
        barrier_x: Horizontal column index where the double-slit barrier is placed.
        screen_x: Horizontal column index of the detection screen.
        damping: Wave damping factor per step in (0, 1].
    """

    wavelength: float = 6.0
    slit_separation: int = 16
    slit_width: int = 4
    num_slits: int = 2
    detector_active: bool = False
    emission_rate: int = 5
    grid_width: int = 120
    grid_height: int = 80
    barrier_x: int = 45
    screen_x: int = 112
    damping: float = 0.992


@dataclass
class SimulationSnapshot:
    """Read-only snapshot passed from Services to GUI for rendering each frame."""

    time_step: int
    grid_width: int
    grid_height: int
    barrier_x: int
    screen_x: int
    barrier_mask: List[List[bool]]
    wave_field: List[List[float]]
    screen_intensity: List[float]
    particle_hits: List[int]
    total_particles: int
    detector_active: bool
    num_slits: int
    recent_impacts: List[Tuple[int, int]] = field(default_factory=list)