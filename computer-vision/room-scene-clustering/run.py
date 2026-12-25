"""Compare three descriptions of a photo and three clustering algorithms.

    python run.py --data room-dataset
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from rooms.clustering import SEED, external_scores, internal_scores, is_usable, match, reduce, runs
from rooms.features import extract, find_images, open_rgb

HERE = Path(__file__).resolve().parent
FEATURES = ["pixels", "handcrafted", "resnet50"]


def confusion(truth: np.ndarray, predicted: np.ndarray, path: Path) -> pd.DataFrame:
    rooms = sorted(set(truth))
    table = pd.crosstab(truth, predicted, normalize="index").reindex(index=rooms, columns=rooms, fill_value=0) * 100
    figure, axis = plt.subplots(figsize=(7.4, 6.4), layout="constrained")
    axis.imshow(table, cmap="Blues", vmin=0, vmax=100)
    for i, row in enumerate(table.to_numpy()):
        for j, value in enumerate(row):
            axis.text(j, i, f"{value:.0f}", ha="center", va="center", color="white" if value > 55 else "#1f2933")
    axis.set(xticks=range(len(rooms)), yticks=range(len(rooms)), yticklabels=rooms,
             xlabel="Room given to the cluster", ylabel="Real room (100 % per row)")
    axis.set_xticks(range(len(rooms)), rooms, rotation=40, ha="right")
    figure.savefig(path, dpi=170)
    plt.close(figure)
    return table


def projection(x: np.ndarray, truth: np.ndarray, predicted: np.ndarray, path: Path) -> None:
    """UMAP is only used to draw. The clustering runs on the PCA space."""
    import umap

    points = umap.UMAP(n_neighbors=20, min_dist=0.1, random_state=SEED).fit_transform(x)
    colours = dict(zip(sorted(set(truth)), plt.get_cmap("tab10").colors))
    figure, axes = plt.subplots(1, 2, figsize=(11, 5.2), layout="constrained")
    for axis, labels, title in zip(axes, (truth, predicted), ("Real room", "Room given to each cluster")):
        axis.scatter(*points.T, s=3, c=[colours.get(label, (0.8, 0.8, 0.8)) for label in labels], lw=0, alpha=0.7)
        axis.set(title=title, xticks=[], yticks=[])
    handles = [plt.Line2D([], [], marker="o", ls="", color=c, label=name) for name, c in colours.items()]
    figure.legend(handles=handles, loc="outside lower center", ncol=5, frameon=False)
    figure.savefig(path, dpi=170)
    plt.close(figure)


def examples(paths: list[Path], x: np.ndarray, labels: np.ndarray, names: dict[int, str], path: Path) -> None:
    """The six photos closest to the centre of each cluster. Identical files are skipped; resized copies are not."""
    figure, axes = plt.subplots(len(names), 6, figsize=(8, 1.36 * len(names)), layout="constrained", squeeze=False)
    for row, (cluster, name) in zip(axes, sorted(names.items(), key=lambda item: item[1])):
        own = np.flatnonzero(labels == cluster)
        distance = np.linalg.norm(x[own] - x[own].mean(axis=0), axis=1)
        _, distinct = np.unique(distance.round(4), return_index=True)
        nearest = own[distinct[:6]]
        for axis, index in zip(row, nearest):
            image = open_rgb(paths[index])
            side = min(image.size)
            left, top = (image.width - side) // 2, (image.height - side) // 2
            axis.imshow(image.crop((left, top, left + side, top + side)).resize((150, 150)))
        for axis in row:
            axis.set(xticks=[], yticks=[])
            axis.spines[:].set_visible(False)
        row[0].set_ylabel(name, rotation=0, ha="right", va="center")
    figure.savefig(path, dpi=130)
    plt.close(figure)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", type=Path, default=HERE / "room-dataset")
    parser.add_argument("--cache", type=Path, default=HERE / "cache")
    args = parser.parse_args()
    results, figures = HERE / "results", HERE / "figures"
    results.mkdir(exist_ok=True)
    figures.mkdir(exist_ok=True)

    paths, truth = find_images(args.data)
    print(f"{len(paths)} photos, {len(set(truth))} types of room", flush=True)
    rows, labellings, spaces = [], [], {}
    for name in FEATURES:
        spaces[name] = reduce(name, extract(name, paths, args.cache))
        print(f"{name}: {spaces[name].shape[1]} dimensions", flush=True)
        for algorithm, parameters, labels in runs(spaces[name]):
            scores = internal_scores(spaces[name], labels)
            rows.append({"features": name, "algorithm": algorithm, "parameters": json.dumps(parameters), **scores,
                         "usable": is_usable(scores), **external_scores(truth, labels)})
            labellings.append(labels)

    table = pd.DataFrame(rows)
    table.to_csv(results / "runs.csv", index=False, float_format="%.4f")
    # One run per pair, chosen by silhouette, so the labels do not influence the result that is reported.
    usable = table[table["usable"]]
    chosen = table.loc[usable.groupby(["features", "algorithm"])["silhouette"].idxmax()]
    chosen.sort_values("nmi", ascending=False).to_csv(results / "selected.csv", index=False, float_format="%.4f")
    print(chosen.sort_values("nmi", ascending=False).to_string(index=False))

    best = chosen["nmi"].idxmax()
    x, labels = spaces[table.at[best, "features"]], labellings[best]
    predicted, names = match(truth, labels)
    confusion(truth, predicted, figures / "confusion.png").to_csv(results / "confusion.csv", float_format="%.1f")
    projection(x, truth, predicted, figures / "projection.png")
    examples(paths, x, labels, names, figures / "examples.jpg")


if __name__ == "__main__":
    main()
