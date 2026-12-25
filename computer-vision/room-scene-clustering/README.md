# Room Scene Clustering

Property portals, insurers and decorators receive thousands of photos that nobody has labelled. This project comes from the need to put them in order without annotating a single one: it groups 12,322 photos of homes by type of room and measures how much of the result depends on the clustering algorithm and how much on the way each photo is described.

The answer is clear. With the same algorithm, moving from raw pixels to the features of a pretrained network raises the agreement with the real rooms from 24 % to 62 %.

![Six photos closest to the centre of each of the ten clusters, with the name of the room given to each one](figures/examples.jpg)

*Photos closest to the centre of each cluster. Nine clusters are types of room. The one named "living" collects loose objects, drawings and other photos that show no room. The dataset contains resized copies, so a photo can appear twice.*

## Results

Best run of each combination, chosen without looking at the labels:

| Description of the photo | Algorithm | Clusters | NMI | ARI | Accuracy |
| --- | --- | ---: | ---: | ---: | ---: |
| **ResNet-50 features** | **K-means** | **10** | **0.555** | **0.430** | **0.617** |
| ResNet-50 features | Agglomerative | 7 | 0.495 | 0.355 | 0.480 |
| Colour and texture | Agglomerative | 6 | 0.136 | 0.059 | 0.265 |
| Colour and texture | K-means | 6 | 0.132 | 0.082 | 0.274 |
| Pixels | Agglomerative | 6 | 0.105 | 0.053 | 0.224 |
| Pixels | K-means | 6 | 0.096 | 0.060 | 0.240 |
| Any | DBSCAN | 2 | ≤ 0.035 | ≤ 0.001 | ≤ 0.130 |

With ten types of room, chance is around 0.10 in accuracy and 0 in NMI and ARI. The silhouette, which knows nothing about the labels, chose ten clusters for the best run, exactly the number of types of room.

<p align="center">
  <img src="figures/confusion.png" width="560" alt="Confusion matrix of the best run: bathrooms and dining rooms reach 85 %, and living rooms are split between the bedroom and the dining clusters">
</p>

- Bathrooms and dining rooms reach 85 %, and bedrooms and gaming rooms 77 to 78 %.
- **Living rooms have no cluster of their own.** Half are placed with the bedrooms and a third with the dining rooms, because a sofa, a rug and a window look the same in both.
- A third of the yards are placed with the terraces.
- DBSCAN finds one large group: in these spaces the density has no gaps that separate the rooms.

![Two-dimensional projection of the photos, coloured by real room and by the room given to each cluster](figures/projection.png)

## Method

```mermaid
flowchart LR
    photos[12,322 photos] --> pixels[Pixels<br/>32 × 32]
    photos --> hand[Colour and texture<br/>HSV, LBP, GLCM]
    photos --> deep[ResNet-50<br/>2,048 features]
    pixels & hand & deep --> pca[PCA<br/>up to 128 dimensions]
    pca --> algorithms[K-means, agglomerative, DBSCAN<br/>153 runs]
    algorithms --> silhouette[Best silhouette<br/>per combination]
    silhouette --> labels[Comparison with<br/>the real rooms]
```

1. **Description.** Three ways to turn a photo into numbers, from the simplest to a network trained on ImageNet and used without any further training.
2. **Clustering.** K-means and agglomerative clustering with 6 to 14 clusters, and DBSCAN with radii taken from the distances between neighbours.
3. **Choice.** The run with the best silhouette. Runs with more than 60 % of noise or a single cluster are discarded.
4. **Evaluation.** Only now do the labels appear. Each cluster takes the name of one room with the assignment that gives the largest total agreement (Hungarian algorithm).

All the runs are in [`results/runs.csv`](results/runs.csv).

## Data

[House Rooms](https://www.kaggle.com/datasets/annielu21/house-rooms) (CC0): ten folders, from bathroom to yard. The photos are not included in the repository. There are 1,058 repeated files, 634 of them in the gaming folder.

## Repository structure

```text
room-scene-clustering/
├── rooms/
│   ├── features.py      Three descriptions of a photo
│   └── clustering.py    Reduction, algorithms, choice and evaluation
├── run.py               Full comparison and figures
├── tests/               8 tests
├── figures/             Examples, confusion matrix and projection
├── results/             Every run in CSV
└── requirements.txt     Pinned dependencies
```

## Getting started

Requirements: Python 3.12 and the dataset extracted in `room-dataset/`, with one subfolder per type of room.

```bash
cd computer-vision/room-scene-clustering
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py --data room-dataset
python -m pytest
```

The features are stored in `cache/`, so only the first run has to compute them.

## Limitations

- The repeated photos were kept. In the gaming folder they make the cluster denser and easier to find.
- ResNet-50 was trained with labels, although not of rooms. The method needs no annotation of the photos, but it does benefit from that earlier work.
- The silhouette of the best run is low, 0.096: the groups are useful but they touch each other.

## Context and authorship

Academic project by Alan Salazar, spring 2026.

## Licence

The code is distributed under the [MIT License](../../LICENSE) of the repository. The photos belong to the House Rooms dataset.
