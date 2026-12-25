"""Run every experiment, compare it with theory and draw the figures.

    python run.py            # the pyQuil part needs the virtual machine: docker compose up -d
    python run.py --no-qvm   # only the circuits in PennyLane and the key exchange
"""

from __future__ import annotations

import argparse
import json
from math import pi
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import chisquare

from lab import algorithms, key_exchange, roulette

HERE = Path(__file__).resolve().parent
BLUE, ORANGE, INK, MUTED = "#2a78d6", "#eb6834", "#1f2933", "#6b7280"
SEARCHES = {"one solution": [5], "three solutions": [1, 3, 6]}
NUMBERS = [(15, 7), (21, 2)]


def run_algorithms() -> dict:
    jozsa = {
        name: {"classical_queries": algorithms.classical_queries(f, 3), "p_all_zeros": round(algorithms.deutsch_jozsa(f, 3), 6)}
        for name, f in algorithms.FUNCTIONS.items()
    }
    search = {}
    for name, solutions in SEARCHES.items():
        curve = [float(algorithms.grover(3, solutions, k)[solutions].sum()) for k in range(7)]
        search[name] = {
            "solutions": solutions, "iterations": algorithms.grover_iterations(3, solutions),
            "success": np.round(curve, 6).tolist(),
            "theory": [round(algorithms.grover_theory(3, len(solutions), k), 6) for k in range(7)],
        }
    shor = {}
    for modulus, a in NUMBERS:
        distribution = algorithms.period_distribution(a, modulus)
        size = len(distribution)
        periods = [algorithms.read_period(m, size, a, modulus) for m in range(size)]
        period = min(p for p in periods if p)
        shor[str(modulus)] = {
            "a": a, "qubits": 3 * modulus.bit_length(), "period": period,
            "p_useful_reading": round(float(sum(p for p, r in zip(distribution, periods) if r == period)), 4),
            "factors": algorithms.factors(a, modulus, period),
        }
        shor[str(modulus)]["distribution"] = np.round(distribution, 6).tolist()
    return {"deutsch_jozsa": jozsa, "grover": search, "shor": shor}


def run_roulette(count: int = 20_000) -> dict:
    drawn = roulette.spins(count, seed=7)
    observed = np.bincount(drawn, minlength=37)
    red = roulette.BETS["red"]
    rigged = [roulette.rigged_spin(int(number), "red") if number in red else int(number) for number in drawn[:2_000]]
    return {
        "spins": count, "chi_square_p": round(float(chisquare(observed).pvalue), 3),
        "red_wins_fair": round(float(np.isin(drawn, list(red)).mean()), 4), "red_wins_expected": round(18 / 37, 4),
        "red_wins_rigged": round(float(np.isin(rigged, list(red)).mean()), 4),
    }


def run_key_exchange() -> dict:
    message = b"The meeting is at eight"
    results = {}
    for name in ("honest", "public key", "capsule", "message"):
        channel = key_exchange.honest if name == "honest" else key_exchange.flip_one_bit(name)
        received, sizes = key_exchange.send(message, channel)
        results[name] = "read" if received == message else "rejected" if received is None else "altered"
    return {"bytes": sizes, "bit_changed_in": results}


def run_qvm(shots: int = 10_000) -> dict:
    from pyquil import get_qc

    from lab import control_flow, noise

    one, two, three = (get_qc(f"{n}q-qvm") for n in (1, 2, 3))
    probability, rounds = control_flow.fair_coin(one, 0.2, shots)
    return {
        "shots": shots,
        "damping": [[g, *np.round(noise.damping(one, g, shots), 4).tolist()] for g in (0, 0.1, 0.2, 0.35, 0.5, 0.7, 0.9)],
        "depolarising": [[n, *np.round(noise.depolarising(one, n, 0.05, shots), 4).tolist()] for n in range(1, 21)],
        "bell_ideal": noise.bell(two, False, shots), "bell_noisy": noise.bell(two, True, shots),
        "teleport_errors": control_flow.teleport(three, pi / 3, shots),
        "fair_coin": {"bias": 0.2, "p_one": round(probability, 4), "rounds": round(rounds, 3), "rounds_expected": 3.125},
    }


