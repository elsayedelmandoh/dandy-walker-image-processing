import numpy as np
import pytest

from dwip.metrics import entropy, psnr, rms_contrast, sharpness, ssim


def test_psnr_of_identical_images_is_infinite():
    image = np.random.default_rng(0).random((32, 32))
    assert psnr(image, image) == float("inf")


def test_psnr_matches_the_definition():
    reference = np.zeros((16, 16))
    test = np.full((16, 16), 0.1)
    assert psnr(reference, test) == pytest.approx(20.0, abs=1e-9)


def test_ssim_of_identical_images_is_one():
    image = np.random.default_rng(1).random((32, 32))
    assert ssim(image, image) == pytest.approx(1.0, abs=1e-6)


def test_ssim_rejects_a_shape_mismatch():
    with pytest.raises(ValueError):
        ssim(np.zeros((8, 8)), np.zeros((8, 9)))


def test_entropy_of_a_flat_image_is_zero():
    assert entropy(np.full((16, 16), 0.5)) == pytest.approx(0.0, abs=1e-9)


def test_sharpness_of_a_flat_image_is_zero():
    assert sharpness(np.full((16, 16), 0.5)) == pytest.approx(0.0, abs=1e-12)


def test_rms_contrast_is_the_standard_deviation():
    image = np.array([[0.0, 1.0], [0.0, 1.0]])
    assert rms_contrast(image) == pytest.approx(0.5, abs=1e-9)
