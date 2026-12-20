"""Unit tests for simulation input validators and models."""

import unittest
from src.services.models import SimulationConfig
from src.services.validators import (
    ValidationError,
    validate_bool,
    validate_config,
    validate_float_range,
    validate_int_range,
)


class TestValidators(unittest.TestCase):
    """Test suite verifying strict validation and error handling."""

    def test_validate_float_range(self) -> None:
        self.assertEqual(validate_float_range(5, "x", 1.0, 10.0), 5.0)
        self.assertEqual(validate_float_range("7.5", "x", 1.0, 10.0), 7.5)

        with self.assertRaises(ValidationError):
            validate_float_range(True, "x", 0.0, 10.0)
        with self.assertRaises(ValidationError):
            validate_float_range("abc", "x", 0.0, 10.0)
        with self.assertRaises(ValidationError):
            validate_float_range(float("nan"), "x", 0.0, 10.0)
        with self.assertRaises(ValidationError):
            validate_float_range(float("inf"), "x", 0.0, 10.0)
        with self.assertRaises(ValidationError):
            validate_float_range(15.0, "x", 0.0, 10.0)

    def test_validate_int_range(self) -> None:
        self.assertEqual(validate_int_range(4, "n", 1, 10), 4)
        self.assertEqual(validate_int_range(4.0, "n", 1, 10), 4)
        self.assertEqual(validate_int_range(" 6 ", "n", 1, 10), 6)

        with self.assertRaises(ValidationError):
            validate_int_range(False, "n", 0, 10)
        with self.assertRaises(ValidationError):
            validate_int_range(3.5, "n", 0, 10)
        with self.assertRaises(ValidationError):
            validate_int_range("3.5", "n", 0, 10)
        with self.assertRaises(ValidationError):
            validate_int_range(None, "n", 0, 10)
        with self.assertRaises(ValidationError):
            validate_int_range(20, "n", 0, 10)

    def test_validate_bool(self) -> None:
        self.assertTrue(validate_bool(True, "flag"))
        self.assertFalse(validate_bool(False, "flag"))
        with self.assertRaises(ValidationError):
            validate_bool(1, "flag")

    def test_validate_config_valid_and_invalid(self) -> None:
        cfg = SimulationConfig()
        validated = validate_config(cfg)
        self.assertEqual(validated.num_slits, 2)

        with self.assertRaises(ValidationError):
            validate_config("not a config")  # type: ignore

        # Overlapping slits
        with self.assertRaises(ValidationError):
            validate_config(SimulationConfig(slit_separation=4, slit_width=4, num_slits=2))

        # Slits too close to vertical grid edge
        with self.assertRaises(ValidationError):
            validate_config(SimulationConfig(grid_height=30, slit_separation=20, slit_width=8, num_slits=2))

        # Screen before barrier
        with self.assertRaises(ValidationError):
            validate_config(SimulationConfig(barrier_x=50, screen_x=40))


if __name__ == "__main__":
    unittest.main()