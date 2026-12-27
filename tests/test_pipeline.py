import numpy as np
import pytest

from dwip import pipeline


def sample():
    rng = np.random.default_rng(3)
    image = np.zeros((48, 48))
    image[12:36, 12:36] = 0.5
    return np.clip(image + rng.normal(0.0, 0.05, image.shape), 0.0, 1.0)


def test_every_scored_method_is_callable():
    for name in pipeline.SCORED_METHODS:
        assert name in pipeline.METHODS


def test_apply_steps_runs_in_order():
    image = sample()
    result = pipeline.apply_steps(image, ["median-3", "clahe"])
    assert result.shape == image.shape
    assert 0.0 <= result.min() and result.max() <= 1.0


def test_unknown_step_raises_with_the_known_names():
    with pytest.raises(KeyError) as error:
        pipeline.apply_steps(sample(), ["median-3", "not-a-step"])
    assert "median-3" in str(error.value)


def test_full_pipeline_and_restore_keep_the_shape():
    image = sample()
    assert pipeline.full_pipeline(image).shape == image.shape
    assert pipeline.restore(image).shape == image.shape


def test_empty_step_list_returns_the_input():
    image = sample()
    assert np.allclose(pipeline.apply_steps(image, []), image)
