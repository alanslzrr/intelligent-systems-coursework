"""Eight anomaly detectors with one interface: scaled sensor readings in, one score per cycle out."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import torch
from sklearn.decomposition import PCA
from sklearn.ensemble import IsolationForest
from sklearn.svm import OneClassSVM
from torch import nn

from .data import SENSOR_NAMES
from .protocol import SEED, WINDOW, sliding_windows

N_SENSORS = len(SENSOR_NAMES)
KL_WEIGHT = 1e-3


def t2_contributions(pca: PCA, x: np.ndarray) -> np.ndarray:
    """Split Hotelling's T² between the sensors. The parts of a cycle add up to its T²."""
    return (x - pca.mean_) * ((pca.transform(x) / pca.explained_variance_) @ pca.components_)


def q_residuals(pca: PCA, x: np.ndarray) -> np.ndarray:
    """Squared distance to the plane of the principal components, per sensor."""
    return (x - pca.inverse_transform(pca.transform(x))) ** 2


class LSTMAutoencoder(nn.Module):
    """Summarises a window in 8 numbers and rebuilds it from them."""

    def __init__(self, hidden: int = 32, code: int = 8):
        super().__init__()
        self.encoder = nn.LSTM(N_SENSORS, hidden, batch_first=True)
        self.to_code = nn.Linear(hidden, code)
        self.decoder = nn.LSTM(code, hidden, batch_first=True)
        self.to_sensors = nn.Linear(hidden, N_SENSORS)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        _, (hidden, _) = self.encoder(x)
        code = self.to_code(hidden[-1])
        decoded, _ = self.decoder(code[:, None].expand(-1, x.shape[1], -1))
        return self.to_sensors(decoded)


def dilated_block(dilation: int, channels_in: int = 32) -> list[nn.Module]:
    return [nn.Conv1d(channels_in, 32, kernel_size=3, dilation=dilation, padding=dilation), nn.ReLU()]


class TCNVAE(nn.Module):
    """Variational autoencoder with dilated convolutions over the window."""

    def __init__(self, code: int = 8):
        super().__init__()
        self.encoder = nn.Sequential(
            *dilated_block(1, N_SENSORS), *dilated_block(2), *dilated_block(4),
            nn.AdaptiveAvgPool1d(1), nn.Flatten(1),
        )
        self.mean = nn.Linear(32, code)
        self.log_variance = nn.Linear(32, code)
        self.from_code = nn.Linear(code, 32 * WINDOW)
        self.decoder = nn.Sequential(
            *dilated_block(4), *dilated_block(2), nn.Conv1d(32, N_SENSORS, kernel_size=3, padding=1),
        )

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        features = self.encoder(x.transpose(1, 2))
        mean, log_variance = self.mean(features), self.log_variance(features)
        noise = torch.randn_like(mean) * torch.exp(0.5 * log_variance) if self.training else 0.0
        rebuilt = self.decoder(self.from_code(mean + noise).reshape(-1, 32, WINDOW)).transpose(1, 2)
        divergence = 0.5 * (mean**2 + log_variance.exp() - 1 - log_variance).sum(dim=1)
        return rebuilt, divergence


def reconstruction(model: nn.Module, x: torch.Tensor) -> torch.Tensor:
    return nn.functional.mse_loss(model(x), x)


def negative_elbo(model: nn.Module, x: torch.Tensor) -> torch.Tensor:
    rebuilt, divergence = model(x)
    return nn.functional.mse_loss(rebuilt, x) + KL_WEIGHT * divergence.mean()


def train(build: Callable[[], nn.Module], data: np.ndarray, loss: Callable, epochs: int) -> nn.Module:
    torch.manual_seed(SEED)
    model = build()
    optimiser = torch.optim.Adam(model.parameters(), lr=2e-3)
    batches = torch.utils.data.DataLoader(
        torch.from_numpy(data.astype(np.float32)), batch_size=128, shuffle=True,
        generator=torch.Generator().manual_seed(SEED),
    )
    for _ in range(epochs):
        for batch in batches:
            optimiser.zero_grad()
            loss(model, batch).backward()
            optimiser.step()
    return model.eval()


def on_windows(score: Callable[[torch.Tensor], torch.Tensor]) -> Callable[[np.ndarray], np.ndarray]:
    """Give each cycle the score of the window that ends in it. The first cycles have none."""
    def apply(x: np.ndarray) -> np.ndarray:
        result = np.full(len(x), np.nan)
        windows = sliding_windows(x)
        if len(windows):
            with torch.inference_mode():
                result[WINDOW - 1:] = score(torch.from_numpy(windows.astype(np.float32))).numpy()
        return result

    return apply


def fit_detectors(x: np.ndarray, windows: np.ndarray) -> tuple[dict[str, Callable], PCA]:
    """Fit every detector on healthy cycles only."""
    pca = PCA(n_components=2).fit(x)
    forest = IsolationForest(n_estimators=300, contamination=0.01, random_state=SEED).fit(x)
    sample = np.random.default_rng(SEED).choice(len(x), size=6000, replace=False)
    svm = OneClassSVM(nu=0.01, gamma="scale").fit(x[sample])

    dense = train(
        lambda: nn.Sequential(
            nn.Linear(N_SENSORS, 8), nn.Tanh(), nn.Linear(8, 3), nn.Tanh(),
            nn.Linear(3, 8), nn.Tanh(), nn.Linear(8, N_SENSORS),
        ), x, reconstruction, epochs=150,
    )
    lstm = train(LSTMAutoencoder, windows, reconstruction, epochs=40)
    tcn = train(TCNVAE, windows, negative_elbo, epochs=40)

    def dense_error(values: np.ndarray) -> np.ndarray:
        with torch.inference_mode():
            batch = torch.from_numpy(values.astype(np.float32))
            return ((dense(batch) - batch) ** 2).mean(dim=1).numpy()

    def tcn_error(batch: torch.Tensor) -> torch.Tensor:
        rebuilt, divergence = tcn(batch)
        return ((rebuilt - batch) ** 2).mean(dim=(1, 2)) + KL_WEIGHT * divergence

    ps30 = SENSOR_NAMES.index("s11")
    return {
        "PCA T²": lambda v: t2_contributions(pca, v).sum(axis=1),
        "Isolation Forest": lambda v: -forest.score_samples(v),
        "One-Class SVM": lambda v: -svm.decision_function(v),
        "LSTM autoencoder": on_windows(lambda b: ((lstm(b) - b) ** 2).mean(dim=(1, 2))),
        "TCN-VAE": on_windows(tcn_error),
        "Z-score of Ps30": lambda v: np.abs(v[:, ps30]),
        "Dense autoencoder": dense_error,
        "PCA Q": lambda v: q_residuals(pca, v).sum(axis=1),
    }, pca
