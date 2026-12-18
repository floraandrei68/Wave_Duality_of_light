"""Custom linear algebra module built from scratch.

Provides lightweight 1D vector operations, 2D matrix operations, and a
tridiagonal matrix solver (Thomas algorithm) used by the PDE wave solver
in the double-slit simulation.
"""

from __future__ import annotations
import math
from typing import List, Sequence


def _validate_real_number(value: float, name: str = "value") -> float:
    """Validates that a value is a finite int or float (not bool)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be an int or float.")
    if math.isnan(value) or math.isinf(value):
        raise ValueError(f"{name} must be finite.")
    return float(value)


class Vector:
    """Represents a 1D mathematical vector of finite real numbers."""

    def __init__(self, data: Sequence[float]) -> None:
        """Initializes a Vector from a non-empty sequence of numbers.

        Args:
            data: Sequence of int or float values.

        Raises:
            ValueError: If data is empty or contains non-finite values.
            TypeError: If data is not a sequence or contains non-numeric items.
        """
        if not isinstance(data, (list, tuple)):
            raise TypeError("Vector data must be a list or tuple.")
        if len(data) == 0:
            raise ValueError("Vector cannot be empty.")
        self._data: List[float] = [_validate_real_number(x, "element") for x in data]

    @property
    def data(self) -> List[float]:
        """Returns a shallow copy of the underlying elements."""
        return list(self._data)

    def __len__(self) -> int:
        """Returns the dimension of the vector."""
        return len(self._data)

    def __getitem__(self, index: int) -> float:
        """Returns the element at the given index."""
        return self._data[index]

    def __setitem__(self, index: int, value: float) -> None:
        """Sets the element at the given index after validation."""
        self._data[index] = _validate_real_number(value, "element")

    def norm(self) -> float:
        """Returns the Euclidean (L2) norm of the vector."""
        return math.sqrt(sum(x * x for x in self._data))

    def dot(self, other: Vector) -> float:
        """Computes the dot product with another vector of the same length."""
        if not isinstance(other, Vector):
            raise TypeError("Operand must be a Vector.")
        if len(self) != len(other):
            raise ValueError("Vectors must have the same length for dot product.")
        return sum(a * b for a, b in zip(self._data, other._data))

    def scale(self, scalar: float) -> Vector:
        """Returns a new Vector scaled by a real scalar."""
        s = _validate_real_number(scalar, "scalar")
        return Vector([x * s for x in self._data])

    def __add__(self, other: Vector) -> Vector:
        """Element-wise addition of two vectors."""
        if not isinstance(other, Vector):
            raise TypeError("Operand must be a Vector.")
        if len(self) != len(other):
            raise ValueError("Vectors must have the same length for addition.")
        return Vector([a + b for a, b in zip(self._data, other._data)])

    def __sub__(self, other: Vector) -> Vector:
        """Element-wise subtraction of two vectors."""
        if not isinstance(other, Vector):
            raise TypeError("Operand must be a Vector.")
        if len(self) != len(other):
            raise ValueError("Vectors must have the same length for subtraction.")
        return Vector([a - b for a, b in zip(self._data, other._data)])

    def __eq__(self, other: object) -> bool:
        """Checks exact equality with another Vector."""
        if not isinstance(other, Vector):
            return False
        return self._data == other._data

    def __repr__(self) -> str:
        """Returns a readable string representation."""
        return f"Vector({self._data})"


class Matrix:
    """Represents a 2D dense matrix of finite real numbers."""

    def __init__(self, rows: Sequence[Sequence[float]]) -> None:
        """Initializes a Matrix from a rectangular sequence of sequences.

        Raises:
            TypeError: If rows or elements have invalid types.
            ValueError: If rows is empty, ragged, or contains non-finite numbers.
        """
        if not isinstance(rows, (list, tuple)) or len(rows) == 0:
            raise ValueError("Matrix must be a non-empty list or tuple of rows.")

        parsed: List[List[float]] = []
        expected_cols: int | None = None

        for row in rows:
            if not isinstance(row, (list, tuple)) or len(row) == 0:
                raise ValueError("Each row must be a non-empty list or tuple.")
            if expected_cols is None:
                expected_cols = len(row)
            elif len(row) != expected_cols:
                raise ValueError("All rows in a matrix must have the same length.")
            parsed.append([_validate_real_number(x, "matrix element") for x in row])

        self._rows: List[List[float]] = parsed
        self._num_rows: int = len(parsed)
        self._num_cols: int = expected_cols  # type: ignore[assignment]

    @property
    def shape(self) -> tuple[int, int]:
        """Returns (num_rows, num_cols)."""
        return (self._num_rows, self._num_cols)

    @classmethod
    def zeros(cls, rows: int, cols: int) -> Matrix:
        """Creates a rows x cols zero matrix."""
        if isinstance(rows, bool) or isinstance(cols, bool) or not isinstance(rows, int) or not isinstance(cols, int):
            raise TypeError("Dimensions must be integers.")
        if rows <= 0 or cols <= 0:
            raise ValueError("Matrix dimensions must be positive.")
        return cls([[0.0] * cols for _ in range(rows)])

    @classmethod
    def identity(cls, size: int) -> Matrix:
        """Creates a size x size identity matrix."""
        m = cls.zeros(size, size)
        for i in range(size):
            m._rows[i][i] = 1.0
        return m

    def get(self, r: int, c: int) -> float:
        """Returns the element at row r, column c."""
        return self._rows[r][c]

    def set(self, r: int, c: int, value: float) -> None:
        """Sets the element at row r, column c after validation."""
        self._rows[r][c] = _validate_real_number(value, "matrix element")

    def transpose(self) -> Matrix:
        """Returns the transposed matrix."""
        return Matrix([[self._rows[r][c] for r in range(self._num_rows)] for c in range(self._num_cols)])

    def multiply(self, other: Matrix) -> Matrix:
        """Performs standard matrix multiplication (self * other)."""
        if not isinstance(other, Matrix):
            raise TypeError("Operand must be a Matrix.")
        if self._num_cols != other._num_rows:
            raise ValueError(
                f"Incompatible shapes for multiplication: {self.shape} and {other.shape}."
            )
        result = [
            [
                sum(self._rows[r][k] * other._rows[k][c] for k in range(self._num_cols))
                for c in range(other._num_cols)
            ]
            for r in range(self._num_rows)
        ]
        return Matrix(result)

    def multiply_vector(self, vec: Vector) -> Vector:
        """Multiplies this matrix by a column Vector."""
        if not isinstance(vec, Vector):
            raise TypeError("Operand must be a Vector.")
        if self._num_cols != len(vec):
            raise ValueError("Matrix columns must match vector length.")
        return Vector([sum(row[c] * vec[c] for c in range(self._num_cols)) for row in self._rows])

    def __eq__(self, other: object) -> bool:
        """Checks exact equality with another Matrix."""
        if not isinstance(other, Matrix):
            return False
        return self._rows == other._rows

    def __repr__(self) -> str:
        """Returns a readable string representation."""
        return f"Matrix({self._rows})"


def solve_tridiagonal(
    lower: Sequence[float],
    diag: Sequence[float],
    upper: Sequence[float],
    rhs: Sequence[float],
) -> List[float]:
    """Solves a tridiagonal linear system Ax = d using the Thomas algorithm.

    Args:
        lower: Sub-diagonal elements of length n - 1.
        diag: Main diagonal elements of length n.
        upper: Super-diagonal elements of length n - 1.
        rhs: Right-hand side vector d of length n.

    Returns:
        List[float]: Solution vector x of length n.

    Raises:
        ValueError: If input lengths are inconsistent or matrix is singular.
    """
    n = len(diag)
    if n == 0:
        raise ValueError("System cannot be empty.")
    if len(rhs) != n or len(lower) != n - 1 or len(upper) != n - 1:
        raise ValueError("Invalid diagonal lengths for tridiagonal system.")

    c_prime = [0.0] * (n - 1)
    d_prime = [0.0] * n

    denom = diag[0]
    if abs(denom) < 1e-15:
        raise ValueError("Singular matrix encountered in Thomas algorithm.")

    if n > 1:
        c_prime[0] = upper[0] / denom
    d_prime[0] = rhs[0] / denom

    for i in range(1, n):
        a_i = lower[i - 1]
        b_i = diag[i]
        denom = b_i - a_i * c_prime[i - 1]
        if abs(denom) < 1e-15:
            raise ValueError("Singular matrix encountered in Thomas algorithm.")
        if i < n - 1:
            c_prime[i] = upper[i] / denom
        d_prime[i] = (rhs[i] - a_i * d_prime[i - 1]) / denom

    x = [0.0] * n
    x[n - 1] = d_prime[n - 1]
    for i in range(n - 2, -1, -1):
        x[i] = d_prime[i] - c_prime[i] * x[i + 1]

    return x