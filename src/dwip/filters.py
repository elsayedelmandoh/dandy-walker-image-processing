"""Denoising, deblurring and sharpening filters."""

from __future__ import annotations

import numpy as np
from scipy import ndimage
from skimage import restoration

from .metrics import as_float


def gaussian_denoise(image, sigma: float = 1.0) -> np.ndarray:
    """Smooth with a Gaussian kernel of standard deviation ``sigma`` pixels."""
    return as_float(ndimage.gaussian_filter(as_float(image), sigma=sigma))


def median_denoise(image, size: int = 3) -> np.ndarray:
    """Median filter over a ``size`` x ``size`` window; strong against salt noise."""
    return as_float(ndimage.median_filter(as_float(image), size=size))


def bilateral_denoise(image, sigma_color: float = 0.05, sigma_spatial: float = 2.0) -> np.ndarray:
    """Edge-preserving denoising: averages nearby pixels of similar intensity only."""
    return as_float(
        restoration.denoise_bilateral(
            as_float(image),
            sigma_color=sigma_color,
            sigma_spatial=sigma_spatial,
            channel_axis=None,
        )
    )


def unsharp_mask(image, radius: float = 2.0, amount: float = 1.5) -> np.ndarray:
    """Add a scaled copy of the high-pass residual back to the image."""
    array = as_float(image)
    blurred = ndimage.gaussian_filter(array, sigma=radius)
    return np.clip(array + amount * (array - blurred), 0.0, 1.0)


def laplacian_sharpen(image, alpha: float = 0.5) -> np.ndarray:
    """Sharpen with the Laplacian: ``I - alpha * laplace(I)``, the filter the reports used."""
    array = as_float(image)
    return np.clip(array - alpha * ndimage.laplace(array), 0.0, 1.0)


def wiener_deconvolve(image, psf_sigma: float = 1.5, balance: float = 0.01) -> np.ndarray:
    """Deblur by Wiener deconvolution, assuming a Gaussian point-spread function."""
    array = as_float(image)
    radius = int(max(3, round(3 * psf_sigma)))
    grid = np.arange(-radius, radius + 1, dtype=np.float64)
    xx, yy = np.meshgrid(grid, grid)
    psf = np.exp(-(xx ** 2 + yy ** 2) / (2.0 * psf_sigma ** 2))
    psf /= psf.sum()
    return np.clip(restoration.wiener(array, psf, balance=balance), 0.0, 1.0)


def sobel_edges(image) -> np.ndarray:
    """Gradient magnitude, scaled to [0, 1]: the edge map the reports showed."""
    array = as_float(image)
    gx = ndimage.sobel(array, axis=1)
    gy = ndimage.sobel(array, axis=0)
    magnitude = np.hypot(gx, gy)
    peak = magnitude.max()
    return magnitude / peak if peak > 0 else magnitude
