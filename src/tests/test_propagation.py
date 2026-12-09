import numpy as np
import pytest

from analysis.propagation import analyze_propagation


def make_propagation_simulation():
    spatial_step = 0.01
    electric_grid = np.arange(0.0, 1.0 + spatial_step / 2, spatial_step)
    snapshot_times = np.arange(0.20, 0.81, 0.02)
    wave_speed = 0.5
    source_position_index = 10
    field_snapshots = []

    for time in snapshot_times:
        peak_position = 0.20 + wave_speed * (time - 0.20)
        profile = 1.0 - ((electric_grid - peak_position) / 0.02) ** 2
        profile[np.abs(electric_grid - peak_position) > 0.02] = 0.0
        field_snapshots.append(profile)

    return {
        "electric_grid": electric_grid,
        "snapshot_times": snapshot_times,
        "field_snapshots": np.asarray(field_snapshots),
        "wave_speed": wave_speed,
    }


def test_analyze_propagation_recovers_peak_speed():
    simulation = make_propagation_simulation()

    result = analyze_propagation(
        simulation=simulation,
        cfl_number=0.5,
        source_position_index=10,
        source_center_time=0.1,
        measurement_start_time=0.2,
        measurement_end_fraction=0.8,
        peak_search_offset=0.05,
        interpolation_threshold=1e-6,
        spatial_step=0.01,
    )

    assert result["accepted_count"] == result["selected_count"]
    assert result["rejected_count"] == 0
    assert result["rejection_rate"] == 0
    assert result["interpolated_numerical_speed"] == pytest.approx(0.5, abs=1e-10)
    assert result["numerical_speed"] == pytest.approx(0.5, abs=0.02)
    assert result["interpolated_speed_error"] == pytest.approx(0.0, abs=1e-8)
    assert result["displacement_min"] >= -0.5
    assert result["displacement_max"] <= 0.5


def test_analyze_propagation_rejects_peak_at_search_boundary():
    simulation = make_propagation_simulation()
    simulation["field_snapshots"][0] = 0.0
    simulation["field_snapshots"][0, 15] = 1.0

    result = analyze_propagation(
        simulation=simulation,
        cfl_number=0.5,
        source_position_index=10,
        source_center_time=0.1,
        measurement_start_time=0.2,
        measurement_end_fraction=0.8,
        peak_search_offset=0.05,
        interpolation_threshold=1e-6,
        spatial_step=0.01,
    )

    assert result["accepted_count"] == result["selected_count"] - 1
    assert result["rejected_count"] == 1
    assert result["rejection_rate"] == pytest.approx(
        100 / result["selected_count"]
    )


def test_analyze_propagation_raises_when_too_few_measurements_are_valid():
    simulation = make_propagation_simulation()
    simulation["field_snapshots"][:] = 0.0
    simulation["field_snapshots"][:, 15] = 1.0

    with pytest.raises(ValueError, match="Not enough valid measurements for CFL = 0.5"):
        analyze_propagation(
            simulation=simulation,
            cfl_number=0.5,
            source_position_index=10,
            source_center_time=0.1,
            measurement_start_time=0.2,
            measurement_end_fraction=0.8,
            peak_search_offset=0.05,
            interpolation_threshold=1e-6,
            spatial_step=0.01,
        )

def test_analyze_propagation_rejects_search_region_with_too_few_points():
    simulation = make_propagation_simulation()

    with pytest.raises(ValueError, match="at least three points"):
        analyze_propagation(
            simulation=simulation,
            cfl_number=0.5,
            source_position_index=10,
            source_center_time=0.1,
            measurement_start_time=0.2,
            measurement_end_fraction=0.8,
            peak_search_offset=0.98,
            interpolation_threshold=1e-6,
            spatial_step=0.01,
        )