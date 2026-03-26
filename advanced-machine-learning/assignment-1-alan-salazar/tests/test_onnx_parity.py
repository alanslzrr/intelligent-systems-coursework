# test that onnx runtime produces outputs close to pytorch
# this is the critical deployment check - if this fails, there's a bug somewhere

from pathlib import Path

import numpy as np
import torch
from torchvision import datasets

from fashion.export_onnx import ONNX_PATH, CHECKPOINT_PATH
from fashion.infer_onnx import ONNXPredictor
from fashion.labels import NUM_CLASSES
from fashion.model import FashionCNN
from fashion.preprocess import get_test_transform, tensor_to_numpy

# paths
ROOT_DIR = Path(__file__).parent.parent
ARTIFACTS_DIR = ROOT_DIR / "artifacts"

# tolerance for numerical differences
MAX_ABS_DIFF = 1e-3


def load_pytorch_model():
    # load pytorch model from checkpoint
    if not CHECKPOINT_PATH.exists():
        raise FileNotFoundError(
            f"Checkpoint not found: {CHECKPOINT_PATH}\n"
            f"Please run training first: python -m fashion.train"
        )
    
    model = FashionCNN(num_classes=NUM_CLASSES)
    checkpoint = torch.load(CHECKPOINT_PATH, map_location="cpu")
    model.load_state_dict(checkpoint["model_state_dict"])
    model.eval()
    
    return model


def load_test_samples(num_samples: int = 16):
    # load sample images from fashion-mnist test set
    
    test_dataset = datasets.FashionMNIST(
        root=str(ARTIFACTS_DIR / "data"),
        train=False,
        download=True,
        transform=get_test_transform()
    )
    
    images = []
    labels = []
    
    for i in range(num_samples):
        img, label = test_dataset[i]
        images.append(img)
        labels.append(label)
    
    # stack into batch
    images_tensor = torch.stack(images)
    images_numpy = tensor_to_numpy(images_tensor)
    
    return images_tensor, images_numpy, labels


def test_onnx_parity():
    # test that onnx runtime outputs match pytorch outputs
    # this is the critical test for deployment confidence
    
    print("loading models...")
    
    # check onnx model exists
    if not ONNX_PATH.exists():
        raise FileNotFoundError(
            f"onnx model not found: {ONNX_PATH}\n"
            f"please export the model first: python -m fashion.export_onnx"
        )
    
    # load pytorch model
    pytorch_model = load_pytorch_model()
    
    # load onnx model
    onnx_predictor = ONNXPredictor(ONNX_PATH)
    
    print("loading test samples...")
    
    # load test data
    images_tensor, images_numpy, labels = load_test_samples(num_samples=16)
    
    print(f"running inference on {len(labels)} samples...")
    
    # pytorch inference
    with torch.no_grad():
        pytorch_logits = pytorch_model(images_tensor).cpu().numpy()
    
    # onnx inference
    onnx_logits = onnx_predictor.session.run(
        [onnx_predictor.output_name],
        {onnx_predictor.input_name: images_numpy}
    )[0]
    
    # compare outputs
    print("\ncomparing pytorch vs onnx outputs...")
    
    abs_diff = np.abs(pytorch_logits - onnx_logits)
    max_diff = np.max(abs_diff)
    mean_diff = np.mean(abs_diff)
    
    print(f"max absolute difference: {max_diff:.6f}")
    print(f"mean absolute difference: {mean_diff:.6f}")
    print(f"tolerance threshold: {MAX_ABS_DIFF:.6f}")
    
    # check predictions match
    pytorch_preds = np.argmax(pytorch_logits, axis=1)
    onnx_preds = np.argmax(onnx_logits, axis=1)
    
    matches = np.sum(pytorch_preds == onnx_preds)
    print(f"\nprediction agreement: {matches}/{len(labels)} ({100 * matches / len(labels):.1f}%)")
    
    # detailed compArielon
    mismatches = []
    for i in range(len(labels)):
        if pytorch_preds[i] != onnx_preds[i]:
            mismatches.append({
                "sample": i,
                "pytorch_pred": int(pytorch_preds[i]),
                "onnx_pred": int(onnx_preds[i]),
                "true_label": labels[i],
            })
    
    if mismatches:
        print("\nprediction mismatches:")
        for m in mismatches:
            print(f"  sample {m['sample']}: pytorch={m['pytorch_pred']}, "
                  f"onnx={m['onnx_pred']}, true={m['true_label']}")
    
    # assert parity
    assert max_diff < MAX_ABS_DIFF, (
        f"onnx outputs differ too much from pytorch!\n"
        f"max difference: {max_diff:.6f} > threshold {MAX_ABS_DIFF:.6f}\n"
        f"this indicates a bug in export or preprocessing."
    )
    
    assert matches == len(labels), (
        f"onnx predictions don't match pytorch!\n"
        f"agreement: {matches}/{len(labels)}\n"
        f"this could indicate numerical instability or export issues."
    )
    
    print("\nonnx parity test passed")
    print("  pytorch and onnx outputs are numerically equivalent")
    print("  all predictions match")


if __name__ == "__main__":
    # run test manually
    import sys
    
    try:
        test_onnx_parity()
        print("\nall parity tests passed!")
        sys.exit(0)
    except AssertionError as e:
        print(f"\nparity test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\nerror: {type(e).__name__}: {e}")
        sys.exit(1)
