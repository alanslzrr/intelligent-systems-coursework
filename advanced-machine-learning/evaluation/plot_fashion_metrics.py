"""Draws the training curves stored in cnn-fashion-mnist/artifacts/metrics.json."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
BLUE, ORANGE = "#257de0", "#f47230"
INK, MUTED, GRID = "#191919", "#666666", "#e4e4e4"

plt.rcParams.update({
    "savefig.dpi": 160, "font.size": 10.5, "axes.edgecolor": "#bdbdbd", "axes.labelcolor": MUTED,
    "axes.titlelocation": "left", "axes.titlesize": 11.5, "axes.titlepad": 10,
    "axes.spines.top": False, "axes.spines.right": False,
    "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK,
})

metrics = json.loads((HERE.parent / "cnn-fashion-mnist/artifacts/metrics.json").read_text())
epochs = metrics["epochs"]

fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.9))
for ax, key, title in ((axes[0], "acc", "Accuracy"), (axes[1], "loss", "Cross-entropy loss")):
    ax.plot(epochs, metrics[f"train_{key}"], color=BLUE, lw=2, label="Training")
    ax.plot(epochs, metrics[f"val_{key}"], color=ORANGE, lw=2, label="Validation")
    ax.set(title=title, xlabel="Epoch", xticks=[1, 5, 10, 15, 20])
    ax.grid(axis="y", color=GRID, lw=0.8)
axes[0].legend(frameon=False, loc="lower right")
fig.tight_layout()
fig.savefig(HERE / "figures/fashion_mnist_training.png")
