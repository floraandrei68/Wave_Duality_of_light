"""Custom complex number implementation built from scratch.

This module provides an immutable ComplexNumber class supporting standard
algebraic operations, polar conversions, complex exponentials, and phase
calculations required for quantum wave propagation in the double-slit simulation.
"""

from __future__ import annotations
import math
from typing import Union

Number = Union[int, float, "ComplexNumber"]


class ComplexNumber:
    """Represents a complex number z = real + imag * i.

    Attributes:
        real (float): The real component of the complex number.
        imag (float): The imaginary component of the complex number.
    """

    __slots__ = ("_real", "_imag")

    def __init__(self, real: float = 0.0, imag: float = 0.0) -> None:
        """Initializes a ComplexNumber instance.

        Args:
            real: The real part (int or float). Defaults to 0.0.
            imag: The imaginary part (int or float). Defaults to 0.0.

        Raises:
            TypeError: If real or imag is not an int or float (or is a bool).
            ValueError: If real or imag is NaN or infinite.
        """
        if isinstance(real, bool) or not isinstance(real, (int, float)):
            raise TypeError("Real part must be an int or float.")
        if isinstance(imag, bool) or not isinstance(imag, (int, float)):
            raise TypeError("Imaginary part must be an int or float.")
        if math.isnan(real) or math.isinf(real):
            raise ValueError("Real part must be finite.")
        if math.isnan(imag) or math.isinf(imag):
            raise ValueError("Imaginary part must be finite.")

        self._real: float = float(real)
        self._imag: float = float(imag)

    @property
    def real(self) -> float:
        """Returns the real part of the complex number."""
        return self._real

    @property
    def imag(self) -> float:
        """Returns the imaginary part of the complex number."""
        return self._imag

    @classmethod
    def from_polar(cls, magnitude: float, phase: float) -> ComplexNumber:
        """Creates a ComplexNumber from polar coordinates (r, theta).

        Args:
            magnitude: Non-negative radius r >= 0.
            phase: Angle theta in radians.

        Returns:
            ComplexNumber: z = r * (cos(theta) + i * sin(theta)).

        Raises:
            TypeError: If magnitude or phase is not numeric.
            ValueError: If magnitude is negative or inputs are non-finite.
        """
        if isinstance(magnitude, bool) or not isinstance(magnitude, (int, float)):
            raise TypeError("Magnitude must be an int or float.")
        if isinstance(phase, bool) or not isinstance(phase, (int, float)):
            raise TypeError("Phase must be an int or float.")
        if math.isnan(magnitude) or math.isinf(magnitude) or magnitude < 0:
            raise ValueError("Magnitude must be a non-negative finite number.")
        if math.isnan(phase) or math.isinf(phase):
            raise ValueError("Phase must be a finite number.")

        return cls(magnitude * math.cos(phase), magnitude * math.sin(phase))

    @classmethod
    def exp_i(cls, theta: float) -> ComplexNumber:
        """Computes Euler's formula e^(i * theta) = cos(theta) + i * sin(theta).

        Args:
            theta: Phase angle in radians.

        Returns:
            ComplexNumber: Unit-magnitude complex number at angle theta.
        """
        return cls.from_polar(1.0, theta)

    def magnitude_squared(self) -> float:
        """Returns |z|^2 = real^2 + imag^2 (probability density)."""
        return self._real * self._real + self._imag * self._imag

    def magnitude(self) -> float:
        """Returns the modulus |z| = sqrt(real^2 + imag^2)."""
        return math.hypot(self._real, self._imag)

    def phase(self) -> float:
        """Returns the principal argument arg(z) in [-pi, pi]."""
        return math.atan2(self._imag, self._real)

    def conjugate(self) -> ComplexNumber:
        """Returns the complex conjugate z* = real - imag * i."""
        return ComplexNumber(self._real, -self._imag)

    @staticmethod
    def _coerce(other: Number) -> ComplexNumber:
        """Converts an int, float, or ComplexNumber into a ComplexNumber."""
        if isinstance(other, ComplexNumber):
            return other
        if isinstance(other, (int, float)) and not isinstance(other, bool):
            return ComplexNumber(other, 0.0)
        raise TypeError(f"Unsupported operand type for ComplexNumber: {type(other).__name__}")

    def __add__(self, other: Number) -> ComplexNumber:
        """Adds two complex numbers or a scalar."""
        z = self._coerce(other)
        return ComplexNumber(self._real + z._real, self._imag + z._imag)

    def __radd__(self, other: Number) -> ComplexNumber:
        """Supports scalar + ComplexNumber."""
        return self.__add__(other)

    def __sub__(self, other: Number) -> ComplexNumber:
        """Subtracts a complex number or scalar from self."""
        z = self._coerce(other)
        return ComplexNumber(self._real - z._real, self._imag - z._imag)

    def __rsub__(self, other: Number) -> ComplexNumber:
        """Supports scalar - ComplexNumber."""
        z = self._coerce(other)
        return ComplexNumber(z._real - self._real, z._imag - self._imag)

    def __mul__(self, other: Number) -> ComplexNumber:
        """Multiplies two complex numbers or scales by a real number."""
        z = self._coerce(other)
        real = self._real * z._real - self._imag * z._imag
        imag = self._real * z._imag + self._imag * z._real
        return ComplexNumber(real, imag)

    def __rmul__(self, other: Number) -> ComplexNumber:
        """Supports scalar * ComplexNumber."""
        return self.__mul__(other)

    def __truediv__(self, other: Number) -> ComplexNumber:
        """Divides self by another complex number or non-zero scalar.

        Raises:
            ZeroDivisionError: If the divisor has zero magnitude.
        """
        z = self._coerce(other)
        denom = z.magnitude_squared()
        if denom == 0.0:
            raise ZeroDivisionError("Cannot divide by zero complex number.")
        real = (self._real * z._real + self._imag * z._imag) / denom
        imag = (self._imag * z._real - self._real * z._imag) / denom
        return ComplexNumber(real, imag)

    def __rtruediv__(self, other: Number) -> ComplexNumber:
        """Supports scalar / ComplexNumber."""
        z = self._coerce(other)
        return z.__truediv__(self)

    def __neg__(self) -> ComplexNumber:
        """Returns -z."""
        return ComplexNumber(-self._real, -self._imag)

    def __abs__(self) -> float:
        """Supports abs(z) returning |z|."""
        return self.magnitude()

    def is_close(self, other: ComplexNumber, tol: float = 1e-9) -> bool:
        """Checks approximate equality within tolerance tol."""
        if not isinstance(other, ComplexNumber):
            return False
        return (
            math.isclose(self._real, other._real, abs_tol=tol)
            and math.isclose(self._imag, other._imag, abs_tol=tol)
        )

    def __eq__(self, other: object) -> bool:
        """Checks exact equality with another ComplexNumber."""
        if not isinstance(other, ComplexNumber):
            return False
        return self._real == other._real and self._imag == other._imag

    def __repr__(self) -> str:
        """Returns an unambiguous string representation."""
        sign = "+" if self._imag >= 0 else "-"
        return f"ComplexNumber({self._real:.6g} {sign} {abs(self._imag):.6g}i)"