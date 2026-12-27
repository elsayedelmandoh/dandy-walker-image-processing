import numpy as np

from dwip import segment


def graded_image():
    """A dark upper half and a bright lower half, both with a gradient so the
    histogram has many distinct values."""
    ramp = np.tile(np.linspace(0.0, 0.04, 40), (40, 1))
    image = np.vstack([ramp + 0.2, ramp + 0.8])
    return image


def test_otsu_finds_a_threshold_between_the_two_halves():
    mask, threshold = segment.otsu_mask(graded_image())
    assert 0.2 < threshold < 0.8
    assert not mask[:40].any()
    assert mask[40:].all()


def test_multiotsu_labels_cover_every_band():
    labels, thresholds = segment.multiotsu_classes(graded_image(), classes=3)
    assert labels.min() >= 0 and labels.max() <= 2
    assert len(thresholds) == 2
    assert sorted(np.unique(labels).tolist()) == [0, 1, 2]


def test_class_fractions_sum_to_one():
    labels, _ = segment.multiotsu_classes(graded_image(), classes=3)
    fractions = segment.class_fractions(labels, classes=3)
    assert abs(sum(fractions) - 1.0) < 1e-9


def test_clean_mask_drops_a_single_pixel():
    mask = np.zeros((20, 20), dtype=bool)
    mask[10, 10] = True
    mask[2:8, 2:8] = True
    cleaned = segment.clean_mask(mask, min_size=4)
    assert not cleaned[10, 10]
    assert cleaned[2:8, 2:8].all()
