import numpy as np
import pytest

from fdtd.source import (
    gaussian_source,
    sinusoidal_source,
    cosine_ramp_envelope,
)


# Gaussian source


@pytest.fixture
def gaussian_params():
    return {
        "t": 0.0,
        "t0": 0.0,
        "tau": 1.0,
        "j0": 2.0,
        "N": 100,
        "source_index": 50,
    }


def test_gaussian_output_shape(gaussian_params):
    source = gaussian_source(**gaussian_params)
    assert source.shape == (101,)


def test_gaussian_output_type(gaussian_params):
    source = gaussian_source(**gaussian_params)
    assert isinstance(source, np.ndarray)


def test_gaussian_source_position(gaussian_params):
    source = gaussian_source(**gaussian_params)
    assert source[50] == pytest.approx(2.0)


def test_gaussian_zero_outside_source(gaussian_params):
    source = gaussian_source(**gaussian_params)
    assert np.count_nonzero(source) == 1


def test_gaussian_symmetry(gaussian_params):
    gaussian_params["t"] = 1.0
    source_1 = gaussian_source(**gaussian_params)

    gaussian_params["t"] = -1.0
    source_2 = gaussian_source(**gaussian_params)

    assert source_1 == pytest.approx(source_2)


def test_gaussian_temporal_decay(gaussian_params):
    source = gaussian_source(**gaussian_params)
    assert source[50] == pytest.approx(2.0)

    gaussian_params["t"] = 1.0
    source = gaussian_source(**gaussian_params)

    assert source[50] < 2.0


def test_gaussian_zero_amplitude(gaussian_params):
    gaussian_params["j0"] = 0.0
    source = gaussian_source(**gaussian_params)

    assert np.all(source == 0.0)


@pytest.mark.parametrize("tau", [0.0, -1.0, np.inf, -np.inf, np.nan])
def test_gaussian_invalid_tau(gaussian_params, tau):
    gaussian_params["tau"] = tau

    with pytest.raises(ValueError):
        gaussian_source(**gaussian_params)


@pytest.mark.parametrize("source_index", [-1, 101])
def test_gaussian_invalid_source_index(gaussian_params, source_index):
    gaussian_params["source_index"] = source_index

    with pytest.raises(ValueError):
        gaussian_source(**gaussian_params)


def test_gaussian_invalid_N(gaussian_params):
    gaussian_params["N"] = 0

    with pytest.raises(ValueError):
        gaussian_source(**gaussian_params)


@pytest.mark.parametrize("parameter", ["t", "t0", "tau", "j0"])
def test_gaussian_invalid_parameter_type(gaussian_params, parameter):
    gaussian_params[parameter] = "invalid"

    with pytest.raises(TypeError):
        gaussian_source(**gaussian_params)


@pytest.mark.parametrize("parameter", ["t", "t0", "j0"])
def test_gaussian_non_finite_parameter(gaussian_params, parameter):
    gaussian_params[parameter] = np.nan

    with pytest.raises(ValueError):
        gaussian_source(**gaussian_params)


# Sinusoidal source


@pytest.fixture
def sinusoidal_params():
    return {
        "t": 0.0,
        "source_start_time": 0.0,
        "source_amplitude": 2.0,
        "frequency": 1.0,
        "amplitude_envelope": 1.0,
        "num_cells": 100,
        "source_position_index": 50,
    }


def test_sinusoidal_output_shape(sinusoidal_params):
    source = sinusoidal_source(**sinusoidal_params)
    assert source.shape == (101,)


def test_sinusoidal_output_type(sinusoidal_params):
    source = sinusoidal_source(**sinusoidal_params)
    assert isinstance(source, np.ndarray)


def test_sinusoidal_source_position(sinusoidal_params):
    sinusoidal_params["t"] = 0.25
    source = sinusoidal_source(**sinusoidal_params)

    assert source[50] == pytest.approx(2.0)


def test_sinusoidal_zero_outside_source(sinusoidal_params):
    sinusoidal_params["t"] = 0.25
    source = sinusoidal_source(**sinusoidal_params)

    assert np.count_nonzero(source) == 1


def test_sinusoidal_periodicity(sinusoidal_params):
    sinusoidal_params["t"] = 0.25
    source_1 = sinusoidal_source(**sinusoidal_params)

    sinusoidal_params["t"] = 1.25
    source_2 = sinusoidal_source(**sinusoidal_params)

    assert source_1 == pytest.approx(source_2)


def test_sinusoidal_negative_peak(sinusoidal_params):
    sinusoidal_params["t"] = 0.75
    source = sinusoidal_source(**sinusoidal_params)

    assert source[50] == pytest.approx(-2.0)


