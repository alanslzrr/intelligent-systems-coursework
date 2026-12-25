"""Equations of motion of an elevator, discovered from two phone recordings.

Each trip was recorded with a phone. The equations come from the barometer, and the
accelerometer only marks the start and the braking. SINDy looks for a sparse system dh/dt = f(h, v), dv/dt = g(h, v) that explains the height and the
velocity. Every candidate is integrated from its first measured state, and the simplest
one that stays close to the recording is kept.

    python elevator_sindy.py            # results/ and figures/
    python elevator_sindy.py --web DIR  # also exports trips and candidates for the live page
"""

from __future__ import annotations

import argparse
import json
import warnings
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pysindy as ps
from scipy.integrate import solve_ivp
from scipy.signal import savgol_filter

HERE = Path(__file__).resolve().parent
TRIPS = {"ascent": 1.0, "descent": -1.0}  # sign of the velocity

DEGREES = (2, 3)
THRESHOLDS = (0.005, 0.01, 0.02, 0.03, 0.05, 0.1, 0.2)
MAX_HEIGHT_ERROR = 0.10    # RMSE over the range of the signal
MAX_VELOCITY_ERROR = 0.15
MOVING_SPEED = 0.1         # m/s, start of the stretch that is modelled
STATE_LIMIT = 100.0        # a trajectory beyond this has diverged

PULSE_LEVEL = 0.12         # m/s2 over the bias, to find the start and the braking
PULSE_MIN_S = 0.35

BLUE, RUST, GREY, INK = "#257de0", "#d8590f", "#8b95a1", "#1f2933"


@dataclass
class Trip:
    name: str
    barometer: pd.DataFrame
    accelerometer: pd.DataFrame
    time: np.ndarray    # one-second grid shared by height and velocity
    state: np.ndarray   # columns h, v
    moving: slice       # from the first instant above MOVING_SPEED

    @property
    def displacement(self) -> float:
        height = self.barometer["altitude_m"]
        return float(height.iloc[-1] - height.iloc[0])


def load_trip(name: str) -> Trip:
    """Align height and velocity, which the app samples at different instants."""
    barometer = pd.read_csv(HERE / "data" / f"{name}_barometer.csv")
    accelerometer = pd.read_csv(HERE / "data" / f"{name}_accelerometer.csv")
    speed = barometer[["velocity_time_s", "velocity_m_s"]].dropna()
    end = min(barometer["time_s"].iloc[-1], speed["velocity_time_s"].iloc[-1])
    time = np.arange(0, np.floor(end) + 1)
    state = np.column_stack([
        np.interp(time, barometer["time_s"], barometer["altitude_m"]),
        np.interp(time, speed["velocity_time_s"], speed["velocity_m_s"]),
    ])
    first = int(np.flatnonzero(TRIPS[name] * state[:, 1] > MOVING_SPEED)[0])
    return Trip(name, barometer, accelerometer, time, state, slice(first, None))


def pulses(time: np.ndarray, active: np.ndarray) -> list[tuple[float, float]]:
    """Intervals in which the condition holds for at least PULSE_MIN_S."""
    edges = np.flatnonzero(np.diff(np.r_[0, active.astype(int), 0]))
    spans = [(float(time[a]), float(time[b - 1])) for a, b in zip(edges[::2], edges[1::2])]
    return [(a, b) for a, b in spans if b - a >= PULSE_MIN_S]


def motion_phases(trip: Trip) -> dict[str, tuple[float, float]]:
    """Start and braking pulses, found on the smoothed acceleration without its bias."""
    time = trip.accelerometer["time_s"].to_numpy()
    raw = trip.accelerometer["acceleration_m_s2"].to_numpy()
    bias = np.median(raw[(time >= 0.5) & (time <= 2.5)])
    signal = (savgol_filter(raw, 13, 2) - bias) * TRIPS[trip.name]
    start = pulses(time, signal > PULSE_LEVEL)[0]
    brake = next(p for p in pulses(time, -signal > PULSE_LEVEL) if p[0] >= start[1])
    return {"start": start, "brake": brake}


