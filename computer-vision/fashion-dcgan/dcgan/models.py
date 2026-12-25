"""Generator and discriminator, following the DCGAN paper on 28x28 grayscale images."""

from __future__ import annotations

import torch
from torch import nn

LATENT = 100


def upsample(channels_in: int, channels_out: int) -> list[nn.Module]:
    """Double the resolution. No bias, because the batch normalisation already shifts the values."""
    convolution = nn.ConvTranspose2d(channels_in, channels_out, 5, stride=2, padding=2, output_padding=1, bias=False)
    return [convolution, nn.BatchNorm2d(channels_out), nn.ReLU(inplace=True)]


def downsample(channels_in: int, channels_out: int) -> list[nn.Module]:
    convolution = nn.Conv2d(channels_in, channels_out, 5, stride=2, padding=2)
    return [convolution, nn.BatchNorm2d(channels_out), nn.LeakyReLU(0.2, inplace=True)]


def generator() -> nn.Sequential:
    """(N, 100) noise to (N, 1, 28, 28) images in [-1, 1]."""
    return initialise(nn.Sequential(
        nn.Linear(LATENT, 256 * 7 * 7, bias=False), nn.BatchNorm1d(256 * 7 * 7), nn.ReLU(inplace=True),
        nn.Unflatten(1, (256, 7, 7)),
        *upsample(256, 128),   # 14 x 14
        *upsample(128, 64),    # 28 x 28
        nn.Conv2d(64, 1, 5, padding=2), nn.Tanh(),
    ))


def discriminator() -> nn.Sequential:
    """(N, 1, 28, 28) images to (N, 1) logits. The loss applies the sigmoid."""
    return initialise(nn.Sequential(
        *downsample(1, 64),    # 14 x 14
        *downsample(64, 128),  # 7 x 7
        nn.Flatten(), nn.Dropout(0.3), nn.Linear(128 * 7 * 7, 1),
    ))


def initialise(network: nn.Sequential) -> nn.Sequential:
    """Small normal weights, as in the paper."""
    for layer in network:
        if isinstance(layer, (nn.Linear, nn.Conv2d, nn.ConvTranspose2d)):
            nn.init.normal_(layer.weight, 0.0, 0.02)
        elif isinstance(layer, (nn.BatchNorm1d, nn.BatchNorm2d)):
            nn.init.normal_(layer.weight, 1.0, 0.02)
    return network


def parameters(network: nn.Module) -> int:
    return sum(p.numel() for p in network.parameters())


def to_unit(images: torch.Tensor) -> torch.Tensor:
    """[-1, 1], the range of tanh, to [0, 1]."""
    return (images.clamp(-1, 1) + 1) / 2
