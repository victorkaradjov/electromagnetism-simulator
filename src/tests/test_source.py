import numpy as np
import pytest
from fdtd.source import gaussian_source


def test_gaussian_source_peak():
    source = gaussian_source(
        t=1.0,
        t0=1.0,
        tau=0.5,
        j0=2.0,
        N=4,
        source_index=2,
    )

    assert source[2] == 2.0
    assert np.count_nonzero(source) == 1


def test_gaussian_source_decreases_away_from_center():
    center = gaussian_source(1.0, 1.0, 0.5, 2.0, 4, 2)
    away = gaussian_source(1.5, 1.0, 0.5, 2.0, 4, 2)

    assert away[2] < center[2]


def test_gaussian_source_position():
    source = gaussian_source(1.0, 1.0, 0.5, 2.0, 4, 3)

    assert source.shape == (5,)
    assert source[3] == 2.0
    assert np.count_nonzero(source) == 1


def test_gaussian_source_invalid_N():
    with pytest.raises(ValueError):
        gaussian_source(1.0, 1.0, 0.5, 2.0, 0, 0)


def test_gaussian_source_invalid_tau():
    with pytest.raises(ValueError):
        gaussian_source(1.0, 1.0, 0.0, 2.0, 4, 2)


def test_gaussian_source_invalid_index():
    with pytest.raises(ValueError):
        gaussian_source(1.0, 1.0, 0.5, 2.0, 4, 5)


def test_gaussian_source_non_integer_index():
    with pytest.raises(ValueError):
        gaussian_source(1.0, 1.0, 0.5, 2.0, 4, 2.5)


def test_gaussian_source_rejects_boolean_parameters():
    with pytest.raises(TypeError):
        gaussian_source(True, 1.0, 0.5, 2.0, 4, 2)


def test_gaussian_source_accepts_numpy_scalars():
    source = gaussian_source(
        np.float64(1.0),
        np.float64(1.0),
        np.float64(0.5),
        np.float64(2.0),
        np.int64(4),
        np.int64(2),
    )

    assert source[2] == 2.0


def test_gaussian_source_rejects_non_finite_parameters():
    with pytest.raises(ValueError):
        gaussian_source(np.nan, 1.0, 0.5, 2.0, 4, 2)

    with pytest.raises(ValueError):
        gaussian_source(1.0, 1.0, 0.5, np.inf, 4, 2)
