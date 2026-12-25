"""Gaussian processes on Ps30, the pressure that rises as the high-pressure compressor degrades."""

from __future__ import annotations

import warnings

import numpy as np
import pandas as pd
from scipy.linalg import solve_triangular
from sklearn.exceptions import ConvergenceWarning
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, ConstantKernel, WhiteKernel
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from threadpoolctl import threadpool_limits

from .data import SETTINGS, flight_regime, load
from .protocol import HEALTHY_SHARE, PERCENTILE, SEED, healthy_cycles, smooth, split_by_engine

SENSOR = "s11"
SAMPLES_PER_EXPERT = 192


def fit_trend(table: pd.DataFrame, normalise: bool = True) -> GaussianProcessRegressor:
    """Ps30 as a smooth function of the cycle, plus noise."""
    kernel = ConstantKernel(1.0, (1e-3, 1e3)) * RBF(60.0, (10.0, 200.0)) + WhiteKernel(0.1)
    model = GaussianProcessRegressor(kernel, normalize_y=normalise, n_restarts_optimizer=3, random_state=SEED)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", ConvergenceWarning)
        return model.fit(table[["cycle"]].to_numpy(), table[SENSOR].to_numpy())


def leave_one_out_residuals(model: GaussianProcessRegressor) -> np.ndarray:
    """Standardised leave-one-out residuals in closed form, without fitting again."""
    inverse = solve_triangular(model.L_, np.eye(len(model.L_)), lower=True)
    return model.alpha_ / np.sqrt((inverse**2).sum(axis=0))


def personalised(healthy: pd.DataFrame, held_out: pd.DataFrame) -> tuple[pd.DataFrame, float]:
    """One process per engine: it learns the first 60 % of the life and predicts the rest."""
    with threadpool_limits(limits=1):
        reference = [leave_one_out_residuals(fit_trend(engine)) for _, engine in healthy.groupby("unit")]
        scores = held_out[["unit", "cycle", "rul"]].copy()
        scores["raw"] = np.nan
        for _, engine in held_out.groupby("unit"):
            known = int(HEALTHY_SHARE * len(engine))
            future = engine.iloc[known:]
            mean, sigma = fit_trend(engine.iloc[:known]).predict(future[["cycle"]].to_numpy(), return_std=True)
            scores.loc[future.index, "raw"] = (future[SENSOR] - mean) / sigma
    scores["smooth"] = scores.groupby("unit")["raw"].transform(smooth)
    return scores, float(np.percentile(np.concatenate(reference), PERCENTILE))


class RegimeExperts:
    """Six processes, one per flight condition, chosen by a small decision tree."""

    def __init__(self, table: pd.DataFrame):
        regime = flight_regime(table)
        self.gate = DecisionTreeClassifier(max_leaf_nodes=6, random_state=SEED).fit(table[SETTINGS], regime)
        self.scalers, self.experts = {}, {}
        with threadpool_limits(limits=1):
            for name, group in table.groupby(regime):
                self.scalers[name] = StandardScaler().fit(group[[SENSOR]].to_numpy())
                sample = group.sample(min(SAMPLES_PER_EXPERT, len(group)), random_state=SEED)
                scaled = self.scalers[name].transform(sample[[SENSOR]].to_numpy())[:, 0]
                self.experts[name] = fit_trend(sample.assign(**{SENSOR: scaled}), normalise=False)

    def score(self, table: pd.DataFrame) -> pd.DataFrame:
        scores = table[["unit", "cycle", "rul"]].copy()
        regime = pd.Series(self.gate.predict(table[SETTINGS]), index=table.index)
        for name, group in table.groupby(regime):
            mean, sigma = self.experts[name].predict(group[["cycle"]].to_numpy(), return_std=True)
            scaled = self.scalers[name].transform(group[[SENSOR]].to_numpy())[:, 0]
            scores.loc[group.index, "raw"] = (scaled - mean) / sigma
        scores["smooth"] = scores.groupby("unit")["raw"].transform(smooth)
        return scores


def mixture_fd002() -> tuple[pd.DataFrame, float]:
    """FD002 has six flight conditions. The threshold comes from healthy engines not used to fit."""
    train, held_out = split_by_engine(load("FD002"))
    fit, calibration = split_by_engine(healthy_cycles(train))
    model = RegimeExperts(fit)
    return model.score(held_out), float(np.percentile(model.score(calibration)["raw"], PERCENTILE))
