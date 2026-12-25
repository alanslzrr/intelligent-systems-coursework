"""A roulette driven by qubits, and a croupier who cheats after looking at one bet."""

from __future__ import annotations

from itertools import combinations

import numpy as np
import pennylane as qml

RED = frozenset({1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36})
BETS = {
    "red": RED,
    "black": frozenset(range(1, 37)) - RED,
    "even": frozenset(range(2, 37, 2)),
    "odd": frozenset(range(1, 37, 2)),
    "1 to 18": frozenset(range(1, 19)),
    "19 to 36": frozenset(range(19, 37)),
} | {str(number): frozenset({number}) for number in range(37)}
QUBITS = 6


def spins(count: int, seed: int | None = None) -> np.ndarray:
    """Six qubits in superposition give 0 to 63. What is above 36 is discarded, so every number weighs the same."""

    @qml.set_shots(2 * count + 100)
    @qml.qnode(qml.device("default.qubit", wires=QUBITS, seed=seed))
    def circuit():
        for wire in range(QUBITS):
            qml.Hadamard(wire)
        return qml.sample()

    values = np.empty(0, dtype=int)
    while len(values) < count:
        drawn = np.asarray(circuit()) @ (1 << np.arange(QUBITS))
        values = np.concatenate([values, drawn[drawn <= 36]])
    return values[:count]


def rig(number: int, bet: str) -> tuple[int, ...]:
    """The fewest qubits to flip so that the bet loses and the number still exists on the wheel."""
    for count in range(QUBITS + 1):
        for flipped in combinations(range(QUBITS), count):
            changed = number ^ sum(1 << qubit for qubit in flipped)
            if changed <= 36 and changed not in BETS[bet]:
                return flipped
    raise ValueError(f"no way to make {bet} lose")


@qml.qnode(qml.device("default.qubit", wires=QUBITS))
def _prepare_and_flip(number: int, flipped: tuple[int, ...]):
    for qubit in range(QUBITS):
        if number >> qubit & 1:
            qml.PauliX(qubit)
    for qubit in flipped:
        qml.PauliX(qubit)
    return qml.probs(wires=list(reversed(range(QUBITS))))


def rigged_spin(number: int, bet: str) -> int:
    return int(np.argmax(_prepare_and_flip(number, rig(number, bet))))
