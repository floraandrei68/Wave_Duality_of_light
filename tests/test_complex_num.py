"""Unit tests for the custom ComplexNumber module."""

import math
import unittest
from src.maths_framework.complex_num import ComplexNumber


class TestComplexNumber(unittest.TestCase):
    """Comprehensive test suite for ComplexNumber operations and edge cases."""

    def test_init_and_properties(self) -> None:
        z = ComplexNumber(3, -4.5)
        self.assertEqual(z.real, 3.0)
        self.assertEqual(z.imag, -4.5)

        default_z = ComplexNumber()
        self.assertEqual(default_z.real, 0.0)
        self.assertEqual(default_z.imag, 0.0)

    def test_init_validation(self) -> None:
        with self.assertRaises(TypeError):
            ComplexNumber("3", 1)  # type: ignore
        with self.assertRaises(TypeError):
            ComplexNumber(1, None)  # type: ignore
        with self.assertRaises(TypeError):
            ComplexNumber(True, 0)
        with self.assertRaises(TypeError):
            ComplexNumber(0, False)
        with self.assertRaises(ValueError):
            ComplexNumber(float("nan"), 0)
        with self.assertRaises(ValueError):
            ComplexNumber(0, float("inf"))

    def test_polar_and_euler(self) -> None:
        z = ComplexNumber.from_polar(2.0, math.pi / 3)
        self.assertAlmostEqual(z.real, 1.0)
        self.assertAlmostEqual(z.imag, math.sqrt(3))

        euler = ComplexNumber.exp_i(math.pi)
        self.assertTrue(euler.is_close(ComplexNumber(-1.0, 0.0)))

    def test_polar_validation(self) -> None:
        with self.assertRaises(TypeError):
            ComplexNumber.from_polar("2", 0)  # type: ignore
        with self.assertRaises(TypeError):
            ComplexNumber.from_polar(2, "0")  # type: ignore
        with self.assertRaises(ValueError):
            ComplexNumber.from_polar(-1.0, 0.5)
        with self.assertRaises(ValueError):
            ComplexNumber.from_polar(1.0, float("inf"))

    def test_magnitude_phase_conjugate(self) -> None:
        z = ComplexNumber(3.0, 4.0)
        self.assertEqual(z.magnitude_squared(), 25.0)
        self.assertEqual(z.magnitude(), 5.0)
        self.assertEqual(abs(z), 5.0)
        self.assertAlmostEqual(z.phase(), math.atan2(4.0, 3.0))
        self.assertEqual(z.conjugate(), ComplexNumber(3.0, -4.0))

    def test_arithmetic_operations(self) -> None:
        z1 = ComplexNumber(2.0, 3.0)
        z2 = ComplexNumber(4.0, -1.0)

        # Addition & subtraction
        self.assertEqual(z1 + z2, ComplexNumber(6.0, 2.0))
        self.assertEqual(z1 + 5, ComplexNumber(7.0, 3.0))
        self.assertEqual(5 + z1, ComplexNumber(7.0, 3.0))
        self.assertEqual(z1 - z2, ComplexNumber(-2.0, 4.0))
        self.assertEqual(10 - z1, ComplexNumber(8.0, -3.0))
        self.assertEqual(-z1, ComplexNumber(-2.0, -3.0))

        # Multiplication
        self.assertEqual(z1 * z2, ComplexNumber(11.0, 10.0))
        self.assertEqual(z1 * 2, ComplexNumber(4.0, 6.0))
        self.assertEqual(2 * z1, ComplexNumber(4.0, 6.0))

        # Division
        quotient = ComplexNumber(11.0, 10.0) / z2
        self.assertTrue(quotient.is_close(z1))
        self.assertEqual(ComplexNumber(4.0, 6.0) / 2, ComplexNumber(2.0, 3.0))
        self.assertTrue((5.0 / ComplexNumber(1.0, 2.0)).is_close(ComplexNumber(1.0, -2.0)))

    def test_division_by_zero_and_invalid_operand(self) -> None:
        z = ComplexNumber(1.0, 1.0)
        with self.assertRaises(ZeroDivisionError):
            _ = z / ComplexNumber(0.0, 0.0)
        with self.assertRaises(ZeroDivisionError):
            _ = z / 0
        with self.assertRaises(TypeError):
            _ = z + "invalid"  # type: ignore
        with self.assertRaises(TypeError):
            _ = z * True

    def test_equality_and_repr(self) -> None:
        z1 = ComplexNumber(1.5, -2.5)
        z2 = ComplexNumber(1.5, -2.5)
        self.assertEqual(z1, z2)
        self.assertNotEqual(z1, "not a complex")
        self.assertFalse(z1.is_close("not a complex"))  # type: ignore
        self.assertIn("1.5", repr(z1))
        self.assertIn("- 2.5i", repr(z1))
        self.assertIn("+ 2.5i", repr(z1.conjugate()))


if __name__ == "__main__":
    unittest.main()