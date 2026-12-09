
import numpy as np


def analyze_propagation(
    simulation,
    cfl_number,
    source_position_index,
    source_center_time,
    measurement_start_time,
    measurement_end_fraction,
    peak_search_offset,
    interpolation_threshold,
    spatial_step,
):
    electric_grid = simulation["electric_grid"]
    snapshot_times = simulation["snapshot_times"]
    field_snapshots = simulation["field_snapshots"]
    numerical_wave_speed = simulation["wave_speed"]

    source_position = electric_grid[source_position_index]
    boundary_position = electric_grid[-1]

    right_mask = electric_grid >= source_position + peak_search_offset
    right_grid = electric_grid[right_mask]
    if right_grid.size < 3:
        raise ValueError("The propagation search region must contain at least three points")

    measurement_end_time = (
        source_center_time
        + measurement_end_fraction
        * (boundary_position - source_position)
        / numerical_wave_speed
    )

    time_mask = (
        (snapshot_times >= measurement_start_time)
        & (snapshot_times <= measurement_end_time)
    )

    measurement_indices = np.flatnonzero(time_mask)

    interpolated_measurement_times = []
    interpolated_peak_positions = []
    interpolated_displacements = []

    measurement_times = []
    peak_positions = []

    rejected_count = 0

    for snapshot_index in measurement_indices:
        electric_field = field_snapshots[snapshot_index]
        right_field = electric_field[right_mask]

        peak_index = np.argmax(np.abs(right_field))

        if peak_index == 0 or peak_index == len(right_field) - 1:
            rejected_count += 1
            continue

        y1 = np.abs(right_field[peak_index - 1])
        y2 = np.abs(right_field[peak_index])
        y3 = np.abs(right_field[peak_index + 1])

        denominator = y1 - 2 * y2 + y3

        if (
            not np.isfinite(denominator)
            or denominator >= 0
            or abs(denominator) <= interpolation_threshold * abs(y2)
        ):
            rejected_count += 1
            continue

        displacement = 0.5 * (y1 - y3) / denominator

        if not np.isfinite(displacement) or abs(displacement) > 0.5:
            rejected_count += 1
            continue

        interpolated_displacements.append(displacement)

        interpolated_peak_positions.append(
            right_grid[peak_index] + displacement * spatial_step
        )

        interpolated_measurement_times.append(snapshot_times[snapshot_index])
        peak_positions.append(right_grid[peak_index])
        measurement_times.append(snapshot_times[snapshot_index])

    accepted_count = len(interpolated_displacements)
    selected_count = len(measurement_indices)

    if accepted_count < 2:
        raise ValueError(
            f"Not enough valid measurements for CFL = {cfl_number}"
        )

    rejection_rate = (
        rejected_count / selected_count * 100
        if selected_count > 0
        else np.nan
    )

    interpolated_measurement_times = np.asarray(interpolated_measurement_times)
    interpolated_peak_positions = np.asarray(interpolated_peak_positions)
    measurement_times = np.asarray(measurement_times)
    peak_positions = np.asarray(peak_positions)

    interpolated_relative_times = (
        interpolated_measurement_times - interpolated_measurement_times[0]
    )
    relative_times = measurement_times - measurement_times[0]

    interpolated_numerical_speed, interpolated_intercept = np.polyfit(
        interpolated_relative_times,
        interpolated_peak_positions,
        1,
    )

    numerical_speed, intercept = np.polyfit(
        relative_times,
        peak_positions,
        1,
    )

    interpolated_speed_error = (
        abs(interpolated_numerical_speed - numerical_wave_speed)
        / numerical_wave_speed
        * 100
    )

    speed_error = (
        abs(numerical_speed - numerical_wave_speed)
        / numerical_wave_speed
        * 100
    )

    interpolated_fitted_positions = np.polyval(
        [interpolated_numerical_speed, interpolated_intercept],
        interpolated_relative_times,
    )

    fitted_positions = np.polyval(
        [numerical_speed, intercept],
        relative_times,
    )

    interpolated_position_residuals = (
        interpolated_peak_positions - interpolated_fitted_positions
    )

    position_residuals = peak_positions - fitted_positions

    return {
        "interpolated_numerical_speed": interpolated_numerical_speed,
        "numerical_speed": numerical_speed,
        "interpolated_speed_error": interpolated_speed_error,
        "speed_error": speed_error,
        "accepted_count": accepted_count,
        "selected_count": selected_count,
        "rejected_count": rejected_count,
        "rejection_rate": rejection_rate,
        "displacement_min": np.min(interpolated_displacements),
        "displacement_max": np.max(interpolated_displacements),
        "max_interpolated_position_residual": np.max(
            np.abs(interpolated_position_residuals)
        ),
        "rms_interpolated_position_residual": np.sqrt(
            np.mean(interpolated_position_residuals**2)
        ),
        "max_position_residual": np.max(np.abs(position_residuals)),
        "rms_position_residual": np.sqrt(
            np.mean(position_residuals**2)
        ),
    }
