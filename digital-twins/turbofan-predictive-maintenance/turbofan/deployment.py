"""Export the chosen detector to ONNX for Node-RED and to JSON for the browser."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import onnx
import pandas as pd
from onnx import TensorProto, helper, numpy_helper
from sklearn.decomposition import PCA

from .data import SENSOR_NAMES, SENSORS
from .protocol import PERSISTENCE, SMOOTHING, Benchmark


def export_onnx(path: Path, benchmark: Benchmark, pca: PCA, threshold: float) -> None:
    """Raw readings in, T² out. The alarm rule travels in the model as a second output."""
    whitening = pca.components_.T / np.sqrt(pca.explained_variance_)
    constants = {
        "mean": benchmark.scaler.mean_, "scale": benchmark.scaler.scale_,
        "centre": pca.mean_, "whitening": whitening, "axis": np.array([1], dtype=np.int64),
        "rule": np.array([threshold, SMOOTHING, PERSISTENCE], dtype=np.float64),
    }
    nodes = [
        helper.make_node("Sub", ["sensors", "mean"], ["shifted"]),
        helper.make_node("Div", ["shifted", "scale"], ["scaled"]),
        helper.make_node("Sub", ["scaled", "centre"], ["centred"]),
        helper.make_node("MatMul", ["centred", "whitening"], ["components"]),
        helper.make_node("Mul", ["components", "components"], ["squares"]),
        helper.make_node("ReduceSum", ["squares", "axis"], ["t2"], keepdims=0),
        helper.make_node("Identity", ["rule"], ["alarm_rule"]),
    ]
    graph = helper.make_graph(
        nodes, "turbofan_pca_t2",
        [helper.make_tensor_value_info("sensors", TensorProto.DOUBLE, ["cycles", len(SENSOR_NAMES)])],
        [helper.make_tensor_value_info("t2", TensorProto.DOUBLE, ["cycles"]),
         helper.make_tensor_value_info("alarm_rule", TensorProto.DOUBLE, [3])],
        [numpy_helper.from_array(value, name) for name, value in constants.items()],
    )
    model = helper.make_model_gen_version(graph, opset_imports=[helper.make_opsetid("", 13)])
    helper.set_model_props(model, {
        "sensor_order": ",".join(SENSOR_NAMES), "alarm_rule": "threshold,smoothing,persistence",
    })
    onnx.checker.check_model(model)
    path.parent.mkdir(exist_ok=True)
    onnx.save(model, path)


def onnx_parity(path: Path, benchmark: Benchmark, expected: np.ndarray) -> float:
    """Largest difference between the exported model and scikit-learn on the held-out engines."""
    import onnxruntime as ort

    session = ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])
    scores, _ = session.run(None, {"sensors": benchmark.held_out[SENSOR_NAMES].to_numpy(dtype=np.float64)})
    return float(np.abs(scores - expected).max())


def export_web(
    folder: Path, benchmark: Benchmark, pca: PCA, healthy_scores: np.ndarray,
    held_out_scores: pd.DataFrame, detections: dict[str, pd.DataFrame],
) -> None:
    def digits(values, precision: int = 9) -> list[float]:
        return [float(f"{v:.{precision}g}") for v in np.ravel(values)]

    percentiles = np.r_[np.arange(90, 99.95, 0.1), 99.95]
    document = {
        "sensors": [
            {"id": s, "symbol": symbol, "name": name, "unit": unit, "part": part}
            for s, (symbol, name, unit, part) in SENSORS.items()
        ],
        "mean": digits(benchmark.scaler.mean_), "scale": digits(benchmark.scaler.scale_),
        "centre": digits(pca.mean_), "components": [digits(row) for row in pca.components_],
        "variance": digits(pca.explained_variance_),
        "percentiles": [round(float(p), 2) for p in percentiles],
        "thresholds": digits(np.percentile(healthy_scores, percentiles), 7),
        "engines": [
            {
                "unit": int(unit), "life": int(engine["cycle"].max()),
                "values": digits(engine[SENSOR_NAMES].to_numpy(), 7),
            }
            for unit, engine in benchmark.held_out.groupby("unit")
        ],
        "leads": {
            name: [None if np.isnan(v) else int(v) for v in table["lead"]] for name, table in detections.items()
        },
        "check": digits(held_out_scores["raw"].iloc[:50]),
    }
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "model.json").write_text(
        json.dumps(document, separators=(",", ":"), ensure_ascii=False) + "\n", encoding="utf-8"
    )
