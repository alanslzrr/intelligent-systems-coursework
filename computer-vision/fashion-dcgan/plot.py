"""Draw the course of the training and the images of the same noise at several epochs.

    python plot.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).resolve().parent
BLUE, ORANGE, INK, MUTED = "#2a78d6", "#eb6834", "#1f2933", "#6b7280"


def main() -> None:
    history = pd.read_csv(HERE / "results" / "history.csv").set_index("epoch")
    fid = history["fid"].dropna()
    figures = HERE / "figures"
    figures.mkdir(exist_ok=True)

    figure, axes = plt.subplots(1, 3, figsize=(13, 3.8), layout="constrained")
    axes[0].plot(fid, "o-", color=BLUE, lw=2, ms=6)
    for epoch in (fid.index[0], fid.index[-1]):
        axes[0].annotate(f"{fid[epoch]:.1f}", (epoch, fid[epoch]), xytext=(0, 8), textcoords="offset points", ha="center", color=INK)
    axes[0].set(title="FID, lower is better", ylim=(0, fid.max() * 1.15))
    for axis, columns, title in (
        (axes[1], {"loss_g": "generator", "loss_d": "discriminator"}, "Loss"),
        (axes[2], {"accuracy_real": "real images", "accuracy_fake": "generated images"}, "Accuracy of the discriminator"),
    ):
        for (column, label), colour in zip(columns.items(), (BLUE, ORANGE)):
            axis.plot(history[column], color=colour, lw=2, label=label)
        axis.set(title=title, ylim=(0, None if axis is axes[1] else 1))
        axis.legend(frameon=False)
    for axis in axes:
        axis.set_xlabel("epoch", color=MUTED)
        axis.title.set(ha="left", x=0, color=INK, fontweight="bold", fontsize=10.5)
        axis.spines[["top", "right"]].set_visible(False)
        axis.tick_params(colors=MUTED)
        axis.grid(axis="y", color="#e5e7eb", lw=0.8)
        axis.set_axisbelow(True)
    figure.savefig(figures / "training.png", dpi=170)
    plt.close(figure)

    epochs = [fid.index[0], fid.index[len(fid) // 2 - 1], fid.index[-1]]
    figure, axes = plt.subplots(1, 3, figsize=(12, 4.3), layout="constrained")
    for axis, epoch in zip(axes, epochs):
        axis.imshow(plt.imread(HERE / "results" / "samples" / f"epoch_{epoch:03d}.png"), cmap="gray")
        axis.set_title(f"Epoch {epoch}, FID {fid[epoch]:.1f}", color=INK, fontsize=11)
        axis.axis("off")
    figure.savefig(figures / "samples.png", dpi=150)
    plt.close(figure)


if __name__ == "__main__":
    main()
