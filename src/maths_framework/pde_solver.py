"""Custom PDE solver and numerical integration module built from scratch.

Implements:
1. Simpson's 1/3 rule for numerical integration of probability densities.
2. A 2D Finite-Difference Time-Domain (FDTD) solver for the scalar wave equation:
       d^2 u / dt^2 = c^2 * (d^2 u / dx^2 + d^2 u / dy^2)
   with support for solid barriers (slits) and simple absorbing edges.
"""

from __future__ import annotations
import math
from typing import Callable, List, Sequence


def simpson_integrate(values: Sequence[float], dx: float) -> float:
    """Approximates the definite integral of equally spaced samples using Simpson's rule.

    Uses composite Simpson's 1/3 rule for an odd number of points (even number of intervals).
    If an even number of points is given, applies the trapezoidal rule on the last interval.

    Args:
        values: Sampled function values f(x_i) (at least 2 points).
        dx: Uniform spacing between consecutive samples (must be > 0).

    Returns:
        float: Approximate value of the definite integral.

    Raises:
        ValueError: If fewer than 2 values are given or dx is non-positive/non-finite.
        TypeError: If any sample or dx is not numeric.
    """
    if isinstance(dx, bool) or not isinstance(dx, (int, float)):
        raise TypeError("dx must be an int or float.")
    if math.isnan(dx) or math.isinf(dx) or dx <= 0.0:
        raise ValueError("dx must be a positive finite number.")
    if len(values) < 2:
        raise ValueError("At least two sample values are required for integration.")

    for v in values:
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise TypeError("All sample values must be numeric.")
        if math.isnan(v) or math.isinf(v):
            raise ValueError("All sample values must be finite.")

    n = len(values)
    if n == 2:
        return 0.5 * (values[0] + values[1]) * dx

    # Number of intervals
    num_intervals = n - 1
    end_idx = num_intervals if num_intervals % 2 == 0 else num_intervals - 1

    total = values[0] + values[end_idx]
    for i in range(1, end_idx):
        weight = 4.0 if i % 2 == 1 else 2.0
        total += weight * values[i]

    integral = total * (dx / 3.0)

    # Handle leftover single interval if number of intervals is odd
    if end_idx < num_intervals:
        integral += 0.5 * (values[end_idx] + values[num_intervals]) * dx

    return float(integral)


