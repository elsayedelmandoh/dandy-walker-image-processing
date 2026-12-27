"""Named processing steps and the composite pipeline."""

from __future__ import annotations

import numpy as np

from . import enhance, filters
from .metrics import as_float


def full_pipeline(image) -> np.ndarray:
    """The composite used in the experiments: denoise, then local contrast, then sharpen.

    Order matters. Denoising first keeps the contrast step from amplifying grain,
    and sharpening last restores the edges the median filter softened.
    """
    array = filters.median_denoise(image, size=3)
    array = enhance.clahe(array, clip_limit=0.01)
    array = filters.unsharp_mask(array, radius=2.0, amount=1.0)
    return np.clip(array, 0.0, 1.0)


def restore(image) -> np.ndarray:
    """A fidelity-first composite: edge-preserving denoise, then a light sharpen.

    Unlike :func:`full_pipeline` this does not remap the tones, so it stays close
    to the original intensities while removing grain and restoring edges.
    """
    array = filters.bilateral_denoise(image)
    array = filters.unsharp_mask(array, radius=2.0, amount=1.0)
    return np.clip(array, 0.0, 1.0)


METHODS = {
    "median-3": lambda image: filters.median_denoise(image, size=3),
    "gaussian-1": lambda image: filters.gaussian_denoise(image, sigma=1.0),
    "bilateral": lambda image: filters.bilateral_denoise(image),
    "wiener": lambda image: filters.wiener_deconvolve(image, psf_sigma=1.5),
    "unsharp": lambda image: filters.unsharp_mask(image, radius=2.0, amount=1.5),
    "laplacian": lambda image: filters.laplacian_sharpen(image, alpha=0.5),
    "hist-eq": enhance.histogram_equalization,
    "clahe": lambda image: enhance.clahe(image, clip_limit=0.01),
    "stretch": enhance.contrast_stretch,
    "gamma-0.7": lambda image: enhance.gamma_correct(image, gamma=0.7),
    "gray-slice": enhance.gray_level_slice,
    "restore": restore,
    "pipeline": full_pipeline,
}

#: The methods the experiments score, in report order.
SCORED_METHODS = [
    "median-3",
    "gaussian-1",
    "bilateral",
    "wiener",
    "unsharp",
    "hist-eq",
    "clahe",
    "restore",
    "pipeline",
]


def apply_steps(image, steps) -> np.ndarray:
    """Apply a list of method names in order."""
    array = as_float(image)
    for name in steps:
        if name not in METHODS:
            raise KeyError(f"unknown step {name!r}; known steps: {', '.join(sorted(METHODS))}")
        array = METHODS[name](array)
    return np.clip(as_float(array), 0.0, 1.0)