def test_sinusoidal_amplitude_envelope(sinusoidal_params):
    sinusoidal_params["t"] = 0.25
    sinusoidal_params["amplitude_envelope"] = 0.5

    source = sinusoidal_source(**sinusoidal_params)

    assert source[50] == pytest.approx(1.0)


def test_sinusoidal_zero_envelope(sinusoidal_params):
    sinusoidal_params["t"] = 0.25
    sinusoidal_params["amplitude_envelope"] = 0.0

    source = sinusoidal_source(**sinusoidal_params)

    assert np.all(source == 0.0)


@pytest.mark.parametrize("frequency", [0.0, -1.0])
def test_sinusoidal_invalid_frequency(sinusoidal_params, frequency):
    sinusoidal_params["frequency"] = frequency

    with pytest.raises(ValueError):
        sinusoidal_source(**sinusoidal_params)


@pytest.mark.parametrize("envelope", [-0.1, 1.1])
def test_sinusoidal_invalid_envelope(sinusoidal_params, envelope):
    sinusoidal_params["amplitude_envelope"] = envelope

    with pytest.raises(ValueError):
        sinusoidal_source(**sinusoidal_params)


@pytest.mark.parametrize("num_cells", [0, -1])
def test_sinusoidal_invalid_num_cells(sinusoidal_params, num_cells):
    sinusoidal_params["num_cells"] = num_cells

    with pytest.raises(ValueError):
        sinusoidal_source(**sinusoidal_params)


@pytest.mark.parametrize("source_position_index", [-1, 101])
def test_sinusoidal_invalid_position(sinusoidal_params, source_position_index):
    sinusoidal_params["source_position_index"] = source_position_index

    with pytest.raises(ValueError):
        sinusoidal_source(**sinusoidal_params)


@pytest.mark.parametrize(
    "parameter",
    [
        "t",
        "source_start_time",
        "source_amplitude",
        "frequency",
        "amplitude_envelope",
    ],
)
def test_sinusoidal_invalid_parameter_type(sinusoidal_params, parameter):
    sinusoidal_params[parameter] = "invalid"

    with pytest.raises(TypeError):
        sinusoidal_source(**sinusoidal_params)


@pytest.mark.parametrize(
    "parameter",
    [
        "t",
        "source_start_time",
        "source_amplitude",
        "frequency",
        "amplitude_envelope",
    ],
)
def test_sinusoidal_non_finite_parameter(sinusoidal_params, parameter):
    sinusoidal_params[parameter] = np.nan

    with pytest.raises(ValueError):
        sinusoidal_source(**sinusoidal_params)


# Cosine ramp envelope


@pytest.fixture
def ramp_params():
    return {
        "t": 0.0,
        "source_start_time": 0.0,
        "source_rise_time": 1.0,
    }


def test_ramp_initial_value(ramp_params):
    assert cosine_ramp_envelope(**ramp_params) == pytest.approx(0.0)


def test_ramp_before_start(ramp_params):
    ramp_params["t"] = -1.0

    assert cosine_ramp_envelope(**ramp_params) == 0.0


def test_ramp_final_value(ramp_params):
    ramp_params["t"] = 1.0

    assert cosine_ramp_envelope(**ramp_params) == pytest.approx(1.0)


def test_ramp_after_rise_time(ramp_params):
    ramp_params["t"] = 2.0

    assert cosine_ramp_envelope(**ramp_params) == 1.0


def test_ramp_midpoint(ramp_params):
    ramp_params["t"] = 0.5

    assert cosine_ramp_envelope(**ramp_params) == pytest.approx(0.5)


def test_ramp_quarter_point(ramp_params):
    ramp_params["t"] = 0.25

    expected = 0.5 * (1 - np.cos(np.pi * 0.25))

    assert cosine_ramp_envelope(**ramp_params) == pytest.approx(expected)


def test_ramp_output_type(ramp_params):
    result = cosine_ramp_envelope(**ramp_params)

    assert isinstance(result, float)


@pytest.mark.parametrize("source_rise_time", [0.0, -1.0, np.inf, np.nan])
def test_ramp_invalid_rise_time(ramp_params, source_rise_time):
    ramp_params["source_rise_time"] = source_rise_time

    with pytest.raises(ValueError):
        cosine_ramp_envelope(**ramp_params)


@pytest.mark.parametrize(
    "parameter",
    ["t", "source_start_time", "source_rise_time"],
)
def test_ramp_invalid_parameter_type(ramp_params, parameter):
    ramp_params[parameter] = "invalid"

    with pytest.raises(TypeError):
        cosine_ramp_envelope(**ramp_params)


@pytest.mark.parametrize(
    "parameter",
    ["t", "source_start_time"],
)
def test_ramp_non_finite_parameter(ramp_params, parameter):
    ramp_params[parameter] = np.nan

    with pytest.raises(ValueError):
        cosine_ramp_envelope(**ramp_params)
