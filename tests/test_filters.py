import numpy as np

from dwip import filters


def noisy_phantom(seed=0):
    rng = np.random.default_rng(seed)
    base = np.zeros((64, 64))
    base[16:48, 16:48] = 0.6
    return np.clip(base + rng.normal(0.0, 0.08, base.shape), 0.0, 1.0)


def test_median_removes_impulse_noise():
    image = np.full((32, 32), 0.4)
    image[5, 5] = 1.0
    image[20, 20] = 0.0
    cleaned = filters.median_denoise(image, size=3)
    assert cleaned[5, 5] == 0.4
    assert cleaned[20, 20] == 0.4


def test_gaussian_denoise_lowers_the_noise_level():
    image = noisy_phantom()
    smoothed = filters.gaussian_denoise(image, sigma=1.5)
    assert smoothed.std() < image.std()


def test_unsharp_keeps_the_range_and_raises_edge_energy():
    image = noisy_phantom()
    sharpened = filters.unsharp_mask(image, radius=2.0, amount=1.5)
    assert sharpened.min() >= 0.0 and sharpened.max() <= 1.0
    assert filters.sobel_edges(sharpened).var() > filters.sobel_edges(image).var()


def test_laplacian_sharpen_keeps_the_shape():
    image = noisy_phantom()
    assert filters.laplacian_sharpen(image).shape == image.shape


def test_wiener_deconvolution_returns_the_same_shape_in_range():
    image = noisy_phantom()
    restored = filters.wiener_deconvolve(image)
    assert restored.shape == image.shape
    assert 0.0 <= restored.min() and restored.max() <= 1.0


def test_sobel_edges_are_normalised():
    edges = filters.sobel_edges(noisy_phantom())
    assert edges.max() == 1.0
    assert edges.min() >= 0.0
