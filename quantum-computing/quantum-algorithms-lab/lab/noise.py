"""Three noise models on the Quantum Virtual Machine. Damping and depolarising have a formula;
decoherence is compared with the noiseless pair."""

from __future__ import annotations

from math import pi

import numpy as np
from pyquil import Program
from pyquil.api import QuantumComputer
from pyquil.gates import CZ, MEASURE, RX, RZ, I, X
from pyquil.noise import add_decoherence_noise, damping_kraus_map, pauli_kraus_map

READ_0, READ_1 = 0.95, 0.90  # probability of reading correctly a 0 and a 1


def run(qc: QuantumComputer, program: Program, shots: int) -> np.ndarray:
    return qc.run(program.wrap_in_numshots_loop(shots)).get_register_map()["ro"]


def damping(qc: QuantumComputer, gamma: float, shots: int) -> tuple[float, float]:
    """A |1> that loses its energy with probability gamma, read by an imperfect detector."""
    program = Program()
    ro = program.declare("ro", "BIT", 1)
    program.define_noisy_gate("I", [0], damping_kraus_map(p=gamma))
    program.define_noisy_readout(0, p00=READ_0, p11=READ_1)
    program += [X(0), I(0), MEASURE(0, ro[0])]
    return float(run(qc, program, shots).mean()), (1 - gamma) * READ_1 + gamma * (1 - READ_0)


def depolarising(qc: QuantumComputer, gates: int, p: float, shots: int) -> tuple[float, float]:
    """A |0> that goes through several gates, each one with a random Pauli error."""
    program = Program()
    ro = program.declare("ro", "BIT", 1)
    program.define_noisy_gate("I", [0], pauli_kraus_map([1 - p, p / 3, p / 3, p / 3]))
    program += [I(0)] * gates + [MEASURE(0, ro[0])]
    return float(run(qc, program, shots).mean()), (1 - (1 - 4 * p / 3) ** gates) / 2


def bell(qc: QuantumComputer, noisy: bool, shots: int) -> dict[str, float]:
    """Two entangled qubits always agree. Decoherence breaks that agreement.

    The noise belongs to the gates that the hardware really has, so H and CNOT are written with them.
    """
    program = Program()
    ro = program.declare("ro", "BIT", 2)
    program += [*hadamard(0), *hadamard(1), CZ(0, 1), *hadamard(1), MEASURE(0, ro[0]), MEASURE(1, ro[1])]
    if noisy:
        program = add_decoherence_noise(program)
    results = run(qc, program, shots)
    return {f"{a}{b}": float(((results[:, 0] == a) & (results[:, 1] == b)).mean()) for a in (0, 1) for b in (0, 1)}


def hadamard(qubit: int) -> list:
    return [RZ(pi / 2, qubit), RX(pi / 2, qubit), RZ(pi / 2, qubit)]
