"""Do the frozen embeddings of a time-series foundation model help to predict the cycles left?

TimesFM 2.5 reads the last 30 cycles of each sensor. A ridge regression predicts the remaining
useful life from what the network represents, and another one from the plain readings.

    python rul_probe.py                 # FD001, every window
    python rul_probe.py --subset FD002 --stride 12
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.linear_model import RidgeCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from turbofan.data import SENSOR_NAMES, flight_regime, load, load_test_rul
from turbofan.protocol import WINDOW, sliding_windows

RESULTS = Path(__file__).resolve().parent / "results"
MODEL = "google/timesfm-2.5-200m-pytorch"
RUL_CAP = 125  # an engine far from failure shows no sign of how far it is
SEQUENCES = 1024


def normalise(table: pd.DataFrame, train: pd.DataFrame) -> np.ndarray:
    """Z-score inside each flight regime, with the statistics of the training engines."""
    regimes = train[SENSOR_NAMES].groupby(flight_regime(train))
    regime = flight_regime(table)
    mean, deviation = regimes.mean().loc[regime].to_numpy(), regimes.std().loc[regime].to_numpy()
    return ((table[SENSOR_NAMES].to_numpy() - mean) / np.where(deviation > 1e-9, deviation, 1)).astype(np.float32)


def windows(table: pd.DataFrame, values: np.ndarray, stride: int = 1) -> tuple[np.ndarray, np.ndarray]:
    """Windows of every engine and the row where each one ends."""
    parts, ends = [], []
    for rows in table.groupby("unit").indices.values():
        own = sliding_windows(values[rows])[::-1][::stride][::-1]
        parts.append(own)
        ends.append(rows[WINDOW - 1:][::-1][::stride][::-1])
    return np.concatenate(parts), np.concatenate(ends)


def last_windows(table: pd.DataFrame, values: np.ndarray) -> np.ndarray:
    """The last window of each test engine. A short record repeats its first cycle."""
    parts = []
    for rows in table.groupby("unit").indices.values():
        own = values[rows[-WINDOW:]]
        parts.append(np.pad(own, ((WINDOW - len(own), 0), (0, 0)), mode="edge"))
    return np.stack(parts)


class Embedder:
    """The vector that the last transformer layer gives to the last patch of a sequence."""

    def __init__(self) -> None:
        import timesfm

        self.model = timesfm.TimesFM_2p5_200M_torch.from_pretrained(MODEL, torch_compile=False)
        self.model.compile(timesfm.ForecastConfig(
            max_context=64, max_horizon=128, normalize_inputs=False, per_core_batch_size=SEQUENCES,
        ))
        self.output: torch.Tensor | None = None
        self.model.model.stacked_xf[-1].register_forward_hook(self._keep)

    def _keep(self, _module, _inputs, output) -> None:
        self.output = output[0][:, -1, :].float().cpu()

    def __call__(self, batch: np.ndarray) -> np.ndarray:
        """Each sensor is one sequence. Returns (windows, sensors, 1280)."""
        sequences = batch.transpose(0, 2, 1).reshape(-1, batch.shape[1])
        parts = []
        for start in range(0, len(sequences), SEQUENCES):
            part = sequences[start:start + SEQUENCES]
            self.model.forecast(horizon=1, inputs=list(part))
            parts.append(self.output[: len(part)].numpy())
        return np.concatenate(parts).reshape(len(batch), batch.shape[2], -1)


def nasa_score(error: np.ndarray) -> float:
    """The penalty of the 2008 challenge: predicting too much life costs more than too little."""
    return float(np.where(error < 0, np.exp(-error / 13) - 1, np.exp(error / 10) - 1).sum())


def probe(train: np.ndarray, target: np.ndarray, test: np.ndarray, truth: np.ndarray) -> dict[str, float]:
    model = make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-1, 5, 13)))
    error = model.fit(train, target).predict(test).clip(0, RUL_CAP) - truth
    return {"inputs": train.shape[1], "rmse": round(float(np.sqrt((error**2).mean())), 2),
            "nasa_score": round(nasa_score(error), 1)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--subset", choices=["FD001", "FD002"], default="FD001")
    parser.add_argument("--stride", type=int, default=1, help="cycles between two training windows")
    args = parser.parse_args()

    train, test = load(args.subset), load(args.subset, "test")
    x_train, ends = windows(train, normalise(train, train), args.stride)
    x_test = last_windows(test, normalise(test, train))
    target = train["rul"].to_numpy()[ends].clip(max=RUL_CAP)
    truth = load_test_rul(args.subset).to_numpy().clip(max=RUL_CAP)
    print(f"{args.subset}: {len(x_train)} training windows, {len(x_test)} test engines", flush=True)

    rows = {"readings of the window": probe(x_train.reshape(len(x_train), -1), target, x_test.reshape(len(x_test), -1), truth)}
    start = time.perf_counter()
    embed = Embedder()
    e_train, e_test = embed(x_train), embed(x_test)
    print(f"embeddings in {time.perf_counter() - start:.0f} s", flush=True)
    rows["TimesFM, mean of the sensors"] = probe(e_train.mean(axis=1), target, e_test.mean(axis=1), truth)
    rows["TimesFM, all the sensors"] = probe(e_train.reshape(len(e_train), -1), target, e_test.reshape(len(e_test), -1), truth)
    rows["always the mean of the training set"] = {
        "inputs": 0, "rmse": round(float(np.sqrt(((target.mean() - truth) ** 2).mean())), 2),
        "nasa_score": round(nasa_score(target.mean() - truth), 1),
    }
    for name, row in rows.items():
        print(f"{name:38} {row}")
    path = RESULTS / "rul_probe.json"
    results = json.loads(path.read_text()) if path.exists() else {}
    results[args.subset] = {"training_windows": len(x_train), "test_engines": len(x_test), "models": rows}
    path.write_text(json.dumps(results, indent=1) + "\n")


if __name__ == "__main__":
    main()
