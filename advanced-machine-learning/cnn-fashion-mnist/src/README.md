# Source code

The package `fashion` is installed with `pip install -e .` from the project folder.

| Module | Purpose |
| --- | --- |
| `model.py` | Network definition |
| `labels.py` | Names of the ten classes |
| `preprocess.py` | Conversion of external images to the format of the dataset |
| `train.py` | Training, validation, checkpoint selection and test evaluation |
| `export_onnx.py` | Export of the best checkpoint to ONNX |
| `infer_onnx.py` | Inference with ONNX Runtime |
| `sanity_onnx.py` | Checks of the exported model |
| `webcam_app.py` | Classification of webcam frames |
