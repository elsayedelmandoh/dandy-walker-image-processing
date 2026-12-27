import numpy as np

from dwip import io


def test_crop_foreground_trims_the_border():
    image = np.zeros((40, 40))
    image[10:20, 12:22] = 0.5
    cropped = io.crop_foreground(image, margin=0)
    assert cropped.shape == (10, 10)


def test_crop_foreground_leaves_a_blank_image_alone():
    image = np.zeros((10, 10))
    assert io.crop_foreground(image).shape == image.shape


def test_to_float_normalises_an_eight_bit_image():
    assert io.to_float(np.array([[0, 255]], dtype=np.uint8)).max() == 1.0