class WaveSolver2D:
    """2D Finite-Difference Time-Domain (FDTD) solver for the scalar wave equation.

    Maintains three 2D grids (u_prev, u_curr, u_next) representing the wave
    amplitude at time steps n-1, n, and n+1, plus an optional barrier mask.
    """

    def __init__(
        self,
        width: int,
        height: int,
        dx: float = 1.0,
        dt: float = 0.5,
        wave_speed: float = 1.0,
        damping: float = 0.995,
    ) -> None:
        """Initializes the 2D wave simulation grid.

        Args:
            width: Number of grid columns (must be >= 5).
            height: Number of grid rows (must be >= 5).
            dx: Spatial grid step (> 0).
            dt: Time step (> 0).
            wave_speed: Propagation speed c (> 0).
            damping: Multiplicative damping factor per step in (0, 1].

        Raises:
            TypeError: If dimensions or parameters have invalid types.
            ValueError: If parameters violate stability (CFL condition) or bounds.
        """
        if isinstance(width, bool) or isinstance(height, bool) or not isinstance(width, int) or not isinstance(height, int):
            raise TypeError("Grid width and height must be integers.")
        if width < 5 or height < 5:
            raise ValueError("Grid dimensions must be at least 5x5.")

        for name, val in (("dx", dx), ("dt", dt), ("wave_speed", wave_speed), ("damping", damping)):
            if isinstance(val, bool) or not isinstance(val, (int, float)):
                raise TypeError(f"{name} must be an int or float.")
            if math.isnan(val) or math.isinf(val):
                raise ValueError(f"{name} must be finite.")

        if dx <= 0.0 or dt <= 0.0 or wave_speed <= 0.0:
            raise ValueError("dx, dt, and wave_speed must be strictly positive.")
        if not (0.0 < damping <= 1.0):
            raise ValueError("damping must be in the interval (0, 1].")

        # 2D CFL stability condition: c * dt / dx <= 1 / sqrt(2)
        courant = (wave_speed * dt) / dx
        if courant > (1.0 / math.sqrt(2.0)):
            raise ValueError(
                f"CFL stability condition violated: Courant number {courant:.4f} > {1.0 / math.sqrt(2.0):.4f}."
            )

        self._width: int = width
        self._height: int = height
        self._dx: float = float(dx)
        self._dt: float = float(dt)
        self._wave_speed: float = float(wave_speed)
        self._courant_sq: float = courant * courant
        self._damping: float = float(damping)
        self._time_step: int = 0

        self._u_prev: List[List[float]] = self._make_grid(0.0)
        self._u_curr: List[List[float]] = self._make_grid(0.0)
        self._u_next: List[List[float]] = self._make_grid(0.0)
        self._barrier: List[List[bool]] = [[False] * width for _ in range(height)]

    def _make_grid(self, fill: float) -> List[List[float]]:
        """Allocates a height x width grid filled with a constant value."""
        return [[fill] * self._width for _ in range(self._height)]

    @property
    def width(self) -> int:
        """Returns the grid width (number of columns)."""
        return self._width

    @property
    def height(self) -> int:
        """Returns the grid height (number of rows)."""
        return self._height

    @property
    def time_step(self) -> int:
        """Returns the number of elapsed simulation steps."""
        return self._time_step

    @property
    def courant_number(self) -> float:
        """Returns the dimensionless Courant number c * dt / dx."""
        return math.sqrt(self._courant_sq)

    def reset(self) -> None:
        """Clears the wave fields and resets the time step counter."""
        self._u_prev = self._make_grid(0.0)
        self._u_curr = self._make_grid(0.0)
        self._u_next = self._make_grid(0.0)
        self._time_step = 0

    def set_barrier(self, x: int, y: int, is_wall: bool = True) -> None:
        """Sets or clears a solid barrier cell at grid coordinates (x, y)."""
        if not (0 <= x < self._width and 0 <= y < self._height):
            raise IndexError(f"Barrier coordinate ({x}, {y}) out of grid bounds.")
        self._barrier[y][x] = bool(is_wall)
        if is_wall:
            self._u_prev[y][x] = 0.0
            self._u_curr[y][x] = 0.0
            self._u_next[y][x] = 0.0

    def clear_barriers(self) -> None:
        """Removes all barriers from the grid."""
        self._barrier = [[False] * self._width for _ in range(self._height)]

    def inject_source(self, x: int, y: int, amplitude: float) -> None:
        """Injects a wave displacement at grid cell (x, y) if not a barrier."""
        if not (0 <= x < self._width and 0 <= y < self._height):
            raise IndexError(f"Source coordinate ({x}, {y}) out of grid bounds.")
        if isinstance(amplitude, bool) or not isinstance(amplitude, (int, float)):
            raise TypeError("Amplitude must be an int or float.")
        if math.isnan(amplitude) or math.isinf(amplitude):
            raise ValueError("Amplitude must be finite.")
        if not self._barrier[y][x]:
            self._u_curr[y][x] = float(amplitude)

    def step(self) -> None:
        """Advances the 2D wave field by one time step using the 5-point Laplacian."""
        c2 = self._courant_sq
        damp = self._damping
        u_p = self._u_prev
        u_c = self._u_curr
        u_n = self._u_next
        barrier = self._barrier

        for y in range(1, self._height - 1):
            row_p = u_p[y]
            row_c = u_c[y]
            row_n = u_n[y]
            row_up = u_c[y - 1]
            row_dn = u_c[y + 1]
            b_row = barrier[y]

            for x in range(1, self._width - 1):
                if b_row[x]:
                    row_n[x] = 0.0
                    continue
                laplacian = row_c[x + 1] + row_c[x - 1] + row_up[x] + row_dn[x] - 4.0 * row_c[x]
                row_n[x] = (2.0 * row_c[x] - row_p[x] + c2 * laplacian) * damp

        # Rotate buffers without reallocating memory
        self._u_prev, self._u_curr, self._u_next = self._u_curr, self._u_next, self._u_prev
        self._time_step += 1

    def get_amplitude(self, x: int, y: int) -> float:
        """Returns the current wave amplitude u(x, y)."""
        return self._u_curr[y][x]

    def get_intensity_column(self, x: int) -> List[float]:
        """Returns |u(x, y)|^2 along a vertical detector column x."""
        if not (0 <= x < self._width):
            raise IndexError(f"Column index {x} out of bounds.")
        return [self._u_curr[y][x] ** 2 for y in range(self._height)]

    def total_energy(self) -> float:
        """Computes a discrete L2 energy proxy sum(u_curr^2) across the grid."""
        return sum(val * val for row in self._u_curr for val in row)