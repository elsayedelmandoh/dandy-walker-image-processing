"""Metrics used to score every step: fidelity to the clean image, plus
reference-free measures of contrast and sharpness."""

from __future__ import annotations

import numpy as np
from scipy import ndimage
from skimage.metrics import structural_similarity


def as_float(image) -> np.ndarray:
    array = np.asarray(image, dtype=np.float64)
    if array.size and array.max() > 1.0:
        array = array / 255.0
    return np.clip(array, 0.0, 1.0)


def psnr(reference, test, data_range: float = 1.0) -> float:
    """Peak signal-to-noise ratio in dB; infinite when the two are identical."""
    ref = as_float(reference)
    other = as_float(test)
    if ref.shape != other.shape:
        raise ValueError(f"shape mismatch: {ref.shape} vs {other.shape}")
    mse = float(np.mean((ref - other) ** 2))
    if mse == 0.0:
        return float("inf")
    return 10.0 * np.log10((data_range ** 2) / mse)


def ssim(reference, test, data_range: float = 1.0) -> float:
    """Structural similarity in [-1, 1]; 1.0 when the two are identical."""
    ref = as_float(reference)
    other = as_float(test)
    if ref.shape != other.shape:
        raise ValueError(f"shape mismatch: {ref.shape} vs {other.shape}")
    return float(structural_similarity(ref, other, data_range=data_range))


def entropy(image, bins: int = 256) -> float:
    """Shannon entropy of the intensity histogram, in bits.

    Higher means more intensity levels are in use, which is what a contrast
    method is trying to buy.
    """
    array = as_float(image)
    histogram, _ = np.histogram(array, bins=bins, range=(0.0, 1.0))
    probabilities = histogram.astype(np.float64)
    total = probabilities.sum()
    if total == 0:
        return 0.0
    probabilities = probabilities[probabilities > 0] / total
    return float(-(probabilities * np.log2(probabilities)).sum())


def rms_contrast(image) -> float:
    """Root-mean-square contrast: the standard deviation of the intensities."""
    return float(as_float(image).std())


def sharpness(image) -> float:
    """Variance of the Laplacian: how much fine edge energy the image carries."""
    return float(ndimage.laplace(as_float(image)).var())


def measure(reference, test) -> dict[str, float]:
    """Every metric in one call, for a processed image against its clean original."""
    return {
        "psnr_db": psnr(reference, test),
        "ssim": ssim(reference, test),
        "entropy_bits": entropy(test),
        "rms_contrast": rms_contrast(test),
        "sharpness": sharpness(test),
    }
