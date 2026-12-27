"""Contrast enhancement: histogram methods, stretching, gamma and gray-level slicing."""

from __future__ import annotations

import numpy as np
from skimage import exposure

from .metrics import as_float


def histogram_equalization(image) -> np.ndarray:
    """Global histogram equalization: spreads the intensities over the full range."""
    return as_float(exposure.equalize_hist(as_float(image)))


def clahe(image, clip_limit: float = 0.01, kernel_size: int | None = None) -> np.ndarray:
    """Contrast-limited adaptive histogram equalization.

    ``clip_limit`` caps how much any one histogram bin may be boosted, which is
    what stops flat areas such as air from being amplified into noise.
    """
    array = as_float(image)
    tiles = kernel_size if kernel_size is not None else max(4, min(array.shape) // 8)
    return as_float(
        exposure.equalize_adapthist(array, kernel_size=tiles, clip_limit=clip_limit)
    )


def contrast_stretch(image, low_percentile: float = 1.0, high_percentile: float = 99.0) -> np.ndarray:
    """Linear stretch between two intensity percentiles."""
    array = as_float(image)
    low, high = np.percentile(array, [low_percentile, high_percentile])
    if high <= low:
        return array
    return np.clip((array - low) / (high - low), 0.0, 1.0)


def gamma_correct(image, gamma: float = 0.7) -> np.ndarray:
    """Power-law mapping; ``gamma`` below 1 lifts the darker end."""
    return np.clip(as_float(image) ** gamma, 0.0, 1.0)


def gray_level_slice(image, low: float = 0.35, high: float = 0.75, background: float = 0.25) -> np.ndarray:
    """Highlight one band of intensities and dim the rest.

    Pixels inside ``[low, high]`` keep their value; everything outside is
    multiplied by ``background``.
    """
    array = as_float(image)
    inside = (array >= low) & (array <= high)
    return np.where(inside, array, array * background)
