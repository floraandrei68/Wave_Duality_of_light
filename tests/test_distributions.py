"""Unit tests for the custom probability distributions module."""

import random
import unittest
from src.maths_framework.distributions import (
    compute_cdf,
    distribution_mean,
    distribution_variance,
    normalize_distribution,
    sample_index_from_cdf,
    sample_positions,
)


class TestDistributions(unittest.TestCase):
    """Test suite for normalization, CDF, sampling, and statistical moments."""

    def test_normalize_distribution(self) -> None:
        pmf = normalize_distribution([1.0, 2.0, 1.0])
        self.assertAlmostEqual(sum(pmf), 1.0, places=9)
        self.assertAlmostEqual(pmf[0], 0.25)
        self.assertAlmostEqual(pmf[1], 0.5)
        self.assertAlmostEqual(pmf[2], 0.25)

        # All-zero weights fall back to uniform distribution
        uniform = normalize_distribution([0.0, 0.0, 0.0, 0.0])
        self.assertEqual(uniform, [0.25, 0.25, 0.25, 0.25])

    def test_normalize_validation_errors(self) -> None:
        with self.assertRaises(TypeError):
            normalize_distribution("123")  # type: ignore
        with self.assertRaises(ValueError):
            normalize_distribution([])
        with self.assertRaises(TypeError):
            normalize_distribution([1.0, True])
        with self.assertRaises(ValueError):
            normalize_distribution([1.0, float("nan")])
        with self.assertRaises(ValueError):
            normalize_distribution([1.0, -0.1])

    def test_compute_cdf(self) -> None:
        cdf = compute_cdf([1.0, 2.0, 1.0])
        self.assertEqual(len(cdf), 3)
        self.assertAlmostEqual(cdf[0], 0.25)
        self.assertAlmostEqual(cdf[1], 0.75)
        self.assertEqual(cdf[2], 1.0)

    def test_sample_index_and_positions(self) -> None:
        rng = random.Random(42)
        weights = [0.0, 10.0, 0.0]
        cdf = compute_cdf(weights)
        self.assertEqual(sample_index_from_cdf(cdf, rng=rng), 1)

        samples = sample_positions(weights, count=15, rng=rng)
        self.assertEqual(len(samples), 15)
        self.assertTrue(all(idx == 1 for idx in samples))

        # Count == 0 returns empty list
        self.assertEqual(sample_positions(weights, count=0, rng=rng), [])

        # Check sampling without explicit rng
        idx = sample_index_from_cdf(cdf)
        self.assertEqual(idx, 1)

    def test_sample_validation_errors(self) -> None:
        with self.assertRaises(TypeError):
            sample_index_from_cdf("bad")  # type: ignore
        with self.assertRaises(ValueError):
            sample_index_from_cdf([])
        with self.assertRaises(TypeError):
            sample_positions([1.0, 2.0], count=True)  # type: ignore
        with self.assertRaises(ValueError):
            sample_positions([1.0, 2.0], count=-5)

    def test_moments(self) -> None:
        # Symmetric distribution centered at index 1
        weights = [1.0, 2.0, 1.0]
        self.assertAlmostEqual(distribution_mean(weights), 1.0, places=9)
        self.assertAlmostEqual(distribution_variance(weights), 0.5, places=9)


if __name__ == "__main__":
    unittest.main()