def style(axis: plt.Axes, title: str, x: str, y: str) -> None:
    axis.set_title(title, loc="left", fontsize=10.5, color=INK, fontweight="bold")
    axis.set_xlabel(x, color=MUTED)
    axis.set_ylabel(y, color=MUTED)
    axis.spines[["top", "right"]].set_visible(False)
    axis.tick_params(colors=MUTED)


def draw_algorithms(results: dict, path: Path) -> None:
    figure, axes = plt.subplots(1, 3, figsize=(13, 3.9), layout="constrained")
    steps = np.linspace(0, 6, 200)
    for (name, search), colour in zip(results["grover"].items(), (BLUE, ORANGE)):
        theory = [algorithms.grover_theory(3, len(search["solutions"]), k) for k in steps]
        axes[0].plot(steps, theory, color=colour, lw=1.5, alpha=0.45)
        axes[0].plot(search["success"], "o", color=colour, ms=7, label=f"{name}, the rule stops at {search['iterations']}")
    style(axes[0], "Grover: more iterations are not better", "iterations", "probability of a solution")
    axes[0].set_ylim(0, 1.25)
    axes[0].legend(frameon=False, loc="upper right", fontsize=8.5)
    for axis, (modulus, shor) in zip(axes[1:], results["shor"].items()):
        distribution = np.array(shor["distribution"])
        axis.vlines(np.arange(len(distribution)) / len(distribution), 0, distribution, color=BLUE, lw=1.6)
        for k in range(shor["period"]):
            axis.axvline(k / shor["period"], color=ORANGE, lw=1, ls=":", zorder=0)
        style(axis, f"Shor, N = {modulus}: the period is {shor['period']}", "measured phase", "probability")
    figure.savefig(path, dpi=170)
    plt.close(figure)


def draw_noise(results: dict, path: Path) -> None:
    figure, axes = plt.subplots(1, 3, figsize=(13, 3.9), layout="constrained")
    for axis, key, title, x in (
        (axes[0], "damping", "Amplitude damping", "probability of losing the energy"),
        (axes[1], "depolarising", "Depolarising noise, p = 0.05", "number of gates"),
    ):
        table = np.array(results[key])
        axis.plot(table[:, 0], table[:, 2], color=ORANGE, lw=2, label="theory")
        axis.plot(table[:, 0], table[:, 1], "o", color=BLUE, ms=6, label="virtual machine")
        style(axis, title, x, "probability of reading 1")
        axis.set_ylim(0, None)
        axis.legend(frameon=False, fontsize=8.5)
    states = list(results["bell_ideal"])
    for offset, key, colour in ((-0.2, "bell_ideal", BLUE), (0.2, "bell_noisy", ORANGE)):
        bars = axes[2].bar(np.arange(4) + offset, results[key].values(), 0.37, color=colour, label=key.split("_")[1])
        axes[2].bar_label(bars, fmt=lambda v: f"{100 * v:.1f} %", fontsize=8, color=INK, padding=2)
    axes[2].set_xticks(range(4), states)
    style(axes[2], "Bell pair with and without decoherence", "reading of the two qubits", "frequency")
    axes[2].legend(frameon=False, loc="upper center", fontsize=8.5)
    figure.savefig(path, dpi=170)
    plt.close(figure)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--no-qvm", action="store_true")
    args = parser.parse_args()
    results, figures = HERE / "results", HERE / "figures"
    results.mkdir(exist_ok=True)
    figures.mkdir(exist_ok=True)

    summary = run_algorithms()
    draw_algorithms(summary, figures / "algorithms.png")
    for shor in summary["shor"].values():
        del shor["distribution"]
    summary |= {"roulette": run_roulette(), "key_exchange": run_key_exchange()}
    if not args.no_qvm:
        summary["virtual_machine"] = run_qvm()
        draw_noise(summary["virtual_machine"], figures / "noise.png")
        (results / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
