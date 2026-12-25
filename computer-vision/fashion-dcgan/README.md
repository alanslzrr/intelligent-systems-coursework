# Fashion DCGAN

Generative adversarial networks are known for failing in silence: the loss looks reasonable while the images are all the same. This project comes from the need to train one with evidence of what is happening at each epoch. It generates images of clothes from random noise and measures, during the whole training, the quality of the images and the balance between the two networks.

After 50 epochs on Fashion-MNIST, the Fréchet Inception Distance falls from 49.4 at epoch 5 to **17.2**, without mode collapse and in 32 minutes on a laptop.

![Images generated from the same noise at three epochs: the garments go from blurred to clear, and most positions keep the same kind of garment](figures/samples.png)

*Each position uses the same noise in the three grids, so the changes come only from the training.*

## Results

![FID, losses and accuracy of the discriminator along the 50 epochs](figures/training.png)

| Measure | Value |
| --- | ---: |
| FID at epoch 5 | 49.4 |
| FID at epoch 25 | 22.1 |
| **FID at epoch 50** | **17.2** |
| Best FID | 17.2, epoch 50 |
| Parameters of the generator | 2,305,473 |
| Parameters of the discriminator | 213,249 |

- **Balance.** The loss of the discriminator goes to 0.674, close to ln 2 = 0.693, the value of a discriminator that cannot tell the images apart. Its loss includes the effect of label smoothing.
- **Accuracy.** At the end it recognises 76 % of the generated images but only 37 % of the real ones as real: it has become suspicious of everything, which is a sign that the generated images resemble the real ones.
- **Progress.** Most of the improvement comes in the first 30 epochs. Between epochs 35 and 45 the FID goes back from 18.2 to 19.8 before the final value, so a single measurement does not tell when to stop.
- **Stability.** The norm of the gradients falls slowly and never explodes or vanishes.

## Method

```mermaid
flowchart LR
    noise[Noise<br/>100 values] --> g[Generator<br/>linear, 2 transposed<br/>convolutions, convolution]
    g --> fake[Generated image<br/>28 × 28]
    data[Fashion-MNIST] --> real[Real image<br/>28 × 28]
    fake --> d[Discriminator<br/>2 convolutions<br/>and dropout]
    real --> d
    d --> loss[Binary cross-entropy]
    loss -. gradients .-> g
    loss -. gradients .-> d
```

1. **Architecture.** The one of [DCGAN](https://arxiv.org/abs/1511.06434): strided convolutions instead of pooling, batch normalisation, ReLU in the generator and LeakyReLU in the discriminator.
2. **Training.** Adam with a rate of 0.0002 and β₁ = 0.5. The real label is 0.9 instead of 1, so that the discriminator does not become overconfident.
3. **Evaluation.** Every five epochs, FID between 5,000 real and 5,000 generated images, always from the same noise. The Inception network runs on the GPU and the statistics on the CPU in double precision, because the Apple GPU does not support it.

## Repository structure

```text
fashion-dcgan/
├── dcgan/
│   ├── models.py       Generator and discriminator
│   ├── training.py     Adversarial step and its measurements
│   └── fid.py          Fréchet Inception Distance
├── train.py            Training with periodic evaluation
├── plot.py             Figures
├── tests/              4 tests
├── results/            History, summary and grids of images
└── figures/            Training curves and samples
```

## Getting started

Requirements: Python 3.12. The dataset (30 MB) and the Inception weights used by the FID (91 MB) are downloaded the first time.

```bash
cd computer-vision/fashion-dcgan
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python train.py --epochs 1 --images 2560 --fid-images 256 --output quick  # quick check
python train.py
python plot.py
python -m pytest
```

It uses CUDA or the Apple GPU if they are available, and the CPU otherwise.

## Limitations

- FID with 5,000 images is higher than with the usual 50,000, so the values compare epochs of this training and not other publications.
- The Inception network was trained on colour photographs. On small grey images, repeated in three channels, FID is an indirect measure.
- The type of garment cannot be chosen, because the network does not receive the class.
- One training with one random seed.

## Context and authorship

Academic project by Alan Salazar, spring 2026.

## Licence

The code is distributed under the [MIT License](../../LICENSE) of the repository. [Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist) is published by Zalando Research under the MIT License.
