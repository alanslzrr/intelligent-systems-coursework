# quick sanity checks for an exported ONNX model
# helps catch common deployment mistakes (wrong input scaling, missing weights, etc.)

import argparse
from pathlib import Path

import numpy as np

from fashion.infer_onnx import ONNXPredictor
from fashion.labels import CLASS_NAMES


ROOT_DIR = Path(__file__).parent.parent.parent
DEFAULT_MODEL_PATH = ROOT_DIR / "artifacts" / "model.onnx"


def _topk(probabilities: np.ndarray, k: int = 3):
    idx = np.argsort(probabilities)[::-1][:k]
    return [(int(i), CLASS_NAMES[int(i)], float(probabilities[i])) for i in idx]


def _print_input_stats(x: np.ndarray):
    x_f = x.astype(np.float32, copy=False)
    print(f"input stats:")
    print(f"  shape={tuple(x.shape)}, dtype={x.dtype}")
    print(
        f"  min={float(np.min(x_f)):.4f}, max={float(np.max(x_f)):.4f}, "
        f"mean={float(np.mean(x_f)):.4f}, std={float(np.std(x_f)):.4f}"
    )

    max_val = float(np.max(x_f))
    if max_val > 1.5 and max_val <= 255.0:
        print("warning: values look like 0..255; model expects float32 scaled to 0..1")

    if x.ndim == 4 and x.shape[-1] in (1, 3) and x.shape[1] in (28, 224):
        # Common mistake: NHWC instead of NCHW.
        print("note: shape looks like NHWC; this model expects NCHW (N,1,28,28)")


def _run_and_print(predictor: ONNXPredictor, x: np.ndarray, label: str):
    pred_class, probs = predictor.predict(x)
    print(f"{label}: {CLASS_NAMES[pred_class]} ({float(probs[pred_class]) * 100:.1f}%)")
    print(f"  top-3: {_topk(probs, k=3)}")


def _maybe_scaled_variants(x: np.ndarray):
    x_f = x.astype(np.float32, copy=False)
    max_val = float(np.max(x_f))
    if max_val > 1.5 and max_val <= 255.0:
        yield "scaled (/255.0)", x_f / 255.0

    if float(np.min(x_f)) >= 0.0 and float(np.max(x_f)) <= 1.0:
        yield "inverted (1-x)", 1.0 - x_f


def main():
    parser = argparse.ArgumentParser(
        description="sanity-check an ONNX export and (optionally) a preprocessed input .npy"
    )
    parser.add_argument(
        "--model",
        type=str,
        default=str(DEFAULT_MODEL_PATH),
        help=f"path to ONNX model (default: {DEFAULT_MODEL_PATH})",
    )
    parser.add_argument(
        "--input",
        type=str,
        default=None,
        help="optional path to a .npy containing a model input array",
    )
    args = parser.parse_args()

    model_path = Path(args.model)
    predictor = ONNXPredictor(model_path)

    input_meta = predictor.session.get_inputs()[0]
    output_meta = predictor.session.get_outputs()[0]
    print("onnx session:")
    print(f"  model={model_path}")
    print(f"  input name={input_meta.name}, type={input_meta.type}, shape={input_meta.shape}")
    print(f"  output name={output_meta.name}, type={output_meta.type}, shape={output_meta.shape}")

    # Run a tiny constant-output check on synthetic inputs.
    zeros = np.zeros((1, 1, 28, 28), dtype=np.float32)
    ones = np.ones((1, 1, 28, 28), dtype=np.float32)

    logits_zeros = predictor.session.run(
        [predictor.output_name], {predictor.input_name: zeros}
    )[0][0]
    logits_ones = predictor.session.run(
        [predictor.output_name], {predictor.input_name: ones}
    )[0][0]

    max_abs_diff = float(np.max(np.abs(logits_zeros - logits_ones)))
    print(f"\nsynthetic check:")
    print(f"  max|logits(zeros) - logits(ones)| = {max_abs_diff:.6f}")
    if max_abs_diff < 1e-6:
        print("warning: model outputs look constant; weights may be missing or not loading correctly")

    for name, x in [("zeros", zeros), ("ones", ones), ("mid", zeros + 0.5)]:
        pred_class, probs = predictor.predict(x)
        print(f"  {name}: {CLASS_NAMES[pred_class]} ({float(probs[pred_class]) * 100:.1f}%)")

    # If a user provided a real input tensor, run it too.
    if args.input is not None:
        input_path = Path(args.input)
        x = np.load(str(input_path))
        print(f"\nuser input: {input_path}")
        _print_input_stats(x)

        # best-effort cast only; don't reshape silently
        if x.dtype != np.float32:
            x = x.astype(np.float32)

        if x.shape != (1, 1, 28, 28):
            print("warning: expected input shape (1, 1, 28, 28) for this model export")

        print("\ninference on provided input:")
        try:
            _run_and_print(predictor, x, "as-is")
        except Exception as e:
            print(f"error: failed to run inference on provided input: {type(e).__name__}: {e}")
            print("expected: float32 NCHW (N,1,28,28) scaled to [0,1]")
            return

        for variant_label, x_variant in _maybe_scaled_variants(x):
            try:
                _run_and_print(predictor, x_variant, variant_label)
            except Exception as e:
                print(f"{variant_label}: error: {type(e).__name__}: {e}")


if __name__ == "__main__":
    main()
