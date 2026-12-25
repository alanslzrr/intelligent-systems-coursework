"""Compare nine detectors on 20 engines and a tenth on FD002, and export the best one.

    python run_benchmark.py            # results/, figures/ and the ONNX model of node-red/
    python run_benchmark.py --web DIR  # also exports the detector for the live page
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import torch
from sklearn.decomposition import PCA

from turbofan import gaussian_process
from turbofan.data import SENSOR_NAMES, SENSORS
from turbofan.deployment import export_onnx, export_web, onnx_parity
from turbofan.detectors import fit_detectors, t2_contributions
from turbofan.protocol import (
    FALSE_ALARM_RUL, PERCENTILE, SMOOTHING, Benchmark, detect, score_engines, sliding_windows, summarise,
)

HERE = Path(__file__).resolve().parent
BEST = "PCA T²"
BLUE, RUST, GREY, INK = "#257de0", "#d8590f", "#8b95a1", "#1f2933"


def ablations() -> pd.DataFrame:
    """Change one choice of the protocol at a time and measure PCA T² again."""
    rows = []

    def run(choice: str, value: str, share: float = 0.60, width: int = SMOOTHING, percentile: float = PERCENTILE) -> None:
        data = Benchmark.fd001(share)
        pca = PCA(n_components=2).fit(data.scaled(data.healthy))
        score = lambda x: t2_contributions(pca, x).sum(axis=1)  # noqa: E731
        threshold = float(np.percentile(score(data.scaled(data.healthy)), percentile))
        result = detect(score_engines(data.held_out, data.scaled, score, width), threshold)
        rows.append({"choice": choice, "value": value, **summarise(result, threshold)})

    for share in (0.50, 0.60, 0.70):
        run("healthy share", f"{share:.0%}", share=share)
    for width in (3, 5, 7):
        run("smoothing", f"{width} cycles", width=width)
    for percentile in (98, 99, 99.5):
        run("percentile", f"p{percentile}", percentile=percentile)
    return pd.DataFrame(rows)


def contribution_table(data: Benchmark, pca: PCA, detections: pd.DataFrame) -> pd.Series:
    """Mean share of each sensor in T² during the ten cycles after the first anomalous one."""
    shares = []
    for unit, event in detections.dropna().iterrows():
        engine = data.held_out[data.held_out["unit"] == unit]
        after = engine[engine["cycle"].between(event["onset"] + 1, event["onset"] + 10)]
        if len(after):
            parts = t2_contributions(pca, data.scaled(after)).sum(axis=0)
            shares.append(100 * parts / parts.sum())
    return pd.Series(np.mean(shares, axis=0), index=SENSOR_NAMES).sort_values(ascending=False)


def plot_leads(detections: dict[str, pd.DataFrame], folder: Path) -> None:
    names = [name for name in detections if "FD002" not in name][::-1]
    figure, axis = plt.subplots(figsize=(9, 5), layout="constrained")
    jitter = np.random.default_rng(0)
    for row, name in enumerate(names):
        leads = detections[name]["lead"].dropna()
        axis.scatter(leads, row + jitter.uniform(-0.18, 0.18, len(leads)), s=26, color=BLUE, alpha=0.6, lw=0)
        axis.plot([leads.median()] * 2, [row - 0.32, row + 0.32], color=INK, lw=2)
        axis.text(1.01, row, f"{len(leads)}/{len(detections[name])}", transform=axis.get_yaxis_transform(), va="center")
    axis.axvline(FALSE_ALARM_RUL, color=RUST, ls="--", lw=1.2)
    axis.text(FALSE_ALARM_RUL - 1, len(names) - 0.45, "False alarm beyond this point", color=INK, ha="right", fontsize=9)
    axis.set(yticks=range(len(names)), yticklabels=names, xlim=(0, None),
             xlabel="Cycles left before the failure when the alarm sounds. The line marks the median")
    axis.grid(axis="y", visible=False)
    figure.savefig(folder / "detection-lead.png")
    plt.close(figure)


def plot_engine(scores: pd.DataFrame, threshold: float, detections: pd.DataFrame, unit: int, folder: Path) -> None:
    engine, event = scores[scores["unit"] == unit], detections.loc[unit]
    figure, axis = plt.subplots(figsize=(9, 3.8), layout="constrained")
    axis.plot(engine["cycle"], engine["raw"], color=GREY, lw=0.9, label="T² of each cycle")
    axis.plot(engine["cycle"], engine["smooth"], color=BLUE, lw=2, label="Average of the last five cycles")
    axis.axhline(threshold, color=RUST, ls="--", lw=1.3, label="Threshold, 99 % of the healthy cycles")
    axis.axvline(event["cycle"], color=INK, lw=1.3, label=f"Alarm, {event['lead']:.0f} cycles before the failure")
    axis.set(xlabel=f"Flight cycle of engine {unit}", ylabel="Hotelling's T²", ylim=(0, None))
    axis.legend(loc="upper left")
    figure.savefig(folder / "engine-replay.png")
    plt.close(figure)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--web", type=Path, help="folder that receives model.json for the live page")
    args = parser.parse_args()
    torch.set_num_threads(2)
    results, figures = HERE / "results", HERE / "figures"
    results.mkdir(exist_ok=True)
    figures.mkdir(exist_ok=True)

    data = Benchmark.fd001()
    windows = np.concatenate([sliding_windows(data.scaled(e)) for _, e in data.healthy.groupby("unit")])
    print(f"{len(data.healthy)} healthy cycles, {len(windows)} windows, {data.held_out['unit'].nunique()} held-out engines")
    detectors, pca = fit_detectors(data.scaled(data.healthy), windows)

    scores, thresholds, detections = {}, {}, {}
    for name, detector in detectors.items():
        reference = score_engines(data.healthy, data.scaled, detector)["raw"].dropna()
        thresholds[name] = float(np.percentile(reference, PERCENTILE))
        scores[name] = score_engines(data.held_out, data.scaled, detector)
        detections[name] = detect(scores[name], thresholds[name])
        if name == BEST:
            healthy_scores = reference.to_numpy()
    for name, run in {
        "GP per engine, Ps30": lambda: gaussian_process.personalised(data.healthy, data.held_out),
        "GP experts, Ps30 (FD002)": gaussian_process.mixture_fd002,
    }.items():
        scores[name], thresholds[name] = run()
        detections[name] = detect(scores[name], thresholds[name])

    table = pd.DataFrame({name: summarise(detections[name], thresholds[name]) for name in detections}).T
    table.index.name = "detector"
    table.to_csv(results / "detectors.csv", float_format="%.6g")
    pd.DataFrame({name: d["lead"] for name, d in detections.items() if "FD002" not in name}).to_csv(
        results / "lead_per_engine.csv", float_format="%.0f")
    ablations().to_csv(results / "ablations.csv", index=False, float_format="%.6g")
    shares = contribution_table(data, pca, detections[BEST])
    shares.rename(index=lambda s: SENSORS[s][0]).rename_axis("sensor").rename("share_percent").to_csv(
        results / "contributions.csv", float_format="%.3f")

    plt.rcParams.update({
        "font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
        "grid.alpha": 0.18, "axes.edgecolor": INK, "legend.frameon": False, "savefig.dpi": 170,
    })
    plot_leads(detections, figures)
    median_unit = (detections[BEST]["lead"] - detections[BEST]["lead"].median()).abs().idxmin()
    plot_engine(scores[BEST], thresholds[BEST], detections[BEST], median_unit, figures)

    path = HERE / "node-red" / "pca_t2_fd001.onnx"
    export_onnx(path, data, pca, thresholds[BEST])
    parity = onnx_parity(path, data, scores[BEST]["raw"].to_numpy())
    if args.web:
        order = table.drop(index="GP experts, Ps30 (FD002)").sort_values(
            ["detected", "median_lead"], ascending=False).index
        export_web(args.web, data, pca, healthy_scores, scores[BEST], {n: detections[n] for n in order})

    print(table[["threshold", "detected", "engines", "median_lead", "lead_q1", "lead_q3", "false_alarms"]].to_string())
    print(shares.head(5).to_string())
    print(f"Two components keep {pca.explained_variance_ratio_.sum():.1%} of the variance")
    print(f"Largest difference between ONNX Runtime and scikit-learn: {parity:.2e}")


if __name__ == "__main__":
    main()
