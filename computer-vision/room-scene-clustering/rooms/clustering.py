"""Reduce, cluster and score. The labels never take part in the choice of a run."""

from __future__ import annotations

from collections.abc import Iterator

import numpy as np
from scipy.optimize import linear_sum_assignment
from sklearn.cluster import DBSCAN, AgglomerativeClustering, KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score, silhouette_score
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler

SEED = 42
CLUSTERS = range(6, 15)
SEEDS = (13, 27, 42)
MAX_NOISE = 0.60


def reduce(name: str, features: np.ndarray) -> np.ndarray:
    """PCA to 128 dimensions at most. The embeddings already share a scale; the others do not."""
    if name != "resnet50":
        features = StandardScaler().fit_transform(features)
    reduced = PCA(min(128, *features.shape), random_state=SEED).fit(features)
    kept = int(np.searchsorted(reduced.explained_variance_ratio_.cumsum(), 0.95)) + 1
    return reduced.transform(features)[:, :kept].astype(np.float32)


def runs(x: np.ndarray) -> Iterator[tuple[str, dict, np.ndarray]]:
    """Every configuration of the three algorithms."""
    for k in CLUSTERS:
        for seed in SEEDS:
            yield "K-means", {"k": k, "seed": seed}, KMeans(k, n_init=20, max_iter=500, random_state=seed).fit_predict(x)
    for k in CLUSTERS:
        yield "Agglomerative", {"k": k}, AgglomerativeClustering(k, linkage="ward").fit_predict(x)
    for neighbours in (5, 10, 15):
        distances = NearestNeighbors(n_neighbors=neighbours).fit(x).kneighbors(x)[0][:, -1]
        for quantile in (0.85, 0.90, 0.925, 0.95, 0.975):
            radius = float(np.quantile(distances, quantile))
            labels = DBSCAN(eps=radius, min_samples=neighbours, n_jobs=-1).fit_predict(x)
            yield "DBSCAN", {"min_samples": neighbours, "quantile": quantile}, labels


def internal_scores(x: np.ndarray, labels: np.ndarray) -> dict[str, float]:
    """What can be known without labels. DBSCAN marks noise with -1."""
    grouped = labels != -1
    clusters, sizes = np.unique(labels[grouped], return_counts=True)
    scores = {
        "clusters": len(clusters), "noise": float(1 - grouped.mean()),
        "largest": float(sizes.max() / len(labels)) if len(sizes) else 0.0, "silhouette": np.nan,
    }
    rng = np.random.default_rng(SEED)
    sample = rng.permutation(np.flatnonzero(grouped))[:3000]
    # When one cluster holds nearly everything, a sample can miss the others: there is no structure to score.
    if len(sample) and 2 <= len(np.unique(labels[sample])) < len(sample):
        scores["silhouette"] = float(silhouette_score(x[sample], labels[sample]))
    return scores


def is_usable(scores: dict) -> bool:
    return scores["clusters"] >= 2 and scores["noise"] <= MAX_NOISE and not np.isnan(scores["silhouette"])


def match(truth: np.ndarray, labels: np.ndarray) -> tuple[np.ndarray, dict[int, str]]:
    """Name each cluster after one type of room, one to one, with the largest total agreement.

    Clusters left without a partner take their most frequent room. Noise has no name.
    """
    rooms, codes = np.unique(truth, return_inverse=True)
    clusters = np.unique(labels[labels != -1])
    table = np.array([np.bincount(codes[labels == c], minlength=len(rooms)) for c in clusters])
    names = {int(c): str(rooms[row.argmax()]) for c, row in zip(clusters, table)}
    names |= {int(clusters[i]): str(rooms[j]) for i, j in zip(*linear_sum_assignment(-table))}
    return np.array([names.get(int(label), "noise") for label in labels]), names


def external_scores(truth: np.ndarray, labels: np.ndarray) -> dict[str, float]:
    """Agreement with the folders, measured after the clustering is done. Noise counts as an error."""
    return {
        "nmi": float(normalized_mutual_info_score(truth, labels)), "ari": float(adjusted_rand_score(truth, labels)),
        "accuracy": float((match(truth, labels)[0] == truth).mean()),
    }
