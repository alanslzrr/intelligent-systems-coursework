# export the trained pytorch model to onnx format
# onnx lets us run inference without needing all of pytorch

from pathlib import Path
import json

import torch

from fashion.labels import CLASS_NAMES
from fashion.labels import NUM_CLASSES
from fashion.model import FashionCNN

# where things are
ROOT_DIR = Path(__file__).parent.parent.parent
ARTIFACTS_DIR = ROOT_DIR / "artifacts"
CHECKPOINT_PATH = ARTIFACTS_DIR / "checkpoints" / "best.pt"
ONNX_PATH = ARTIFACTS_DIR / "model.onnx"

# export settings
OPSET_VERSION = 17
INPUT_NAME = "input"
OUTPUT_NAME = "logits"


def export_to_onnx():
    # load the trained model and export it to onnx
    
    print(f"Loading checkpoint from {CHECKPOINT_PATH}...")
    
    # load checkpoint
    if not CHECKPOINT_PATH.exists():
        raise FileNotFoundError(
            f"Checkpoint not found: {CHECKPOINT_PATH}\n"
            f"Please run training first: python -m fashion.train"
        )
    
    checkpoint = torch.load(CHECKPOINT_PATH, map_location="cpu")
    
    # create model and load weights
    model = FashionCNN(num_classes=NUM_CLASSES)
    model.load_state_dict(checkpoint["model_state_dict"])
    model.eval()  # important: switch to eval mode
    
    print(f"Model loaded (val_acc={checkpoint['val_acc']:.4f})")
    
    # create dummy input to trace the model
    dummy_input = torch.randn(1, 1, 28, 28)
    
    print(f"Exporting to ONNX (opset={OPSET_VERSION})...")
    
    # export to a single ONNX file (no external *.onnx.data weights)
    ONNX_PATH.parent.mkdir(parents=True, exist_ok=True)
    batch_dim = torch.export.Dim("batch_size")
    torch.onnx.export(
        model,
        dummy_input,
        str(ONNX_PATH),
        export_params=True,
        opset_version=OPSET_VERSION,
        do_constant_folding=True,
        dynamo=True,
        external_data=False,
        dynamic_shapes=({0: batch_dim},),
        input_names=[INPUT_NAME],
        output_names=[OUTPUT_NAME],
    )
    
    print(f"model exported to {ONNX_PATH}")
    print(f"  input: '{INPUT_NAME}' - shape (N, 1, 28, 28), dtype float32")
    print(f"  output: '{OUTPUT_NAME}' - shape (N, 10), dtype float32")

    external_data_path = Path(str(ONNX_PATH) + ".data")
    if external_data_path.exists():
        print(f"note: found old external weights at {external_data_path} (not needed for this export)")
    
    # verify the export worked
    try:
        import onnx
    except ModuleNotFoundError:
        print("onnx not installed; skipping ONNX validation/metadata")
        return

    onnx_model = onnx.load(str(ONNX_PATH))
    onnx.checker.check_model(onnx_model)

    # add a tiny bit of metadata so consumers don't guess label ordering
    meta = {p.key: p.value for p in onnx_model.metadata_props}
    meta.setdefault("fashion.class_names", json.dumps(CLASS_NAMES))
    meta.setdefault("fashion.input_format", "float32 NCHW (N,1,28,28) scaled to [0,1]")

    onnx_model.metadata_props.clear()
    onnx_model.metadata_props.extend(
        onnx.StringStringEntryProto(key=k, value=v) for k, v in meta.items()
    )
    onnx.save_model(onnx_model, str(ONNX_PATH), save_as_external_data=False)

    print("onnx model validation passed")


def main():
    # export model to onnx
    export_to_onnx()


if __name__ == "__main__":
    main()
