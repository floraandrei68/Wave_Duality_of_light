"""Custom probability distribution and sampling module built from scratch.

Provides utilities to normalize raw wave intensity profiles (|psi|^2) into
discrete probability distributions, build cumulative distribution functions (CDF),
compute statistical moments, and draw stochastic particle impact positions via
inverse transform sampling.
"""

from __future__ import annotations
import math
import random
from typing import List, Optional, Sequence


def _validate_non_negative_weights(weights: Sequence[float]) -> List[float]:
    """Validates that weights form a non-empty sequence of finite non-negative numbers."""
    if not isinstance(weights, (list, tuple)):
        raise TypeError("Weights must be a list or tuple.")
    if len(weights) == 0:
        raise ValueError("Weights sequence cannot be empty.")

    validated: List[float] = []
    for w in weights:
        if isinstance(w, bool) or not isinstance(w, (int, float)):
            raise TypeError("All weights must be numeric (int or float).")
        if math.isnan(w) or math.isinf(w):
            raise ValueError("All weights must be finite.")
        if w < 0.0:
            raise ValueError("Weights must be non-negative.")
        validated.append(float(w))
    return validated


def normalize_distribution(weights: Sequence[float]) -> List[float]:
    """Normalizes a sequence of non-negative weights into probabilities summing to 1.

    If all weights are zero, returns a uniform distribution as a safe fallback
    to avoid division by zero during early simulation frames.

    Args:
        weights: Sequence of non-negative intensity values (e.g., |psi(y)|^2).

    Returns:
        List[float]: Discrete probability mass function summing to 1.0.
    """
    vals = _validate_non_negative_weights(weights)
    total = sum(vals)
    if total == 0.0:
        uniform = 1.0 / len(vals)
        return [uniform] * len(vals)
    return [v / total for v in vals]


def compute_cdf(probabilities: Sequence[float]) -> List[float]:
    """Computes the Cumulative Distribution Function (CDF) from weights or probabilities.

    Args:
        probabilities: Non-negative sequence representing a PMF or unnormalized weights.

    Returns:
        List[float]: Monotonically non-decreasing CDF ending at 1.0.
    """
    pmf = normalize_distribution(probabilities)
    cdf: List[float] = []
    running = 0.0
    for p in pmf:
        running += p
        cdf.append(running)
    cdf[-1] = 1.0  # Guarantee exact upper bound despite floating-point rounding
    return cdf


def sample_index_from_cdf(cdf: Sequence[float], rng: Optional[random.Random] = None) -> int:
    """Draws a discrete index from a precomputed CDF using binary search.

    Implements inverse transform sampling: draws u ~ U(0, 1) and finds the
    smallest index i such that CDF[i] >= u.

    Args:
        cdf: Non-empty monotonically non-decreasing CDF ending at 1.0.
        rng: Optional random.Random instance for reproducible sampling.

    Returns:
        int: Sampled index in [0, len(cdf) - 1].

    Raises:
        ValueError: If cdf is empty or contains invalid probability values.
        TypeError: If cdf is not a list or tuple.
    """
    if not isinstance(cdf, (list, tuple)):
        raise TypeError("CDF must be a list or tuple.")
    if len(cdf) == 0:
        raise ValueError("CDF cannot be empty.")

    generator = rng if rng is not None else random
    u = generator.random()

    lo = 0
    hi = len(cdf) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if cdf[mid] < u:
            lo = mid + 1
        else:
            hi = mid
    return lo


def sample_positions(
    weights: Sequence[float],
    count: int,
    rng: Optional[random.Random] = None,
) -> List[int]:
    """Draws multiple independent indices proportional to the given weights.

    Args:
        weights: Non-negative intensity weights.
        count: Number of samples to draw (must be >= 0).
        rng: Optional random.Random instance for deterministic tests.

    Returns:
        List[int]: List of sampled indices of length `count`.

    Raises:
        TypeError: If count is not an integer.
        ValueError: If count is negative.
    """
    if isinstance(count, bool) or not isinstance(count, int):
        raise TypeError("Sample count must be an integer.")
    if count < 0:
        raise ValueError("Sample count cannot be negative.")
    if count == 0:
        return []

    cdf = compute_cdf(weights)
    return [sample_index_from_cdf(cdf, rng=rng) for _ in range(count)]


def distribution_mean(weights: Sequence[float]) -> float:
    """Computes the expected index E[X] = sum(i * P(i)) of a discrete distribution."""
    pmf = normalize_distribution(weights)
    return sum(idx * p for idx, p in enumerate(pmf))


def distribution_variance(weights: Sequence[float]) -> float:
    """Computes the variance Var(X) = E[(X - mu)^2] of a discrete distribution."""
    pmf = normalize_distribution(weights)
    mu = sum(idx * p for idx, p in enumerate(pmf))
    return sum(((idx - mu) ** 2) * p for idx, p in enumerate(pmf))