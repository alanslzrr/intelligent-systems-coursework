# CNN — Fashion-MNIST

Convolutional neural network for 10-class garment classification, trained on Fashion-MNIST and exported to ONNX for cross-runtime inference.

## Structure

```text
src/fashion/       model definition, training pipeline, preprocessing, ONNX export/inference, webcam app
tests/             preprocessing unit tests + PyTorch/ONNX parity checks
artifacts/         best checkpoint (.pt), exported model (.onnx), training metrics
```

## Key points

- Lightweight 2-block CNN built with PyTorch
- ONNX export validated against PyTorch outputs (parity tests in `tests/`)
- `webcam_app.py` runs live inference via webcam

## Run

```bash
pip install -r requirements.txt
python src/fashion/train.py
python src/fashion/export_onnx.py
python -m pytest tests/
```
