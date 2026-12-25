import os
import socket
from urllib.parse import urlsplit

import numpy as np
import pytest

from lab import algorithms, key_exchange, roulette


@pytest.mark.parametrize("name", algorithms.FUNCTIONS)
def test_one_query_tells_constant_from_balanced(name):
    f = algorithms.FUNCTIONS[name]
    constant = len({f(x) for x in range(8)}) == 1
    assert algorithms.deutsch_jozsa(f, 3) == pytest.approx(1 if constant else 0, abs=1e-9)
    assert algorithms.classical_queries(f, 3) <= 5


@pytest.mark.parametrize("solutions", [[5], [1, 3, 6]])
def test_grover_follows_the_rotation(solutions):
    for iterations in range(5):
        found = algorithms.grover(3, solutions, iterations)[solutions].sum()
        assert found == pytest.approx(algorithms.grover_theory(3, len(solutions), iterations), abs=1e-9)


def test_multiplication_is_reversible():
    matrix = algorithms.multiplication(7, 15)
    assert np.array_equal(matrix @ matrix.T, np.eye(16))


def test_shor_factors_15():
    distribution = algorithms.period_distribution(7, 15)
    peaks = np.flatnonzero(distribution > 0.01)
    assert (peaks / len(distribution)).tolist() == [0, 0.25, 0.5, 0.75]
    assert algorithms.read_period(int(peaks[1]), len(distribution), 7, 15) == 4
    assert algorithms.read_period(0, len(distribution), 7, 15) is None
    assert algorithms.factors(7, 15, 4) == (3, 5)


def test_factors_of_21_and_a_base_without_factors():
    assert algorithms.factors(2, 21, 6) == (7, 3)
    assert algorithms.factors(14, 15, 2) is None


def test_every_spin_exists_on_the_wheel():
    drawn = roulette.spins(3000, seed=1)
    assert len(drawn) == 3000 and set(drawn) == set(range(37))


@pytest.mark.parametrize("bet", roulette.BETS)
def test_the_spied_player_always_loses(bet):
    for number in range(37):
        changed = number ^ sum(1 << qubit for qubit in roulette.rig(number, bet))
        assert changed <= 36 and changed not in roulette.BETS[bet]


def test_the_circuit_applies_the_flips():
    assert roulette.rigged_spin(36, "even") not in roulette.BETS["even"]
    assert roulette.rigged_spin(4, "odd") == 4


def test_key_exchange_rejects_any_change():
    assert key_exchange.send(b"hello", key_exchange.honest)[0] == b"hello"
    for target in ("public key", "capsule", "message"):
        assert key_exchange.send(b"hello", key_exchange.flip_one_bit(target))[0] is None


def virtual_machine_is_running() -> bool:
    address = urlsplit(os.environ["QCS_SETTINGS_APPLICATIONS_QVM_URL"])
    with socket.socket() as connection:
        connection.settimeout(0.5)
        return connection.connect_ex((address.hostname, address.port)) == 0


@pytest.mark.skipif(not virtual_machine_is_running(), reason="needs the virtual machine")
def test_noise_and_control_flow():
    from pyquil import get_qc

    from lab import control_flow, noise

    one = get_qc("1q-qvm")
    for measured, theory in (noise.damping(one, 0.5, 4000), noise.depolarising(one, 10, 0.05, 4000)):
        assert measured == pytest.approx(theory, abs=0.04)
    ideal, noisy = (noise.bell(get_qc("2q-qvm"), on, 2000) for on in (False, True))
    assert ideal["01"] + ideal["10"] == 0 < noisy["01"] + noisy["10"]
    assert control_flow.teleport(get_qc("3q-qvm"), 1.0, 500) == 0
    probability, rounds = control_flow.fair_coin(one, 0.2, 4000)
    assert probability == pytest.approx(0.5, abs=0.04)
    assert rounds == pytest.approx(3.125, abs=0.25)
