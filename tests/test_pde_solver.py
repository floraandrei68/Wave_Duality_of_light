"""Unit tests for the custom PDE solver and Simpson integration module."""

import math
import unittest
from src.maths_framework.pde_solver import WaveSolver2D, simpson_integrate


class TestSimpsonIntegrate(unittest.TestCase):
    """Test suite for simpson_integrate."""

    def test_exact_quadratic_odd_points(self) -> None:
        # Integral of x^2 from 0 to 2 is 8/3
        dx = 0.5
        xs = [i * dx for i in range(5)]  # 0, 0.5, 1.0, 1.5, 2.0
        ys = [x * x for x in xs]
        result = simpson_integrate(ys, dx)
        self.assertAlmostEqual(result, 8.0 / 3.0, places=9)

    def test_even_points_and_two_points(self) -> None:
        # Two points -> trapezoid
        self.assertAlmostEqual(simpson_integrate([0.0, 2.0], 1.0), 1.0)
        # Four points (odd number of intervals -> Simpson + trapezoid)
        ys = [0.0, 1.0, 2.0, 3.0]
        self.assertAlmostEqual(simpson_integrate(ys, 1.0), 4.5, places=9)

    def test_validation_errors(self) -> None:
        with self.assertRaises(TypeError):
            simpson_integrate([1.0, 2.0], "0.5")  # type: ignore
        with self.assertRaises(ValueError):
            simpson_integrate([1.0, 2.0], 0.0)
        with self.assertRaises(ValueError):
            simpson_integrate([1.0], 0.5)
        with self.assertRaises(TypeError):
            simpson_integrate([1.0, True], 0.5)
        with self.assertRaises(ValueError):
            simpson_integrate([1.0, float("inf")], 0.5)


class TestWaveSolver2D(unittest.TestCase):
    """Test suite for WaveSolver2D FDTD solver."""

    def test_init_and_properties(self) -> None:
        solver = WaveSolver2D(width=20, height=15, dx=1.0, dt=0.5, wave_speed=1.0, damping=0.99)
        self.assertEqual(solver.width, 20)
        self.assertEqual(solver.height, 15)
        self.assertEqual(solver.time_step, 0)
        self.assertAlmostEqual(solver.courant_number, 0.5)

    def test_init_validation(self) -> None:
        with self.assertRaises(TypeError):
            WaveSolver2D(10.5, 10)  # type: ignore
        with self.assertRaises(ValueError):
            WaveSolver2D(4, 10)
        with self.assertRaises(TypeError):
            WaveSolver2D(10, 10, dx="1")  # type: ignore
        with self.assertRaises(ValueError):
            WaveSolver2D(10, 10, dx=float("nan"))
        with self.assertRaises(ValueError):
            WaveSolver2D(10, 10, dx=-1.0)
        with self.assertRaises(ValueError):
            WaveSolver2D(10, 10, damping=1.5)
        with self.assertRaises(ValueError):
            # Violates CFL: 1.0 * 0.9 / 1.0 = 0.9 > 0.7071
            WaveSolver2D(10, 10, dx=1.0, dt=0.9, wave_speed=1.0)

    def test_propagation_barrier_and_reset(self) -> None:
        solver = WaveSolver2D(width=15, height=15, dx=1.0, dt=0.5, wave_speed=1.0, damping=1.0)
        solver.set_barrier(7, 7, True)
        solver.inject_source(5, 7, 1.0)
        # Injecting on a barrier should have no effect
        solver.inject_source(7, 7, 5.0)
        self.assertEqual(solver.get_amplitude(7, 7), 0.0)

        for _ in range(4):
            solver.step()

        self.assertEqual(solver.time_step, 4)
        self.assertEqual(solver.get_amplitude(7, 7), 0.0)
        self.assertGreater(solver.total_energy(), 0.0)

        col = solver.get_intensity_column(6)
        self.assertEqual(len(col), 15)
        self.assertTrue(all(v >= 0.0 for v in col))

        solver.clear_barriers()
        solver.reset()
        self.assertEqual(solver.time_step, 0)
        self.assertEqual(solver.total_energy(), 0.0)

    def test_bounds_and_source_validation(self) -> None:
        solver = WaveSolver2D(10, 10)
        with self.assertRaises(IndexError):
            solver.set_barrier(10, 0)
        with self.assertRaises(IndexError):
            solver.inject_source(-1, 0, 1.0)
        with self.assertRaises(TypeError):
            solver.inject_source(5, 5, "amp")  # type: ignore
        with self.assertRaises(ValueError):
            solver.inject_source(5, 5, float("nan"))
        with self.assertRaises(IndexError):
            solver.get_intensity_column(10)


if __name__ == "__main__":
    unittest.main()