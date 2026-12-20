"""Strict input validation utilities for the Double-Slit simulation.

Every user-editable parameter passed from the GUI or API must pass through
these validators to ensure physical consistency and prevent crashes regardless
of malformed input.
"""

from __future__ import annotations
import math
from typing import Any
from src.services.models import SimulationConfig


class ValidationError(ValueError):
    """Raised when simulation input data fails validation rules."""


def validate_float_range(value: Any, name: str, min_val: float, max_val: float) -> float:
    """Validates and parses a finite float within [min_val, max_val].

    Accepts int, float, or numeric strings (e.g. from GUI text entries).
    """
    if isinstance(value, bool):
        raise ValidationError(f"{name} must be a number, not a boolean.")
    try:
        parsed = float(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"{name} must be a valid number.") from exc

    if math.isnan(parsed) or math.isinf(parsed):
        raise ValidationError(f"{name} must be a finite number.")
    if not (min_val <= parsed <= max_val):
        raise ValidationError(f"{name} must be between {min_val} and {max_val}, got {parsed}.")
    return parsed


def validate_int_range(value: Any, name: str, min_val: int, max_val: int) -> int:
    """Validates and parses an integer within [min_val, max_val].

    Rejects booleans, non-numeric strings, and floats with fractional parts.
    """
    if isinstance(value, bool):
        raise ValidationError(f"{name} must be an integer, not a boolean.")
    if isinstance(value, float):
        if math.isnan(value) or math.isinf(value) or not value.is_integer():
            raise ValidationError(f"{name} must be a whole integer.")
        parsed = int(value)
    elif isinstance(value, int):
        parsed = value
    elif isinstance(value, str):
        stripped = value.strip()
        try:
            parsed = int(stripped)
        except ValueError as exc:
            raise ValidationError(f"{name} must be a valid integer string.") from exc
    else:
        raise ValidationError(f"{name} must be an integer.")

    if not (min_val <= parsed <= max_val):
        raise ValidationError(f"{name} must be between {min_val} and {max_val}, got {parsed}.")
    return parsed


def validate_bool(value: Any, name: str) -> bool:
    """Validates a boolean flag."""
    if not isinstance(value, bool):
        raise ValidationError(f"{name} must be a boolean (True or False).")
    return value


def validate_config(config: SimulationConfig) -> SimulationConfig:
    """Validates all fields and cross-field constraints of a SimulationConfig.

    Returns:
        SimulationConfig: A clean, validated configuration instance.

    Raises:
        ValidationError: If any field or geometric constraint is invalid.
    """
    if not isinstance(config, SimulationConfig):
        raise ValidationError("config must be a SimulationConfig instance.")

    grid_width = validate_int_range(config.grid_width, "grid_width", 30, 300)
    grid_height = validate_int_range(config.grid_height, "grid_height", 30, 200)

    barrier_x = validate_int_range(config.barrier_x, "barrier_x", 5, grid_width - 10)
    screen_x = validate_int_range(config.screen_x, "screen_x", barrier_x + 5, grid_width - 2)

    wavelength = validate_float_range(config.wavelength, "wavelength", 2.0, 20.0)
    slit_width = validate_int_range(config.slit_width, "slit_width", 1, 12)
    slit_separation = validate_int_range(config.slit_separation, "slit_separation", 4, grid_height - 10)
    num_slits = validate_int_range(config.num_slits, "num_slits", 1, 2)
    detector_active = validate_bool(config.detector_active, "detector_active")
    emission_rate = validate_int_range(config.emission_rate, "emission_rate", 0, 50)
    damping = validate_float_range(config.damping, "damping", 0.5, 1.0)

    # Cross-field geometric checks: ensure slits fit inside grid without overlapping
    if num_slits == 2 and slit_separation <= slit_width:
        raise ValidationError(
            "slit_separation must be strictly greater than slit_width when two slits are open."
        )
    if num_slits == 2 and (slit_separation + slit_width) >= (grid_height - 4):
        raise ValidationError(
            "Slits exceed the vertical boundaries of the simulation grid."
        )

    return SimulationConfig(
        wavelength=wavelength,
        slit_separation=slit_separation,
        slit_width=slit_width,
        num_slits=num_slits,
        detector_active=detector_active,
        emission_rate=emission_rate,
        grid_width=grid_width,
        grid_height=grid_height,
        barrier_x=barrier_x,
        screen_x=screen_x,
        damping=damping,
    )