# Artifacts

| File | Origin | In the repository |
| --- | --- | --- |
| `metrics.json` | Loss and accuracy per epoch, best validation accuracy and test accuracy of the 20-epoch run | Yes |
| `checkpoints/best.pt` | `python -m fashion.train --epochs 20` | No |
| `model.onnx` | `python -m fashion.export_onnx`, after training | No |
| `data/` | Fashion-MNIST, downloaded by the training script | No |
