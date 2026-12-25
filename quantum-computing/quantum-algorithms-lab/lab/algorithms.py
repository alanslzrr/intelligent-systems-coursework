"""Deutsch-Jozsa, Grover and the period finding of Shor, as circuits in PennyLane."""

from __future__ import annotations

from collections.abc import Callable, Iterable
from fractions import Fraction
from math import asin, gcd, pi, sin, sqrt

import numpy as np
import pennylane as qml

# Deutsch-Jozsa: is f constant, or 1 for exactly half of the inputs?

FUNCTIONS: dict[str, Callable[[int], int]] = {
    "always 0": lambda x: 0,
    "always 1": lambda x: 1,
    "lowest bit": lambda x: x & 1,
    "parity": lambda x: x.bit_count() & 1,
    "upper half": lambda x: x >> 2 & 1,
    "majority": lambda x: int(x.bit_count() >= 2),
}


def classical_queries(f: Callable[[int], int], n: int) -> int:
    """Questions needed to be certain: until two answers differ, or one more than half of the inputs."""
    first = f(0)
    for x in range(1, 2 ** (n - 1) + 1):
        if f(x) != first:
            return x + 1
    return 2 ** (n - 1) + 1


def deutsch_jozsa(f: Callable[[int], int], n: int) -> float:
    """Probability of reading all zeros after one query: 1 if f is constant and 0 if it is balanced."""

    @qml.qnode(qml.device("default.qubit", wires=n + 1))
    def circuit():
        qml.PauliX(n)
        hadamards(range(n + 1))
        for x in range(2**n):
            if f(x):
                qml.MultiControlledX(wires=list(range(n + 1)), control_values=bits(x, n))
        hadamards(range(n))
        return qml.probs(wires=range(n))

    return float(circuit()[0])


# Grover: find the marked items without looking at them one by one.


def grover_iterations(n: int, solutions: Iterable[int]) -> int:
    return round(pi / 4 * sqrt(2**n / len(list(solutions))))


def grover(n: int, solutions: list[int], iterations: int) -> np.ndarray:
    """Probability of each item after a number of iterations."""

    @qml.qnode(qml.device("default.qubit", wires=n))
    def circuit():
        hadamards(range(n))
        for _ in range(iterations):
            for item in solutions:
                qml.FlipSign(bits(item, n), wires=list(range(n)))
            qml.GroverOperator(wires=range(n))
        return qml.probs(wires=range(n))

    return np.asarray(circuit())


def grover_theory(n: int, count: int, iterations: int) -> float:
    """Each iteration rotates the state by the same angle, so too many iterations go past the solution."""
    return sin((2 * iterations + 1) * asin(sqrt(count / 2**n))) ** 2


# Shor: the factors of N come from the period of a^x mod N.


def period_distribution(a: int, modulus: int) -> np.ndarray:
    """Phase estimation over the multiplication by a. The peaks are at multiples of 1/period."""
    work = modulus.bit_length()
    counting = 2 * work
    qubits = range(counting + work)

    @qml.qnode(qml.device("lightning.qubit", wires=qubits))
    def circuit():
        qml.PauliX(counting + work - 1)
        hadamards(range(counting))
        for wire in range(counting):
            power = pow(a, 2 ** (counting - 1 - wire), modulus)
            qml.ControlledQubitUnitary(multiplication(power, modulus), wires=[wire, *qubits[counting:]])
        qml.adjoint(qml.QFT)(wires=range(counting))
        return qml.probs(wires=range(counting))

    return np.asarray(circuit())


def multiplication(factor: int, modulus: int) -> np.ndarray:
    """The permutation y -> factor * y mod N. The states from N on are left where they are."""
    size = 2 ** modulus.bit_length()
    matrix = np.zeros((size, size))
    for y in range(size):
        matrix[factor * y % modulus if y < modulus else y, y] = 1
    return matrix


def read_period(measured: int, size: int, a: int, modulus: int) -> int | None:
    """Continued fractions turn a measurement into a candidate, which is then checked.

    The candidate can be a divisor of the period, so its first multiples are tried too. A reading
    of 0 says nothing.
    """
    base = Fraction(measured, size).limit_denominator(modulus - 1).denominator
    if base == 1:
        return None
    return next((r for r in (base, 2 * base, 3 * base) if pow(a, r, modulus) == 1), None)


def factors(a: int, modulus: int, period: int) -> tuple[int, int] | None:
    half = pow(a, period // 2, modulus)
    if period % 2 or half == modulus - 1:
        return None
    return gcd(half - 1, modulus), gcd(half + 1, modulus)


def bits(value: int, n: int) -> list[int]:
    return [value >> i & 1 for i in reversed(range(n))]


def hadamards(wires: Iterable[int]) -> None:
    for wire in wires:
        qml.Hadamard(wire)