def simulate(coefficients: np.ndarray, powers: np.ndarray, initial: np.ndarray, time: np.ndarray) -> np.ndarray:
    """Integrate the polynomial system. The output is shorter than `time` if it diverges."""
    def derivative(_, x):
        return coefficients @ np.prod(x**powers, axis=1)

    def diverged(_, x):
        return STATE_LIMIT - np.abs(x).max()

    diverged.terminal = True
    solution = solve_ivp(derivative, (time[0], time[-1]), initial, t_eval=time, events=diverged,
                         rtol=1e-8, atol=1e-10, max_step=0.1)
    return solution.y.T


def equation(coefficients: np.ndarray, names: list[str]) -> str:
    text = ""
    for value, name in zip(coefficients, names):
        if value:
            sign = ("-" if value < 0 else "") if not text else (" - " if value < 0 else " + ")
            text += f"{sign}{abs(value):.4f}" + ("" if name == "1" else f" {name}")
    return text or "0"


def sweep(trip: Trip) -> list[dict]:
    """Fit SINDy for each degree and threshold, and score the integrated trajectory."""
    time, state = trip.time[trip.moving], trip.state[trip.moving]
    span = np.ptp(state, axis=0)
    candidates = []
    for degree in DEGREES:
        for threshold in THRESHOLDS:
            library = ps.PolynomialLibrary(degree=degree)
            model = ps.SINDy(
                differentiation_method=ps.FiniteDifference(order=2),
                feature_library=library,
                optimizer=ps.STLSQ(threshold=threshold, alpha=0.05, max_iter=100),
            )
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")  # few samples: some fits are rank deficient
                model.fit(state, t=1.0)
            coefficients = np.where(np.abs(model.coefficients()) > 1e-10, model.coefficients(), 0.0)
            powers = np.asarray(library.powers_)
            names = [name.replace(" ", "") for name in library.get_feature_names(["h", "v"])]
            path = simulate(coefficients, powers, state[0], time)
            stable = path.shape == state.shape
            rmse = np.sqrt(np.mean((path - state) ** 2, axis=0)) if stable else np.full(2, np.nan)
            relative = rmse / span
            candidates.append({
                "trip": trip.name, "degree": degree, "threshold": threshold,
                "terms": int(np.count_nonzero(coefficients)), "stable": stable,
                "rmse_h": float(rmse[0]), "rmse_v": float(rmse[1]),
                "nrmse_h": float(relative[0]), "nrmse_v": float(relative[1]),
                "eligible": bool(relative[0] <= MAX_HEIGHT_ERROR and relative[1] <= MAX_VELOCITY_ERROR),
                "dh_dt": equation(coefficients[0], names), "dv_dt": equation(coefficients[1], names),
                "coefficients": coefficients, "powers": powers, "path": path,
            })
    return candidates


def select(candidates: list[dict]) -> dict:
    """Fewest terms first. Accuracy only decides between models of the same size."""
    return min(
        (c for c in candidates if c["eligible"]),
        key=lambda c: (c["terms"], c["nrmse_h"] + c["nrmse_v"], c["degree"], c["threshold"]),
    )


