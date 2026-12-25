"""Train the DCGAN on Fashion-MNIST and record the balance of the game and the FID.

    python train.py                                                           # 50 epochs, 60,000 images
    python train.py --epochs 1 --images 2560 --fid-images 256 --output quick  # quick check
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import pandas as pd
import torch
from torch.utils.data import DataLoader, Subset, TensorDataset
from torchvision.datasets import FashionMNIST
from torchvision.utils import save_image

from dcgan.fid import FID
from dcgan.models import LATENT, discriminator, generator, parameters, to_unit
from dcgan.training import Trainer

HERE = Path(__file__).resolve().parent


def best_device() -> torch.device:
    if torch.cuda.is_available():
        return torch.device("cuda")
    return torch.device("mps" if torch.backends.mps.is_available() else "cpu")


def load_images() -> torch.Tensor:
    """The 60,000 training images in memory, scaled to [-1, 1]."""
    data = FashionMNIST(HERE / "data", train=True, download=True).data
    return data[:, None].float() / 127.5 - 1


def generate(network: torch.nn.Module, noise: torch.Tensor, batch: int = 100):
    """Images in evaluation mode, so that the batch normalisation uses its running averages."""
    network.eval()
    with torch.no_grad():
        for part in noise.split(batch):
            yield network(part)
    network.train()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--batch", type=int, default=128)
    parser.add_argument("--images", type=int, default=60_000)
    parser.add_argument("--fid-every", type=int, default=5)
    parser.add_argument("--fid-images", type=int, default=5_000)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=HERE / "results")
    args = parser.parse_args()

    torch.manual_seed(args.seed)
    device = best_device()
    images = load_images()
    order = torch.randperm(len(images), generator=torch.Generator().manual_seed(args.seed))
    loader = DataLoader(TensorDataset(images), args.batch, shuffle=True, drop_last=True) if args.images >= len(images) \
        else DataLoader(Subset(TensorDataset(images), order[:args.images].tolist()), args.batch, shuffle=True, drop_last=True)

    trainer = Trainer(generator(), discriminator(), device)
    fid = FID(images[order[:args.fid_images]].split(100), device)
    # The same noise in every evaluation: a change in the FID or in a sample comes from the network.
    fixed = torch.Generator().manual_seed(args.seed + 1)
    fid_noise = torch.randn(args.fid_images, LATENT, generator=fixed).to(device)
    grid_noise = torch.randn(64, LATENT, generator=fixed).to(device)
    samples, checkpoints = args.output / "samples", args.output / "checkpoints"
    samples.mkdir(parents=True, exist_ok=True)
    checkpoints.mkdir(exist_ok=True)

    history, started = [], time.perf_counter()
    for epoch in range(1, args.epochs + 1):
        steps = [trainer.step(batch) for (batch,) in loader]
        row = {name: torch.stack([step[name] for step in steps]).mean().item() for name in steps[0]}
        if epoch % args.fid_every == 0 or epoch == args.epochs:
            row["fid"] = fid(generate(trainer.generator, fid_noise))
            save_image(to_unit(next(generate(trainer.generator, grid_noise))), samples / f"epoch_{epoch:03d}.png", nrow=8)
            torch.save(trainer.generator.state_dict(), checkpoints / f"generator_{epoch:03d}.pt")
        history.append({"epoch": epoch, **row, "seconds": time.perf_counter() - started})
        pd.DataFrame(history).to_csv(args.output / "history.csv", index=False, float_format="%.5g")
        print("  ".join(f"{name} {value:.3g}" for name, value in history[-1].items()), flush=True)

    scores = pd.DataFrame(history).dropna(subset=["fid"]).set_index("epoch")["fid"]
    summary = {
        "epochs": args.epochs, "device": str(device), "minutes": round(history[-1]["seconds"] / 60, 1),
        "generator_parameters": parameters(trainer.generator),
        "discriminator_parameters": parameters(trainer.discriminator),
        "final_fid": round(float(scores.iloc[-1]), 2),
        "best_fid": round(float(scores.min()), 2), "best_epoch": int(scores.idxmin()),
    }
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
