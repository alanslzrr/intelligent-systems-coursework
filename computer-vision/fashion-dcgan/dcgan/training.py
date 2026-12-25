"""One adversarial step and the measurements that show whether the game is balanced."""

from __future__ import annotations

import torch
from torch import nn

from .models import LATENT

REAL_TARGET = 0.9  # one-sided label smoothing: the discriminator should not become overconfident


def gradient_norm(network: nn.Module) -> torch.Tensor:
    return torch.linalg.vector_norm(torch.stack([torch.linalg.vector_norm(p.grad) for p in network.parameters()]))


class Trainer:
    def __init__(self, generator: nn.Module, discriminator: nn.Module, device: torch.device, rate: float = 2e-4):
        self.generator, self.discriminator, self.device = generator.to(device), discriminator.to(device), device
        self.optimiser_g = torch.optim.Adam(self.generator.parameters(), rate, betas=(0.5, 0.999))
        self.optimiser_d = torch.optim.Adam(self.discriminator.parameters(), rate, betas=(0.5, 0.999))
        self.loss = nn.BCEWithLogitsLoss()

    def noise(self, count: int) -> torch.Tensor:
        return torch.randn(count, LATENT, device=self.device)

    def step(self, real: torch.Tensor) -> dict[str, torch.Tensor]:
        real = real.to(self.device)

        # Discriminator: real images towards 0.9 and generated ones towards 0.
        fake = self.generator(self.noise(len(real))).detach()
        on_real, on_fake = self.discriminator(real), self.discriminator(fake)
        loss_real = self.loss(on_real, torch.full_like(on_real, REAL_TARGET))
        loss_fake = self.loss(on_fake, torch.zeros_like(on_fake))
        loss_d = (loss_real + loss_fake) / 2
        self.optimiser_d.zero_grad()
        loss_d.backward()
        gradient_d = gradient_norm(self.discriminator)
        self.optimiser_d.step()

        # Generator: its images should be classified as real.
        logits = self.discriminator(self.generator(self.noise(len(real))))
        loss_g = self.loss(logits, torch.ones_like(logits))
        self.optimiser_g.zero_grad()
        loss_g.backward()
        gradient_g = gradient_norm(self.generator)
        self.optimiser_g.step()

        return {
            "loss_g": loss_g.detach(), "loss_d": loss_d.detach(),
            "accuracy_real": (on_real > 0).float().mean(), "accuracy_fake": (on_fake < 0).float().mean(),
            "gradient_g": gradient_g, "gradient_d": gradient_d,
        }
