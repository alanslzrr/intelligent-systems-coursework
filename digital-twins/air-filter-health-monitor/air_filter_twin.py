"""Digital twin of an engine air filter, built from one OBD-II trip.

A mixture of Gaussian processes learns how much air the engine takes in when the
filter is clean. The gap between that expected flow and the measured flow is the
clogging index, and a sustained index above 20 % raises the maintenance alarm.

The recording has no label for a dirty filter, so clogging is imposed on the second
half of the trip: the reported flow falls by a known fraction and gains 2 % noise.
The imposed fraction is the reference used to measure the error of the index.

    python air_filter_twin.py            # results/ and figures/
    python air_filter_twin.py --web DIR  # also exports the fitted model for the live page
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
from sklearn.exceptions import ConvergenceWarning
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, ConstantKernel, WhiteKernel
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.preprocessing import StandardScaler

HERE = Path(__file__).resolve().parent
TRIP = HERE / "data" / "trip_s11.csv"

SEED = 42
INPUTS = ["rpm", "load", "map", "iat"]
GATE_INPUTS = ["speed", "load"]
REGIMES = ["Urban", "Road", "High load"]

TRAIN_END = 0.40        # share of the trip used to fit the clean-filter model
CLEAN_END = 0.50        # up to here the filter is clean; clogging starts afterwards
MAX_CLOGGING = 0.25     # imposed clogging at the end of the trip
SENSOR_NOISE = 0.02     # relative noise of the mass air flow sensor
WINDOW_S = 300          # causal window of the clogging index
ALARM_LEVEL = 0.20      # replace the filter below 80 % flow efficiency
ALARM_HOLD_S = 60       # the level must hold for one minute

COLUMNS = {
    "ENGINE_RPM": "rpm",
    "ENGINE_LOAD": "load",
    "INTAKE_MANIFOLD_PRESSURE": "map",
    "AIR_INTAKE_TEMP": "iat",
    "SPEED": "speed",
    "MAF": "maf",
}
VALID_RANGE = {
    "rpm": (600, 7000),
    "load": (1e-6, 100),
    "map": (10, 120),
    "iat": (-30, 80),
    "speed": (0, 200),
    "maf": (1e-6, 250),
}

BLUE, RUST, PURPLE, GREY, INK = "#315F9B", "#B4532A", "#6B4C9A", "#8B95A1", "#1F2933"


def parse_number(column: pd.Series) -> pd.Series:
    """Extract the number from OBD text such as '24,77g/s' or '79,20%'."""
    text = column.astype("string").str.replace(",", ".", regex=False)
    return pd.to_numeric(text.str.extract(r"([-+]?\d+(?:\.\d+)?)", expand=False), errors="coerce")


def load_trip(path: Path = TRIP) -> pd.DataFrame:
    """Parse the trip, drop incomplete or impossible rows and order it by engine run time."""
    raw = pd.read_csv(path, dtype=str)
    trip = pd.DataFrame({name: parse_number(raw[source]) for source, name in COLUMNS.items()})
    trip["runtime"] = pd.to_timedelta(raw["ENGINE_RUNTIME"], errors="coerce").dt.total_seconds()
    trip = trip.dropna()
    for name, (low, high) in VALID_RANGE.items():
        trip = trip[trip[name].between(low, high)]
    trip = trip.drop_duplicates("runtime").sort_values("runtime").reset_index(drop=True)
    trip["t"] = trip["runtime"] - trip["runtime"].iloc[0]
    # High load wins over speed: a loaded engine at 30 km/h does not behave like a cruising one.
    high_load = (trip["speed"] >= 90) | (trip["load"] > 70)
    trip["regime"] = np.select([high_load, trip["speed"] < 40], [2, 0], default=1)
    return trip


def impose_clogging(trip: pd.DataFrame) -> pd.DataFrame:
    """Split the trip into phases and lower the reported flow during the test phase."""
    trip = trip.copy()
    end = trip["t"].max()
    trip["phase"] = np.select(
        [trip["t"] <= TRAIN_END * end, trip["t"] <= CLEAN_END * end], ["train", "clean"], default="test"
    )
    progress = np.clip((trip["t"] - CLEAN_END * end) / (end - CLEAN_END * end), 0, 1)
    trip["clogging"] = MAX_CLOGGING * progress
    noise = np.random.default_rng(SEED).normal(0, SENSOR_NOISE * trip["maf"].to_numpy())
    trip["maf_observed"] = trip["maf"] * (1 - trip["clogging"]) + noise
    return trip


def make_kernel(length_scale: float | None = None):
    """One length scale per input plus white noise; a fixed scale is used for the comparison."""
    if length_scale is None:
        rbf = RBF(np.ones(len(INPUTS)), (0.05, 80))
    else:
        rbf = RBF(np.full(len(INPUTS), length_scale), "fixed")
    return ConstantKernel(1.0, (1e-2, 1e3)) * rbf + WhiteKernel(0.05, (1e-5, 1.0))


def fit_gp(x: np.ndarray, y: np.ndarray, length_scale: float | None = None) -> GaussianProcessRegressor:
    model = GaussianProcessRegressor(
        make_kernel(length_scale), alpha=1e-6, n_restarts_optimizer=2, random_state=SEED
    )
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConvergenceWarning)
        return model.fit(x, y)


@dataclass
class AirFlowTwin:
    """Expected air flow of the engine with a clean filter: gate, experts and scalers."""

    experts: list[GaussianProcessRegressor]
    gate: LogisticRegression
    x_scaler: StandardScaler
    y_scaler: StandardScaler

    @classmethod
    def fit(cls, train: pd.DataFrame, length_scale: float | None = None) -> "AirFlowTwin":
        x_scaler = StandardScaler().fit(train[INPUTS].to_numpy())
        y_scaler = StandardScaler().fit(train[["maf"]].to_numpy())
        x = x_scaler.transform(train[INPUTS].to_numpy())
        y = y_scaler.transform(train[["maf"]].to_numpy()).ravel()
        regime = train["regime"].to_numpy()
        gate = LogisticRegression(C=3.0, max_iter=2000, random_state=SEED)
        gate.fit(train[GATE_INPUTS].to_numpy(), regime)
        experts = [fit_gp(x[regime == k], y[regime == k], length_scale) for k in range(len(REGIMES))]
        return cls(experts, gate, x_scaler, y_scaler)

    def predict(self, data: pd.DataFrame) -> dict[str, np.ndarray]:
        """Mixture mean and deviation. The variance includes the disagreement between experts."""
        x = self.x_scaler.transform(data[INPUTS].to_numpy())
        weights = self.gate.predict_proba(data[GATE_INPUTS].to_numpy())
        outputs = [expert.predict(x, return_std=True) for expert in self.experts]
        scale, centre = self.y_scaler.scale_[0], self.y_scaler.mean_[0]
        means = np.column_stack([mean * scale + centre for mean, _ in outputs])
        sigmas = np.column_stack([sigma * scale for _, sigma in outputs])
        mean = (weights * means).sum(axis=1)
        variance = (weights * (sigmas**2 + means**2)).sum(axis=1) - mean**2
        return {
            "mean": mean,
            "sigma": np.sqrt(np.maximum(variance, 0)),
            "expert_means": means,
            "weights": weights,
        }


def clogging_index(trip: pd.DataFrame) -> pd.DataFrame:
    """Clogging over the last five minutes, d = 1 - measured flow / expected flow."""
    t = trip["t"].to_numpy()
    rows = []
    for j, now in enumerate(t):
        window = trip.iloc[np.searchsorted(t, now - WINDOW_S, side="right") : j + 1]
        expected = window["expected"].sum()
        if len(window) < 10 or expected <= 0:
            rows.append((np.nan, np.nan, np.nan))
            continue
        measured = window["maf_observed"].sum()
        # Sensor noise is independent between readings. The model error is not, so it is added
        # in full: the band must not shrink just because the window holds many samples.
        sensor = np.sqrt(((SENSOR_NOISE * window["expected"].clip(lower=0)) ** 2).sum())
        sigma = np.hypot(sensor / expected, measured * window["sigma"].sum() / expected**2)
        reference = np.average(window["clogging"], weights=window["maf"])
        rows.append((1 - measured / expected, reference, sigma))
    return pd.DataFrame(rows, columns=["index", "index_reference", "index_sigma"], index=trip.index)


def first_alarm(active: np.ndarray, t: np.ndarray, start: float) -> float | None:
    """First instant at which the condition has held for one minute after `start`."""
    since = None
    for on, now in zip(active, t):
        if now < start or not on:
            since = None
            continue
        since = now if since is None else since
        if now - since >= ALARM_HOLD_S:
            return float(now)
    return None


def errors(actual: pd.Series, predicted: np.ndarray) -> dict[str, float]:
    return {
        "mae": float(mean_absolute_error(actual, predicted)),
        "rmse": float(root_mean_squared_error(actual, predicted)),
        "r2": float(r2_score(actual, predicted)),
    }


def analyse() -> tuple[pd.DataFrame, AirFlowTwin, dict]:
    trip = impose_clogging(load_trip())
    train, clean = trip[trip["phase"] == "train"], trip[trip["phase"] == "clean"]
    twin = AirFlowTwin.fit(train)
    prediction = twin.predict(trip)
    trip["expected"], trip["sigma"] = prediction["mean"], prediction["sigma"]
    for k in range(len(REGIMES)):
        trip[f"expert_{k}"] = prediction["expert_means"][:, k]
        trip[f"weight_{k}"] = prediction["weights"][:, k]
    trip = trip.join(clogging_index(trip))

    single = fit_gp(
        twin.x_scaler.transform(train[INPUTS].to_numpy()),
        twin.y_scaler.transform(train[["maf"]].to_numpy()).ravel(),
    )
    single_mean = single.predict(twin.x_scaler.transform(clean[INPUTS].to_numpy()))
    single_flow = twin.y_scaler.inverse_transform(single_mean.reshape(-1, 1)).ravel()
    validation = {"mixture": errors(clean["maf"], trip.loc[clean.index, "expected"])}
    validation["single_gp"] = errors(clean["maf"], single_flow)
    for scale in (0.08, 40.0):
        fixed = AirFlowTwin.fit(train, scale).predict(clean)["mean"]
        validation[f"mixture_length_{scale:g}"] = errors(clean["maf"], fixed)

    t = trip["t"].to_numpy()
    start = CLEAN_END * t.max()
    test = trip[(trip["phase"] == "test") & trip["index"].notna()]
    crossing = float(t[np.argmax(trip["clogging"].to_numpy() > ALARM_LEVEL)])
    alarm = first_alarm(trip["index"].to_numpy() > ALARM_LEVEL, t, start)
    gate_hits = prediction["weights"][clean.index].argmax(axis=1) == clean["regime"]
    summary = {
        "samples": {phase: int(n) for phase, n in trip["phase"].value_counts().items()},
        "duration_s": float(t.max()),
        "validation": validation,
        "gate_accuracy_clean": float(gate_hits.mean()),
        "experts": [
            {
                "regime": name,
                "samples": int((train["regime"] == k).sum()),
                "length_scales": dict(zip(INPUTS, map(float, twin.experts[k].kernel_.k1.k2.length_scale))),
            }
            for k, name in enumerate(REGIMES)
        ],
        "index_mae_points": float(100 * (test["index"] - test["clogging"]).abs().mean()),
        "index_mae_same_window_points": float(100 * (test["index"] - test["index_reference"]).abs().mean()),
        "true_crossing_s": crossing,
        "alarm_s": alarm,
        "alarm_delay_s": None if alarm is None else alarm - crossing,
        "final_efficiency_percent": float(100 * (1 - trip["index"].iloc[-1])),
    }
    return trip, twin, summary


def plot(trip: pd.DataFrame, summary: dict, folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({
        "font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
        "grid.alpha": 0.18, "axes.edgecolor": INK, "legend.frameon": False, "savefig.dpi": 170,
    })
    minutes, start = trip["t"] / 60, CLEAN_END * trip["t"].max() / 60

    figure, axes = plt.subplots(2, 1, figsize=(8.6, 5.6), sharex=True, layout="constrained")
    axes[0].plot(minutes, trip["maf_observed"], color=GREY, lw=0.9, label="Measured flow")
    axes[0].plot(minutes, trip["expected"], color=BLUE, lw=1.2, label="Expected flow, clean filter")
    axes[0].fill_between(minutes, trip["expected"] - 2 * trip["sigma"], trip["expected"] + 2 * trip["sigma"],
                         color=BLUE, alpha=0.16, lw=0, label="±2σ")
    axes[0].set_ylabel("Mass air flow (g/s)")
    axes[1].stackplot(minutes, *(trip[f"weight_{k}"] for k in range(3)), colors=[BLUE, RUST, PURPLE],
                      labels=REGIMES, alpha=0.9)
    axes[1].set(ylim=(0, 1), ylabel="Weight of each expert", xlabel="Minutes since the start of the trip")
    for axis in axes:
        axis.axvline(start, color=INK, ls=":", lw=1.1)
        axis.legend(ncol=3, fontsize=8.5, loc="lower center", bbox_to_anchor=(0.5, 1.0))
    figure.savefig(folder / "expected-flow.png")
    plt.close(figure)

    figure, axis = plt.subplots(figsize=(8.6, 3.9), layout="constrained")
    efficiency, band = 100 * (1 - trip["index"]), 200 * trip["index_sigma"]
    axis.fill_between(minutes, efficiency - band, efficiency + band, color=BLUE, alpha=0.15, lw=0, label="±2σ")
    axis.plot(minutes, efficiency, color=BLUE, lw=1.8, label="Efficiency estimated by the twin")
    axis.plot(minutes, 100 * (1 - trip["clogging"]), color=INK, ls="--", lw=1.2, label="Imposed efficiency")
    axis.axhline(100 * (1 - ALARM_LEVEL), color=RUST, lw=1.1, ls="--", label="Replacement level, 80 %")
    axis.axvline(start, color=INK, ls=":", lw=1.1)
    if summary["alarm_s"]:
        axis.axvline(summary["alarm_s"] / 60, color=RUST, lw=1.4, label="Alarm")
    axis.set(ylim=(55, 115), xlabel="Minutes since the start of the trip", ylabel="Flow efficiency (%)")
    axis.legend(fontsize=8.5, loc="lower left")
    figure.savefig(folder / "filter-efficiency.png")
    plt.close(figure)


def export_web(trip: pd.DataFrame, twin: AirFlowTwin, summary: dict, folder: Path) -> None:
    """Write the fitted model so that a browser can evaluate it without Python."""

    def digits(values, precision=9):
        return [float(f"{v:.{precision}g}") for v in np.ravel(values)]

    experts = []
    for name, model in zip(REGIMES, twin.experts):
        kernel = model.kernel_
        covariance = kernel(model.X_train_) + model.alpha * np.eye(len(model.X_train_))
        experts.append({
            "name": name,
            "amplitude": float(kernel.k1.k1.constant_value),
            "noise": float(kernel.k2.noise_level),
            "lengthScales": digits(kernel.k1.k2.length_scale),
            "x": digits(model.X_train_),
            "alpha": digits(model.alpha_),
            "precision": digits(np.linalg.inv(covariance), 10),
        })
    model = {
        "inputs": INPUTS,
        "xMean": digits(twin.x_scaler.mean_), "xScale": digits(twin.x_scaler.scale_),
        "yMean": float(twin.y_scaler.mean_[0]), "yScale": float(twin.y_scaler.scale_[0]),
        "gate": {"coef": twin.gate.coef_.tolist(), "intercept": twin.gate.intercept_.tolist()},
        "experts": experts,
        "trip": {name: digits(trip[name], 6) for name in ["t", *INPUTS, "speed", "maf"]},
        "trainEnd": TRAIN_END, "cleanEnd": CLEAN_END,
        "reference": {"expected": digits(trip["expected"]), "sigma": digits(trip["sigma"])},
        "summary": summary,
    }
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "model.json").write_text(json.dumps(model, separators=(",", ":")) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--web", type=Path, help="folder that receives model.json for the live page")
    args = parser.parse_args()
    trip, twin, summary = analyse()
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    plot(trip, summary, HERE / "figures")
    if args.web:
        export_web(trip, twin, summary, args.web)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
