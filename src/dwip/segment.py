"""Threshold segmentation and morphology.

The classes here are intensity classes, not anatomy: the code separates dark,
mid and bright pixels and reports how much of the frame each one covers. No
anatomical or diagnostic meaning is attached to them.
"""

from __future__ import annotations

import numpy as np
from skimage import filters, morphology

from .metrics import as_float


def otsu_mask(image) -> tuple[np.ndarray, float]:
    """Binary mask of everything above Otsu's threshold, plus that threshold."""
    array = as_float(image)
    threshold = float(filters.threshold_otsu(array))
    return array > threshold, threshold


def multiotsu_classes(image, classes: int = 3) -> tuple[np.ndarray, list[float]]:
    """Split the image into ``classes`` intensity bands with multi-level Otsu.

    Returns the label image (0 = darkest band) and the thresholds between bands.
    """
    array = as_float(image)
    thresholds = filters.threshold_multiotsu(array, classes=classes)
    labels = np.digitize(array, thresholds)
    return labels, [float(t) for t in thresholds]


def class_fractions(labels: np.ndarray, classes: int = 3) -> list[float]:
    """Fraction of the frame covered by each intensity band."""
    counts = np.bincount(labels.ravel(), minlength=classes)[:classes]
    total = counts.sum()
    return [float(c) / float(total) if total else 0.0 for c in counts]


def clean_mask(mask: np.ndarray, min_size: int = 32) -> np.ndarray:
    """Remove specks and close single-pixel gaps."""
    cleaned = morphology.remove_small_objects(mask.astype(bool), min_size=min_size)
    cleaned = morphology.binary_closing(cleaned, morphology.disk(1))
    return morphology.remove_small_holes(cleaned, area_threshold=min_size)
