# Assignment 1

This assignment implements a full CNN workflow for Fashion-MNIST, including training, export to ONNX, inference validation, and test coverage.

## Contents

- `src/fashion/`: training, preprocessing, model definition, export/inference scripts, and webcam app.
- `tests/`: preprocessing and ONNX parity tests.
- `artifacts/`: generated checkpoints and ONNX outputs.
- `Fashion-MNIST-CNN-SalazarAlan.pdf`: assignment report.

## How I worked

The implementation was done in Python with PyTorch, then validated with ONNX parity checks to confirm that exported inference matches the original model behavior.
