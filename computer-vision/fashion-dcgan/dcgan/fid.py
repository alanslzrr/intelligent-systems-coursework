"""Fréchet Inception Distance between real and generated images.

The network runs in float32 on the training device. The statistics are kept in float64 on the
CPU, because Apple GPUs do not support that precision and the covariances need it.
"""

from __future__ import annotations

from collections.abc import Iterable

import torch
import torch.nn.functional as F
from torchmetrics.image.fid import NoTrainInceptionV3

from .models import to_unit


def for_inception(images: torch.Tensor) -> torch.Tensor:
    """Grayscale 28x28 in [-1, 1] to the RGB 299x299 bytes that the network expects."""
    colour = to_unit(images).expand(-1, 3, -1, -1)
    large = F.interpolate(colour, size=(299, 299), mode="bilinear", align_corners=False)
    return (large * 255).to(torch.uint8)


class FID:
    def __init__(self, real: Iterable[torch.Tensor], device: torch.device):
        self.device = device
        self.network = NoTrainInceptionV3("inception-v3-compat", ["2048"]).to(device).eval()
        self.mean, self.covariance = self.statistics(real)

    @torch.no_grad()
    def statistics(self, batches: Iterable[torch.Tensor]) -> tuple[torch.Tensor, torch.Tensor]:
        features = torch.cat([
            self.network(for_inception(batch.to(self.device))).flatten(1).cpu().double() for batch in batches
        ])
        return features.mean(dim=0), torch.cov(features.T)

    def __call__(self, generated: Iterable[torch.Tensor]) -> float:
        return frechet_distance(self.mean, self.covariance, *self.statistics(generated))


def frechet_distance(mean_a: torch.Tensor, cov_a: torch.Tensor, mean_b: torch.Tensor, cov_b: torch.Tensor) -> float:
    """Distance between two normal distributions.

    The trace of the square root of cov_a @ cov_b is the sum of the square roots of its eigenvalues.
    """
    eigenvalues = torch.linalg.eigvals(cov_a @ cov_b).real.clamp(min=0)
    trace = cov_a.trace() + cov_b.trace() - 2 * eigenvalues.sqrt().sum()
    return float((mean_a - mean_b).square().sum() + trace)
