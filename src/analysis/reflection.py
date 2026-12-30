import numpy as np


def analyze_reflection(
    simulation,
    cfl_number,
    source_position_index,
    source_center_time,
    source_width,
    window_width,
    residual_start_factor,
    residual_end_factor,
    temporal_threshold,
    residual_detection_factor,
):
    # Retrieve simulation data

    electric_grid = simulation["electric_grid"]
    snapshot_times = simulation["snapshot_times"]
    field_snapshots = simulation["field_snapshots"]
    numerical_wave_speed = simulation["wave_speed"]

    source_position = electric_grid[source_position_index]
    boundary_position = electric_grid[-1]

    # Probe position

    probe_target = source_position + 0.8 * (boundary_position - source_position)

    probe_index = np.argmin(np.abs(electric_grid - probe_target))
    probe_position = electric_grid[probe_index]

    # Theoretical arrival times

    incident_arrival = (
        source_center_time + (probe_position - source_position) / numerical_wave_speed
    )

    reflected_arrival = (
        source_center_time
        + (boundary_position - source_position + boundary_position - probe_position)
        / numerical_wave_speed
    )

    # Observation signal at the probe

    probe_field = field_snapshots[:, probe_index]

    # Incident and reflected measurement windows

    incident_mask = np.abs(snapshot_times - incident_arrival) <= window_width

    reflected_mask = np.abs(snapshot_times - reflected_arrival) <= window_width

    if not np.any(incident_mask) or not np.any(reflected_mask):
        raise ValueError(f"Empty arrival window for CFL = {cfl_number}")

    # Incident and reflected amplitudes

    incident_signal = np.abs(probe_field[incident_mask])
    reflected_signal = np.abs(probe_field[reflected_mask])

    incident_peak = np.max(incident_signal)
    reflected_peak = np.max(reflected_signal)

    reflected_peak_index = np.argmax(reflected_signal)

    # Numerical arrival times

    incident_times = snapshot_times[incident_mask]
    reflected_times = snapshot_times[reflected_mask]

    incident_arrival_numerical = incident_times[np.argmax(incident_signal)]

    reflected_arrival_numerical = reflected_times[np.argmax(reflected_signal)]

    # Residual signal analysis

    residual_mask = (
        snapshot_times > reflected_arrival + residual_start_factor * source_width
    ) & (snapshot_times <= reflected_arrival + residual_end_factor * source_width)

    if not np.any(residual_mask):
        raise ValueError(f"Empty residual window for CFL = {cfl_number}")

    residual_signal = np.abs(probe_field[residual_mask])
    residual_peak = np.max(residual_signal)
    residual_percentile_95 = np.percentile(residual_signal, 95)

    # Arrival-time errors

    incident_travel_time = incident_arrival - source_center_time
    reflected_travel_time = reflected_arrival - source_center_time

    if incident_travel_time <= 0 or reflected_travel_time <= 0:
        raise ValueError("Theoretical travel times must be positive")

    incident_error = (
        abs(incident_arrival_numerical - incident_arrival) / incident_travel_time * 100
    )

    reflected_error = (
        abs(reflected_arrival_numerical - reflected_arrival)
        / reflected_travel_time
        * 100
    )

    # Reflection detection criteria

    temporal_criterion = (
        abs(reflected_arrival_numerical - reflected_arrival) < temporal_threshold
    )

    residual_criterion = (
        reflected_peak > residual_detection_factor * residual_percentile_95
    )

    reflection_detected = temporal_criterion and residual_criterion

    # Reflection coefficient

    reflection_coefficient = (
        reflected_peak / incident_peak if reflection_detected else np.nan
    )

    return {
        "probe_index": probe_index,
        "probe_position": probe_position,
        "probe_field": probe_field,
        "incident_arrival_theoretical": incident_arrival,
        "reflected_arrival_theoretical": reflected_arrival,
        "incident_arrival_numerical": incident_arrival_numerical,
        "reflected_arrival_numerical": reflected_arrival_numerical,
        "incident_error": incident_error,
        "reflected_error": reflected_error,
        "reflection_detected": reflection_detected,
        "temporal_criterion": temporal_criterion,
        "residual_criterion": residual_criterion,
        "reflection_coefficient": reflection_coefficient,
        "incident_peak": incident_peak,
        "reflected_peak": reflected_peak,
        "residual_peak": residual_peak,
        "residual_percentile_95": residual_percentile_95,
        "reflected_peak_index": reflected_peak_index,
    }
