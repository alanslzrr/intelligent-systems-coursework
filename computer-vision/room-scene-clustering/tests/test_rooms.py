import numpy as np
import pytest
from PIL import Image

from rooms.clustering import external_scores, internal_scores, is_usable, match, reduce
from rooms.features import colour_and_texture, find_images, pixels


@pytest.fixture
def folder(tmp_path):
    for room, colour in (("bathroom", "red"), ("kitchen", "green")):
        (tmp_path / room).mkdir()
        Image.new("RGB", (40, 30), colour).save(tmp_path / room / "a.JPG")
    (tmp_path / "kitchen" / "broken.jpg").write_bytes(b"not an image")
    (tmp_path / "kitchen" / "notes.txt").write_text("ignored")
    return tmp_path


def test_unreadable_files_are_skipped(folder):
    paths, truth = find_images(folder)
    assert [p.name for p in paths] == ["a.JPG", "a.JPG"]
    assert truth.tolist() == ["bathroom", "kitchen"]


def test_descriptor_sizes(folder):
    path = find_images(folder)[0][0]
    assert pixels(path).shape == (32 * 32 * 3,)
    descriptor = colour_and_texture(path)
    assert descriptor.shape == (3 * 32 + 26 + 6 * 12,)
    assert descriptor[:32].sum() == pytest.approx(1)


def test_clusters_are_named_one_to_one():
    truth = np.array(["a"] * 6 + ["b"] * 4)
    labels = np.array([0, 0, 0, 0, 1, 1, 1, 1, 1, 1])
    predicted, names = match(truth, labels)
    assert names == {0: "a", 1: "b"}
    assert (predicted == truth).mean() == pytest.approx(0.8)


def test_extra_clusters_and_noise():
    truth = np.array(["a", "a", "a", "a", "b", "b"])
    labels = np.array([0, 0, 1, -1, 2, 2])
    predicted, names = match(truth, labels)
    assert names == {0: "a", 1: "a", 2: "b"}
    assert predicted[3] == "noise"
    assert external_scores(truth, labels)["accuracy"] == pytest.approx(5 / 6)


@pytest.mark.parametrize("labels", [np.full(50, -1), np.zeros(50, dtype=int)])
def test_runs_without_structure_are_not_usable(labels):
    x = np.random.default_rng(0).normal(size=(50, 4))
    assert not is_usable(internal_scores(x, labels))


def test_silhouette_when_the_sample_misses_the_small_cluster():
    labels = np.zeros(20_000, dtype=int)
    labels[0] = 1
    scores = internal_scores(np.random.default_rng(0).normal(size=(20_000, 2)), labels)
    assert scores["clusters"] == 2


def test_reduction_keeps_95_percent_of_the_variance():
    rng = np.random.default_rng(0)
    base = rng.normal(size=(300, 2)) @ rng.normal(size=(2, 10)) + rng.normal(size=(300, 10)) * 1e-3
    assert reduce("handcrafted", base).shape == (300, 2)
