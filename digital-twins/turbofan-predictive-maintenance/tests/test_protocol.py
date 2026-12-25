import numpy as np
import pandas as pd
import pytest
from sklearn.decomposition import PCA

from rul_probe import last_windows, nasa_score, windows
from turbofan.data import SENSOR_NAMES
from turbofan.detectors import t2_contributions
from turbofan.protocol import detect, healthy_cycles, sliding_windows, smooth, split_by_engine, summarise


def engines(*lives: int) -> pd.DataFrame:
    rng = np.random.default_rng(0)
    parts = []
    for unit, life in enumerate(lives, start=1):
        part = pd.DataFrame(rng.normal(size=(life, len(SENSOR_NAMES))), columns=SENSOR_NAMES)
        parts.append(part.assign(unit=unit, cycle=np.arange(1, life + 1), rul=np.arange(life)[::-1]))
    return pd.concat(parts, ignore_index=True)


def scores(values: list[float]) -> pd.DataFrame:
    return pd.DataFrame({"unit": 1, "cycle": range(1, len(values) + 1), "rul": range(len(values))[::-1], "smooth": values})


def test_no_engine_is_in_both_parts():
    train, held_out = split_by_engine(engines(*[40] * 10))
    assert held_out["unit"].nunique() == 2
    assert not set(train["unit"]) & set(held_out["unit"])


def test_healthy_part_depends_on_each_life():
    counts = healthy_cycles(engines(100, 50), share=0.6).groupby("unit").size()
    assert counts.tolist() == [60, 30]


def test_smoothing_only_looks_back():
    values = smooth(pd.Series([0, 0, 0, 10, 0.0]), width=2)
    assert values.tolist() == [0, 0, 0, 5, 5]


def test_detection_needs_consecutive_cycles():
    detection = detect(scores([0, 9, 9, 0, 9, 9, 9, 0]), threshold=5).iloc[0]
    assert (detection["cycle"], detection["lead"], detection["confirmed_lead"]) == (5, 3, 1)
    assert detect(scores([9, 9, 0, 9, 9]), threshold=5)["lead"].isna().all()


def test_early_detections_count_as_false_alarms():
    summary = summarise(pd.DataFrame({"lead": [101.0, 100.0, 20.0, np.nan]}), threshold=1)
    assert (summary["detected"], summary["false_alarms"], summary["median_lead"]) == (3, 1, 100)


def test_contributions_add_up_to_t2():
    x = np.random.default_rng(1).normal(size=(200, 5)) @ np.random.default_rng(2).normal(size=(5, 5))
    pca = PCA(3).fit(x)
    t2 = (pca.transform(x) ** 2 / pca.explained_variance_).sum(axis=1)
    assert np.allclose(t2_contributions(pca, x).sum(axis=1), t2)


def test_windows_do_not_mix_engines():
    table = engines(35, 32)
    x, ends = windows(table, table[SENSOR_NAMES].to_numpy())
    assert len(x) == 6 + 3
    assert table["unit"].to_numpy()[ends].tolist() == [1] * 6 + [2] * 3
    assert np.array_equal(x[-1], sliding_windows(table[SENSOR_NAMES].to_numpy()[35:])[-1])
    assert table["rul"].to_numpy()[windows(table, table[SENSOR_NAMES].to_numpy(), stride=3)[1]].min() == 0


def test_short_test_engine_repeats_its_first_cycle():
    table = engines(10)
    window = last_windows(table, table[SENSOR_NAMES].to_numpy())[0]
    assert len(window) == 30
    assert np.array_equal(window[0], window[20])


def test_late_predictions_cost_more():
    assert nasa_score(np.array([20.0])) > nasa_score(np.array([-20.0])) > 0
    assert nasa_score(np.zeros(3)) == pytest.approx(0)