def plot(trips: dict[str, Trip], chosen: dict[str, dict], phases: dict[str, dict], folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({
        "font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
        "grid.alpha": 0.18, "axes.edgecolor": INK, "legend.frameon": False, "savefig.dpi": 170,
    })
    figure, axes = plt.subplots(2, 2, figsize=(9, 5.4), sharex="col", layout="constrained")
    for column, (name, trip) in enumerate(trips.items()):
        time, state = trip.time[trip.moving], trip.state[trip.moving]
        for row, label in enumerate(["Height (m)", "Velocity (m/s)"]):
            axis = axes[row, column]
            axis.plot(time, state[:, row], "o", color=BLUE, ms=5, label="Measured")
            axis.plot(time, chosen[name]["path"][:, row], color=RUST, lw=1.8, label="Discovered equations")
            axis.set_ylabel(label)
        axes[0, column].set_title(name.capitalize())
        axes[1, column].set_xlabel("Time (s)")
    axes[0, 0].legend(loc="upper left")
    figure.savefig(folder / "discovered-dynamics.png")
    plt.close(figure)

    figure, axes = plt.subplots(2, 1, figsize=(9, 4.8), layout="constrained")
    for axis, (name, trip) in zip(axes, trips.items()):
        data = trip.accelerometer
        axis.plot(data["time_s"], data["acceleration_m_s2"], color=GREY, lw=0.8)
        for (start, end), colour, label in zip(phases[name].values(), (BLUE, RUST), ("Start", "Braking")):
            axis.axvspan(start, end, color=colour, alpha=0.16, lw=0, label=label)
        axis.set(title=name.capitalize(), ylabel="Acceleration (m/s²)")
    axes[0].legend(ncol=2)
    axes[1].set_xlabel("Time (s)")
    figure.savefig(folder / "acceleration-phases.png")
    plt.close(figure)


def export_web(trips: dict[str, Trip], candidates: dict[str, list[dict]], chosen: dict[str, dict], folder: Path) -> None:
    def rounded(values, digits=6):
        return np.round(np.asarray(values, dtype=float), digits).tolist()

    document = {
        name: {
            "time": trip.time.tolist(), "h": rounded(trip.state[:, 0]), "v": rounded(trip.state[:, 1]),
            "first": trip.moving.start,
            "selected": candidates[name].index(chosen[name]),
            "candidates": [
                {
                    **{k: c[k] for k in ("degree", "threshold", "terms", "stable", "eligible", "dh_dt", "dv_dt")},
                    "nrmse": rounded([c["nrmse_h"], c["nrmse_v"]]) if c["stable"] else None,
                    "coefficients": c["coefficients"].tolist(), "powers": c["powers"].tolist(),
                }
                for c in candidates[name]
            ],
        }
        for name, trip in trips.items()
    }
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "model.json").write_text(json.dumps(document, separators=(",", ":")) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--web", type=Path, help="folder that receives model.json for the live page")
    args = parser.parse_args()

    trips = {name: load_trip(name) for name in TRIPS}
    phases = {name: motion_phases(trip) for name, trip in trips.items()}
    candidates = {name: sweep(trip) for name, trip in trips.items()}
    chosen = {name: select(rows) for name, rows in candidates.items()}

    summary = {}
    for name, trip in trips.items():
        model = chosen[name]
        early = simulate(model["coefficients"], model["powers"], trip.state[0], trip.time)
        complete = early.shape == trip.state.shape
        summary[name] = {
            **{k: model[k] for k in ("degree", "threshold", "terms", "dh_dt", "dv_dt", "rmse_h", "rmse_v", "nrmse_h", "nrmse_v")},
            "points": len(trip.time[trip.moving]),
            "stable_candidates": sum(c["stable"] for c in candidates[name]),
            "eligible_candidates": sum(c["eligible"] for c in candidates[name]),
            "displacement_m": trip.displacement,
            "peak_speed_m_s": float(trip.barometer["velocity_m_s"].abs().max()),
            "motion_s": phases[name]["brake"][1] - phases[name]["start"][0],
            "rmse_h_from_first_sample": float(np.sqrt(np.mean((early - trip.state)[:, 0] ** 2))) if complete else None,
        }

    results = HERE / "results"
    results.mkdir(exist_ok=True)
    (results / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    table = pd.DataFrame([row for rows in candidates.values() for row in rows])
    table = table.drop(columns=["coefficients", "powers", "path"])
    table["selected"] = [any(row is c for c in chosen.values()) for rows in candidates.values() for row in rows]
    table.to_csv(results / "candidates.csv", index=False, float_format="%.6g")
    plot(trips, chosen, phases, HERE / "figures")
    if args.web:
        export_web(trips, candidates, chosen, args.web)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
