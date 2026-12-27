"""Reading and writing images as single-channel float arrays in [0, 1]."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image


def to_float(image) -> np.ndarray:
    """Return an array of floats in [0, 1], whatever came in."""
    array = np.asarray(image, dtype=np.float64)
    if array.size and array.max() > 1.0:
        array = array / 255.0
    return np.clip(array, 0.0, 1.0)


def load_gray(path: str | Path, crop: bool = True, margin: int = 4,
              max_side: int | None = None) -> np.ndarray:
    """Load an image as one grayscale channel in [0, 1].

    ``crop`` trims the empty border around the scan, which every sample here
    carries, so the measurements describe the anatomy rather than the padding.
    ``max_side`` shrinks the longest side to that many pixels, for case images
    that are far larger than the samples.
    """
    with Image.open(path) as handle:
        gray = handle.convert("L")
        array = to_float(np.asarray(gray))
    if crop:
        array = crop_foreground(array, margin=margin)
    if max_side is not None and max(array.shape) > max_side:
        scale = max_side / max(array.shape)
        height = max(1, int(round(array.shape[0] * scale)))
        width = max(1, int(round(array.shape[1] * scale)))
        eight_bit = Image.fromarray((array * 255.0).round().astype(np.uint8), mode="L")
        array = to_float(np.asarray(eight_bit.resize((width, height), Image.LANCZOS)))
    return array


def crop_foreground(image: np.ndarray, margin: int = 4, threshold: float = 0.02) -> np.ndarray:
    """Crop to the bounding box of everything brighter than ``threshold``."""
    mask = image > threshold
    if not mask.any():
        return image
    rows = np.where(mask.any(axis=1))[0]
    cols = np.where(mask.any(axis=0))[0]
    r0 = max(int(rows[0]) - margin, 0)
    r1 = min(int(rows[-1]) + margin + 1, image.shape[0])
    c0 = max(int(cols[0]) - margin, 0)
    c1 = min(int(cols[-1]) + margin + 1, image.shape[1])
    return image[r0:r1, c0:c1]


def save_gray(path: str | Path, image: np.ndarray) -> Path:
    """Write a float image in [0, 1] as an 8-bit grayscale file."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    array = (to_float(image) * 255.0).round().astype(np.uint8)
    Image.fromarray(array, mode="L").save(target)
    return target
