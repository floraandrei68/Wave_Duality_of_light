"""Unit tests for the custom linear algebra module."""

import math
import unittest
from src.maths_framework.linear_algebra import Matrix, Vector, solve_tridiagonal


class TestVector(unittest.TestCase):
    """Test suite for Vector operations and validation."""

    def test_init_and_basic_access(self) -> None:
        v = Vector([3, 4])
        self.assertEqual(len(v), 2)
        self.assertEqual(v[0], 3.0)
        self.assertEqual(v.data, [3.0, 4.0])
        v[1] = 12
        self.assertEqual(v[1], 12.0)

    def test_init_validation(self) -> None:
        with self.assertRaises(TypeError):
            Vector("123")  # type: ignore
        with self.assertRaises(ValueError):
            Vector([])
        with self.assertRaises(TypeError):
            Vector([1, True])
        with self.assertRaises(ValueError):
            Vector([1.0, float("nan")])

    def test_operations(self) -> None:
        v1 = Vector([1.0, 2.0, 3.0])
        v2 = Vector([4.0, 5.0, 6.0])

        self.assertAlmostEqual(Vector([3.0, 4.0]).norm(), 5.0)
        self.assertEqual(v1.dot(v2), 32.0)
        self.assertEqual(v1.scale(2), Vector([2.0, 4.0, 6.0]))
        self.assertEqual(v1 + v2, Vector([5.0, 7.0, 9.0]))
        self.assertEqual(v2 - v1, Vector([3.0, 3.0, 3.0]))
        self.assertNotEqual(v1, "not a vector")
        self.assertIn("Vector(", repr(v1))

    def test_operation_errors(self) -> None:
        v1 = Vector([1.0, 2.0])
        v2 = Vector([1.0, 2.0, 3.0])
        with self.assertRaises(TypeError):
            _ = v1.dot("bad")  # type: ignore
        with self.assertRaises(ValueError):
            _ = v1.dot(v2)
        with self.assertRaises(TypeError):
            _ = v1 + 5  # type: ignore
        with self.assertRaises(ValueError):
            _ = v1 + v2
        with self.assertRaises(TypeError):
            _ = v1 - 5  # type: ignore
        with self.assertRaises(ValueError):
            _ = v1 - v2


class TestMatrix(unittest.TestCase):
    """Test suite for Matrix operations and validation."""

    def test_init_zeros_identity(self) -> None:
        m = Matrix([[1, 2], [3, 4]])
        self.assertEqual(m.shape, (2, 2))
        self.assertEqual(m.get(1, 0), 3.0)
        m.set(0, 1, 9)
        self.assertEqual(m.get(0, 1), 9.0)

        z = Matrix.zeros(2, 3)
        self.assertEqual(z.shape, (2, 3))
        self.assertEqual(z.get(1, 2), 0.0)

        eye = Matrix.identity(2)
        self.assertEqual(eye, Matrix([[1.0, 0.0], [0.0, 1.0]]))
        self.assertNotEqual(eye, "not a matrix")
        self.assertIn("Matrix(", repr(eye))

    def test_init_validation(self) -> None:
        with self.assertRaises(ValueError):
            Matrix([])
        with self.assertRaises(ValueError):
            Matrix([[]])
        with self.assertRaises(ValueError):
            Matrix([[1, 2], [3]])
        with self.assertRaises(TypeError):
            Matrix.zeros(2.5, 3)  # type: ignore
        with self.assertRaises(ValueError):
            Matrix.zeros(0, 3)

    def test_transpose_and_multiply(self) -> None:
        a = Matrix([[1, 2, 3], [4, 5, 6]])
        self.assertEqual(a.transpose(), Matrix([[1, 4], [2, 5], [3, 6]]))

        b = Matrix([[7, 8], [9, 10], [11, 12]])
        self.assertEqual(a.multiply(b), Matrix([[58, 64], [139, 154]]))

        v = Vector([1, 0, 2])
        self.assertEqual(a.multiply_vector(v), Vector([7, 16]))

    def test_multiply_errors(self) -> None:
        a = Matrix([[1, 2], [3, 4]])
        b = Matrix([[1, 2, 3]])
        with self.assertRaises(TypeError):
            a.multiply("bad")  # type: ignore
        with self.assertRaises(ValueError):
            a.multiply(b)
        with self.assertRaises(TypeError):
            a.multiply_vector("bad")  # type: ignore
        with self.assertRaises(ValueError):
            a.multiply_vector(Vector([1, 2, 3]))


class TestThomasAlgorithm(unittest.TestCase):
    """Test suite for solve_tridiagonal."""

    def test_solve_valid_system(self) -> None:
        # 2*x0 + 1*x1 = 5
        # 1*x0 + 3*x1 + 1*x2 = 10
        # 1*x1 + 2*x2 = 8
        # Solution: x = [1, 2, 3]
        x = solve_tridiagonal(
            lower=[1.0, 1.0],
            diag=[2.0, 3.0, 2.0],
            upper=[1.0, 1.0],
            rhs=[5.0, 10.0, 8.0],
        )
        for computed, expected in zip(x, [1.0, 2.0, 3.0]):
            self.assertAlmostEqual(computed, expected, places=9)

    def test_solve_single_equation(self) -> None:
        x = solve_tridiagonal(lower=[], diag=[4.0], upper=[], rhs=[12.0])
        self.assertAlmostEqual(x[0], 3.0)

    def test_solve_errors(self) -> None:
        with self.assertRaises(ValueError):
            solve_tridiagonal([], [], [], [])
        with self.assertRaises(ValueError):
            solve_tridiagonal([1.0], [2.0, 3.0], [], [1.0, 2.0])
        with self.assertRaises(ValueError):
            solve_tridiagonal([1.0], [0.0, 2.0], [1.0], [1.0, 2.0])
        with self.assertRaises(ValueError):
            solve_tridiagonal([1.0], [1.0, 1.0], [1.0], [1.0, 2.0])


if __name__ == "__main__":
    unittest.main()