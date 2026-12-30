import numpy as np


def gaussian_source(t, t0, tau, j0, N, source_index):
    # Validate numerical parameters
    parameters = {
        "t": t,
        "t0": t0,
        "tau": tau,
        "j0": j0,
    }

    for name, value in parameters.items():
        if isinstance(value, (bool, np.bool_)) or not isinstance(
            value, (int, float, np.number)
        ):
            raise TypeError(f"{name} must be a numeric scalar")

    # Validate the number of cells
    if (
        not isinstance(N, (int, np.integer))
        or isinstance(N, (bool, np.bool_))
        or N <= 0
    ):
        raise ValueError(f"N should be a positive integer, got N = {N}")

    # Validate the source width
    if not np.isfinite(tau) or tau <= 0:
        raise ValueError(f"tau should be positive and finite, got tau = {tau}")

    # Validate the source index
    if not isinstance(source_index, (int, np.integer)) or isinstance(
        source_index, (bool, np.bool_)
    ):
        raise ValueError(
            f"source_index should be an integer, got source_index = {source_index}"
        )

    if source_index < 0 or source_index > N:
        raise ValueError(
            f"source_index is out of range, got source_index = {source_index}"
        )

    # Validate time and source amplitude
    if not np.isfinite(t) or not np.isfinite(t0) or not np.isfinite(j0):
        raise ValueError("t, t0 and j0 must be finite")

    # Calculate the Gaussian current density
    current_density = j0 * np.exp(-(((t - t0) / tau) ** 2))

    # Create the source array at electric field positions
    source = np.zeros(N + 1)
    source[source_index] = current_density

    return source


def sinusoidal_source(
    t,
    source_start_time,
    source_amplitude,
    frequency,
    amplitude_envelope,
    num_cells,
    source_position_index,
):
    # Validate numerical parameters

    parameters = {
        "t": t,
        "source_start_time": source_start_time,
        "source_amplitude": source_amplitude,
        "frequency": frequency,
        "amplitude_envelope": amplitude_envelope,
    }

    for name, value in parameters.items():
        if isinstance(value, (bool, np.bool_)) or not isinstance(
            value, (int, float, np.integer, np.floating)
        ):
            raise TypeError(f"{name} must be a numeric scalar")

        if not np.isfinite(value):
            raise ValueError(f"{name} must be finite")

    # Validate frequency

    if frequency <= 0:
        raise ValueError("frequency must be positive")

    # Validate amplitude envelope

    if not 0 <= amplitude_envelope <= 1:
        raise ValueError("amplitude_envelope must be between 0 and 1")

    # Validate number of cells

    if isinstance(num_cells, (bool, np.bool_)) or not isinstance(
        num_cells, (int, np.integer)
    ):
        raise TypeError("num_cells must be an integer")

    if num_cells <= 0:
        raise ValueError("num_cells must be positive")

    # Validate source position

    if isinstance(source_position_index, (bool, np.bool_)) or not isinstance(
        source_position_index, (int, np.integer)
    ):
        raise TypeError("source_position_index must be an integer")

    if not 0 <= source_position_index <= num_cells:
        raise ValueError("source_position_index is out of range")

    # Calculate sinusoidal current density

    current_density = (
        source_amplitude
        * amplitude_envelope
        * np.sin(2 * np.pi * frequency * (t - source_start_time))
    )

    # Create source array

    source = np.zeros(num_cells + 1, dtype=float)
    source[source_position_index] = current_density

    return source


def cosine_ramp_envelope(t, source_start_time, source_rise_time):

    # Validate numerical parameters

    parameters = {
        "t": t,
        "source_start_time": source_start_time,
        "source_rise_time": source_rise_time,
    }

    for name, value in parameters.items():
        if isinstance(value, (bool, np.bool_)) or not isinstance(
            value, (int, float, np.integer, np.floating)
        ):
            raise TypeError(f"{name} must be a numeric scalar")

        if not np.isfinite(value):
            raise ValueError(f"{name} must be finite")

    # Validate source rise time

    if source_rise_time <= 0:
        raise ValueError("source_rise_time must be positive")

    # Calculate amplitude envelope

    if t < source_start_time:
        return 0.0

    if t >= source_start_time + source_rise_time:
        return 1.0

    normalized_time = (t - source_start_time) / source_rise_time

    normalized_amplitude = 0.5 * (1 - np.cos(np.pi * normalized_time))

    return float(normalized_amplitude)
