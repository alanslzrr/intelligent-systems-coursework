"""Programs that decide while they run, with the classical control of Quil."""

from __future__ import annotations

from math import asin, sqrt

from pyquil import Program
from pyquil.api import QuantumComputer
from pyquil.gates import ADD, CNOT, MEASURE, MOVE, NOT, RESET, RX, XOR, H, I, X, Z


def teleport(qc: QuantumComputer, angle: float, shots: int) -> float:
    """Move the state RX(angle)|0> from qubit 0 to qubit 2, and undo it there.

    Returns how often the last qubit is not 0. It never happens if the state arrived intact.
    """
    program = Program()
    ro = program.declare("ro", "BIT", 3)
    program += [RX(angle, 0), H(1), CNOT(1, 2)]
    program += [CNOT(0, 1), H(0), MEASURE(0, ro[0]), MEASURE(1, ro[1])]
    program.if_then(ro[1], Program(X(2)), Program(I(2)))
    program.if_then(ro[0], Program(Z(2)), Program(I(2)))
    program += [RX(-angle, 2), MEASURE(2, ro[2])]
    program.wrap_in_numshots_loop(shots)
    program.resolve_placeholders()
    return float(qc.run(program).get_register_map()["ro"][:, 2].mean())


def fair_coin(qc: QuantumComputer, p: float, shots: int) -> tuple[float, float]:
    """Von Neumann extractor: a fair bit from a biased qubit, repeating while two readings are equal.

    Returns the frequency of 1 and the mean number of rounds, expected to be 1 / (2p(1 - p)).
    """
    angle = 2 * asin(sqrt(p))
    program = Program()
    ro = program.declare("ro", "BIT", 3)
    rounds = program.declare("rounds", "INTEGER", 1)
    program += [MOVE(rounds[0], 0), MOVE(ro[2], 1)]
    body = Program(ADD(rounds[0], 1))
    for reading in (ro[0], ro[1]):
        body += [RESET(0), RX(angle, 0), MEASURE(0, reading)]
    body += [MOVE(ro[2], ro[0]), XOR(ro[2], ro[1]), NOT(ro[2])]
    program.while_do(ro[2], body)
    program.wrap_in_numshots_loop(shots)
    program.resolve_placeholders()
    memory = qc.run(program).get_register_map()
    return float(memory["ro"][:, 0].mean()), float(memory["rounds"].mean())
