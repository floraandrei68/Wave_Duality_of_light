"""Core simulation service orchestrating the 2D Double-Slit Experiment.

Connects the custom maths framework (WaveSolver2D, probability distributions)
with strict configuration validation, exposing a clean API for the GUI layer.
"""

from __future__ import annotations
import math
import random
from typing import List, Optional, Tuple
from src.maths_framework.distributions import (
    compute_cdf,
    sample_index_from_cdf,
)
from src.maths_framework.pde_solver import WaveSolver2D
from src.services.models import SimulationConfig, SimulationSnapshot
from src.services.validators import validate_config


class DoubleSlitSimulationService:
    """Manages state, physics stepping, and particle detection for the simulation."""

    def __init__(
        self,
        config: Optional[SimulationConfig] = None,
        rng: Optional[random.Random] = None,
    ) -> None:
        """Initializes the simulation service with a validated configuration.

        Args:
            config: Optional SimulationConfig. Defaults to standard double-slit setup.
            rng: Optional random.Random instance for deterministic testing.
        """
        initial = config if config is not None else SimulationConfig()
        self._config: SimulationConfig = validate_config(initial)
        self._rng: random.Random = rng if rng is not None else random.Random()

        self._solver: WaveSolver2D = WaveSolver2D(
            width=self._config.grid_width,
            height=self._config.grid_height,
            dx=1.0,
            dt=0.5,
            wave_speed=1.0,
            damping=self._config.damping,
        )
        self._barrier_mask: List[List[bool]] = [
            [False] * self._config.grid_width for _ in range(self._config.grid_height)
        ]
        self._particle_hits: List[int] = [0] * self._config.grid_height
        self._recent_impacts: List[Tuple[int, int]] = []
        self._total_particles: int = 0
        self._slit_centers: List[int] = []

        self._rebuild_barrier()

    @property
    def config(self) -> SimulationConfig:
        """Returns the current validated SimulationConfig."""
        return self._config

    @property
    def total_particles(self) -> int:
        """Returns the total number of particles detected on the screen."""
        return self._total_particles

    def _compute_slit_centers(self) -> List[int]:
        """Computes the vertical center row(s) of the open slit(s)."""
        mid_y = self._config.grid_height // 2
        if self._config.num_slits == 1:
            return [mid_y]
        half_sep = self._config.slit_separation // 2
        return [mid_y - half_sep, mid_y + half_sep]

    def _rebuild_barrier(self) -> None:
        """Rebuilds the solid barrier wall with open slits in the PDE solver."""
        self._solver.clear_barriers()
        w = self._config.grid_width
        h = self._config.grid_height
        bx = self._config.barrier_x

        self._barrier_mask = [[False] * w for _ in range(h)]
        self._slit_centers = self._compute_slit_centers()
        half_w = self._config.slit_width // 2

        open_rows = set()
        for center in self._slit_centers:
            for r in range(center - half_w, center - half_w + self._config.slit_width):
                if 1 <= r < h - 1:
                    open_rows.add(r)

        for y in range(h):
            if y not in open_rows:
                self._barrier_mask[y][bx] = True
                self._solver.set_barrier(bx, y, True)

    def update_config(self, new_config: SimulationConfig) -> None:
        """Validates and applies a new simulation configuration.

        If grid dimensions change, re-initializes the PDE solver completely.
        """
        validated = validate_config(new_config)
        dims_changed = (
            validated.grid_width != self._config.grid_width
            or validated.grid_height != self._config.grid_height
            or validated.damping != self._config.damping
        )
        self._config = validated

        if dims_changed:
            self._solver = WaveSolver2D(
                width=validated.grid_width,
                height=validated.grid_height,
                dx=1.0,
                dt=0.5,
                wave_speed=1.0,
                damping=validated.damping,
            )
            self._particle_hits = [0] * validated.grid_height
            self._recent_impacts.clear()
            self._total_particles = 0

        self._rebuild_barrier()

    def reset(self) -> None:
        """Clears the wave field and all accumulated particle detections."""
        self._solver.reset()
        self._particle_hits = [0] * self._config.grid_height
        self._recent_impacts.clear()
        self._total_particles = 0

    def _compute_classical_profile(self) -> List[float]:
        """Computes a classical (non-interfering) intensity profile when detector is active.

        Models the collapse of wave interference into a sum of Gaussian peaks
        aligned with the open slit(s).
        """
        h = self._config.grid_height
        sigma = max(2.5, self._config.slit_width * 1.4)
        two_sigma_sq = 2.0 * sigma * sigma
        profile: List[float] = []
        for y in range(h):
            val = 0.0
            for center in self._slit_centers:
                diff = y - center
                val += math.exp(-(diff * diff) / two_sigma_sq)
            profile.append(val)
        return profile

    def step(self, num_substeps: int = 1) -> SimulationSnapshot:
        """Advances the simulation by `num_substeps` PDE iterations and samples particles.

        Args:
            num_substeps: Number of PDE time steps to advance (must be >= 1).

        Returns:
            SimulationSnapshot: Read-only frame state ready for GUI rendering.
        """
        if isinstance(num_substeps, bool) or not isinstance(num_substeps, int) or num_substeps < 1:
            raise ValueError("num_substeps must be a positive integer.")

        source_x = max(2, self._config.barrier_x // 4)
        source_y = self._config.grid_height // 2
        omega = (2.0 * math.pi) / self._config.wavelength

        for _ in range(num_substeps):
            t = self._solver.time_step
            amplitude = math.sin(omega * t * 0.5)
            self._solver.inject_source(source_x, source_y, amplitude)
            self._solver.step()

        # Select quantum interference intensity vs. classical observer distribution
        if self._config.detector_active:
            intensity = self._compute_classical_profile()
        else:
            intensity = self._solver.get_intensity_column(self._config.screen_x)

        # Sample discrete particle impacts on the detection screen
        self._recent_impacts.clear()
        if self._config.emission_rate > 0:
            cdf = compute_cdf(intensity)
            for _ in range(self._config.emission_rate):
                y_hit = sample_index_from_cdf(cdf, rng=self._rng)
                self._particle_hits[y_hit] += 1
                self._recent_impacts.append((self._config.screen_x, y_hit))
                self._total_particles += 1

        # Build a read-only copy of the wave field for the renderer
        wave_field = [
            [self._solver.get_amplitude(x, y) for x in range(self._config.grid_width)]
            for y in range(self._config.grid_height)
        ]

        return SimulationSnapshot(
            time_step=self._solver.time_step,
            grid_width=self._config.grid_width,
            grid_height=self._config.grid_height,
            barrier_x=self._config.barrier_x,
            screen_x=self._config.screen_x,
            barrier_mask=[list(row) for row in self._barrier_mask],
            wave_field=wave_field,
            screen_intensity=list(intensity),
            particle_hits=list(self._particle_hits),
            total_particles=self._total_particles,
            detector_active=self._config.detector_active,
            num_slits=self._config.num_slits,
            recent_impacts=list(self._recent_impacts),
        )