# Fashion-MNIST Classification with a CNN and ONNX

Convolutional neural network that classifies 28 x 28 greyscale images of clothing into ten classes, trained with PyTorch and exported to ONNX for inference without PyTorch. The model has 421,642 parameters and reaches a test accuracy of 0.9255, against 0.10 for chance. The project uses Python, PyTorch, torchvision, ONNX, ONNX Runtime, OpenCV and pytest.

![Two line charts over 20 epochs: training accuracy rises to 0.955 while validation accuracy levels off near 0.93, and validation loss stops decreasing after epoch 12](../evaluation/figures/fashion_mnist_training.png)

*Training and validation curves drawn from `artifacts/metrics.json`. The validation loss reaches its minimum at epoch 12 while the training loss continues to fall, which indicates overfitting in the last epochs.*

## Results

| Data | Images | Accuracy |
| --- | ---: | ---: |
| Training, epoch 20 | 54,000 | 0.9553 |
| Validation, best epoch (20) | 6,000 | 0.9340 |
| **Test** | 10,000 | **0.9255** |
| Chance, balanced classes | | 0.1000 |

The checkpoint with the best validation accuracy is the one evaluated on the test set. The training accuracy is measured during the epoch, with dropout active. Source: `artifacts/metrics.json`.

## Method

```mermaid
flowchart LR
    input["Image<br/>1 x 28 x 28"] --> c1["Conv 3x3, 32<br/>ReLU, max pooling"]
    c1 --> c2["Conv 3x3, 64<br/>ReLU, max pooling"]
    c2 --> fc["Fully connected, 128<br/>ReLU, dropout 0.5"]
    fc --> out["10 classes"]
    out --> best["Best checkpoint<br/>best.pt"]
    best --> onnx["model.onnx"]
    onnx --> runtime["ONNX Runtime<br/>images and webcam"]
```

- **Training.** Adam with a learning rate of 0.001, batches of 64 images and 20 epochs. The official training set is divided into 54,000 training and 6,000 validation images.
- **Export.** `export_onnx.py` writes the network to one ONNX file. A parity test compares its outputs with those of PyTorch.
- **Inference.** `infer_onnx.py` and `webcam_app.py` apply the same preprocessing as the training data to external images.

## Repository structure

| Path | Content |
| --- | --- |
| [`src/fashion/`](src/) | Model, training, export, preprocessing and inference |
| [`tests/`](tests/) | Preprocessing and PyTorch-ONNX parity tests |
| [`artifacts/`](artifacts/) | Training metrics and generated files |
| `Fashion-MNIST-CNN-SalazarAlan.pdf` | Project report |

## Getting started

The package must be installed in editable mode, because the scripts and tests import `fashion`.

```bash
cd advanced-machine-learning/cnn-fashion-mnist
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .

python -m pytest tests/test_preprocess.py    # 13 tests, no trained model needed
python -m fashion.train --epochs 20          # downloads the dataset, writes artifacts/checkpoints/best.pt
python -m fashion.export_onnx                # writes artifacts/model.onnx
python -m pytest                             # adds the parity test
python -m fashion.sanity_onnx                # checks the exported model
python -m fashion.webcam_app                 # requires a webcam
```

The exported model is not included in the repository, so training and export must run before the last three commands. Training overwrites `artifacts/metrics.json`.

## Limitations

- The model is trained on centred catalogue images with a uniform background. The report describes a pullover shown to the webcam that was recognised with a confidence of only 35.9%.
- The results come from one training run without a fixed comparison against other architectures.
- `artifacts/model.onnx.data` belongs to an earlier export whose graph file was not kept. It cannot be loaded.

## Context and authorship

Assignment 1 of the Advanced Machine Learning course, Universidad Intercontinental de la Empresa (UIE), February 2026. Report signed by Alan Ariel Salazar. The Fashion-MNIST dataset was published by Zalando Research.

## Licence

The code is distributed under the [MIT License](../../LICENSE) of the repository. The dataset keeps its own terms.
