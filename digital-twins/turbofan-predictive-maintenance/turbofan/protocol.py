"""Shared rules of the benchmark: split by engine, threshold, smoothing and persistence."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupShuffleSplit
from sklearn.preprocessing import StandardScaler

from .data import SENSOR_NAMES, load

SEED = 42
HEALTHY_SHARE = 0.60    # first part of each life used as the healthy reference
WINDOW = 30             # cycles seen by the temporal models
SMOOTHING = 5           # causal moving average of the score
PERSISTENCE = 3         # consecutive cycles above the threshold
PERCENTILE = 99         # of the healthy scores, gives the threshold
FALSE_ALARM_RUL = 100   # a detection earlier than this counts as a false alarm


def split_by_engine(table: pd.DataFrame, held_out: float = 0.20) -> tuple[pd.DataFrame, pd.DataFrame]:
    """No engine appears in both parts."""
    splitter = GroupShuffleSplit(n_splits=1, test_size=held_out, random_state=SEED)
    first, second = next(splitter.split(table, groups=table["unit"]))
    return table.iloc[first], table.iloc[second]


def healthy_cycles(table: pd.DataFrame, share: float = HEALTHY_SHARE) -> pd.DataFrame:
    life = table.groupby("unit")["cycle"].transform("max")
    return table[table["cycle"] <= share * life]


@dataclass
class Benchmark:
    """Healthy cycles of 80 engines to fit, and the whole life of 20 engines to evaluate."""

    healthy: pd.DataFrame
    held_out: pd.DataFrame
    scaler: StandardScaler

    @classmethod
    def fd001(cls, share: float = HEALTHY_SHARE) -> "Benchmark":
        train, held_out = split_by_engine(load("FD001"))
        healthy = healthy_cycles(train, share)
        return cls(healthy, held_out, StandardScaler().fit(healthy[SENSOR_NAMES].to_numpy()))

    def scaled(self, table: pd.DataFrame) -> np.ndarray:
        return self.scaler.transform(table[SENSOR_NAMES].to_numpy())


def sliding_windows(values: np.ndarray, length: int = WINDOW) -> np.ndarray:
    if len(values) < length:
        return np.empty((0, length, values.shape[1]), dtype=values.dtype)
    return np.lib.stride_tricks.sliding_window_view(values, length, axis=0).transpose(0, 2, 1)


def smooth(scores: pd.Series, width: int = SMOOTHING) -> pd.Series:
    """Moving average that only looks back. Cycles without a score stay empty."""
    return scores.rolling(width, min_periods=1).mean().where(scores.notna())


def score_engines(
    table: pd.DataFrame, scale: Callable[[pd.DataFrame], np.ndarray],
    score: Callable[[np.ndarray], np.ndarray], width: int = SMOOTHING,
) -> pd.DataFrame:
    """Score one engine at a time so that no window mixes two engines."""
    parts = []
    for _, engine in table.groupby("unit", sort=False):
        part = engine[["unit", "cycle", "rul"]].copy()
        part["raw"] = score(scale(engine))
        part["smooth"] = smooth(part["raw"], width)
        parts.append(part)
    return pd.concat(parts)


def detect(scores: pd.DataFrame, threshold: float, persistence: int = PERSISTENCE) -> pd.DataFrame:
    """First run of `persistence` cycles above the threshold in each engine.

    `lead` counts the cycles left at the start of the run, and `confirmed_lead` those left
    when the run is complete, which is when an operator would receive the alarm.
    """
    rows = []
    for unit, engine in scores.groupby("unit", sort=False):
        run = (engine["smooth"] > threshold).rolling(persistence).sum().to_numpy() == persistence
        row = {"unit": unit, "cycle": np.nan, "lead": np.nan, "confirmed_lead": np.nan}
        if run.any():
            confirmed = int(run.argmax())
            onset = engine.iloc[confirmed - persistence + 1]
            row.update(cycle=onset["cycle"], lead=onset["rul"], confirmed_lead=engine["rul"].iloc[confirmed])
        rows.append(row)
    return pd.DataFrame(rows).set_index("unit")


def summarise(detections: pd.DataFrame, threshold: float) -> dict[str, float]:
    leads = detections["lead"].dropna()
    return {
        "threshold": threshold,
        "engines": len(detections),
        "detected": len(leads),
        "median_lead": leads.median(),
        "lead_q1": leads.quantile(0.25),
        "lead_q3": leads.quantile(0.75),
        "min_lead": leads.min(),
        "max_lead": leads.max(),
        "false_alarms": int((leads > FALSE_ALARM_RUL).sum()),
    }
