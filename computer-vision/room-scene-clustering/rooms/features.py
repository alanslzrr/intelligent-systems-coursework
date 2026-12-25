"""Three ways to describe a photo, from raw pixels to a pretrained network."""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageFile, ImageOps

ImageFile.LOAD_TRUNCATED_IMAGES = True
EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".gif", ".webp"}


def find_images(folder: Path) -> tuple[list[Path], np.ndarray]:
    """Images in a stable order, and the name of their folder, which is only used to evaluate."""
    paths = [p for p in sorted(folder.glob("*/*")) if p.suffix.lower() in EXTENSIONS and is_readable(p)]
    if not paths:
        raise SystemExit(f"No images in {folder}. It needs one subfolder per type of room.")
    return paths, np.array([p.parent.name for p in paths])


def is_readable(path: Path) -> bool:
    try:
        with Image.open(path) as image:
            image.verify()
        return True
    except (OSError, ValueError, SyntaxError):
        return False


def open_rgb(path: Path) -> Image.Image:
    """The orientation saved by the camera is applied, because a rotated room changes every descriptor."""
    with Image.open(path) as image:
        return ImageOps.exif_transpose(image).convert("RGB")


def pixels(path: Path) -> np.ndarray:
    """A 32x32 thumbnail as a plain vector."""
    return np.asarray(open_rgb(path).resize((32, 32), Image.Resampling.BILINEAR), dtype=np.float32).ravel() / 255


def colour_and_texture(path: Path) -> np.ndarray:
    """HSV histograms, local binary patterns and co-occurrence statistics."""
    from skimage.color import rgb2gray, rgb2hsv
    from skimage.feature import graycomatrix, graycoprops, local_binary_pattern

    image = np.asarray(open_rgb(path).resize((224, 224), Image.Resampling.BILINEAR), dtype=np.float32) / 255
    hsv = rgb2hsv(image)
    colour = [np.histogram(hsv[..., channel], bins=32, range=(0, 1))[0] / hsv[..., 0].size for channel in range(3)]
    gray = (rgb2gray(image) * 255).astype(np.uint8)
    patterns = local_binary_pattern(gray, 24, 3, method="uniform")
    texture = np.histogram(patterns, bins=26, range=(0, 26))[0] / gray.size
    matrix = graycomatrix(gray, [1, 2, 4], [0, np.pi / 4, np.pi / 2, 3 * np.pi / 4], symmetric=True, normed=True)
    statistics = [
        graycoprops(matrix, name).ravel()
        for name in ("contrast", "dissimilarity", "homogeneity", "energy", "correlation", "ASM")
    ]
    return np.concatenate([*colour, texture, *statistics]).astype(np.float32)


def resnet_embeddings(paths: list[Path], batch: int = 64) -> np.ndarray:
    """The 2,048 numbers before the classifier of a ResNet-50 trained on ImageNet, with unit length."""
    import torch
    from torchvision.models import ResNet50_Weights, resnet50

    weights = ResNet50_Weights.IMAGENET1K_V2
    network = resnet50(weights=weights)
    network.fc = torch.nn.Identity()
    device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
    network.eval().to(device)
    prepare = weights.transforms()
    parts = []
    with torch.inference_mode(), ProcessPoolExecutor() as pool:
        for start in range(0, len(paths), batch):
            images = pool.map(open_small, paths[start:start + batch])
            parts.append(network(torch.stack([prepare(image) for image in images]).to(device)).cpu().numpy())
    features = np.concatenate(parts)
    return features / np.linalg.norm(features, axis=1, keepdims=True)


def open_small(path: Path) -> Image.Image:
    """Decode in a worker process and send back a small image."""
    image = open_rgb(path)
    scale = 232 / min(image.size)
    return image.resize([max(232, round(side * scale)) for side in image.size], Image.Resampling.BILINEAR)


def extract(name: str, paths: list[Path], cache: Path) -> np.ndarray:
    """Compute one feature set, or load it if it was computed for the same number of images."""
    file = cache / f"{name}.npy"
    if file.exists() and len(features := np.load(file)) == len(paths):
        return features
    if name == "resnet50":
        features = resnet_embeddings(paths)
    else:
        with ProcessPoolExecutor() as pool:
            features = np.stack(list(pool.map({"pixels": pixels, "handcrafted": colour_and_texture}[name], paths, chunksize=32)))
    cache.mkdir(parents=True, exist_ok=True)
    np.save(file, features)
    return features
