import numpy as np
import pytest

from analysis.reflection import analyze_reflection


def make_reflection_simulation(include_reflection=True):
    electric_grid = np.linspace(0.0, 1.0, 11)
    snapshot_times = np.arange(0.0, 3.01, 0.01)
    wave_speed = 1.0
    source_position_index = 2
    source_position = electric_grid[source_position_index]
    boundary_position = electric_grid[-1]
    probe_target = source_position + 0.8 * (boundary_position - source_position)
    probe_index = np.argmin(np.abs(electric_grid - probe_target))
    probe_position = electric_grid[probe_index]

    source_center_time = 1.0
    incident_arrival = source_center_time + (probe_position - source_position) / wave_speed
    reflected_arrival = source_center_time + (
        boundary_position - source_position
        + boundary_position - probe_position
    ) / wave_speed

    probe_field = np.exp(-((snapshot_times - incident_arrival) / 0.01) ** 2)
    if include_reflection:
        probe_field += 0.2 * np.exp(
            -((snapshot_times - reflected_arrival) / 0.01) ** 2
        )

    field_snapshots = np.zeros((snapshot_times.size, electric_grid.size))
    field_snapshots[:, probe_index] = probe_field

    return {
        "electric_grid": electric_grid,
        "snapshot_times": snapshot_times,
        "field_snapshots": field_snapshots,
        "wave_speed": wave_speed,
    }


def analyze(simulation):
    return analyze_reflection(
        simulation=simulation,
        cfl_number=1.0,
        source_position_index=2,
        source_center_time=1.0,
        source_width=0.01,
        window_width=0.10,
        residual_start_factor=3,
        residual_end_factor=8,
        temporal_threshold=0.03,
        residual_detection_factor=10,
    )


def test_analyze_reflection_detects_reflected_pulse():
    result = analyze(make_reflection_simulation(include_reflection=True))

    assert bool(result["reflection_detected"]) is True
    assert bool(result["temporal_criterion"]) is True
    assert bool(result["residual_criterion"]) is True
    assert np.isfinite(result["reflection_coefficient"])
    assert result["reflection_coefficient"] == pytest.approx(0.2, rel=0.05)
    assert result["probe_index"] == 8


def test_analyze_reflection_does_not_detect_absent_reflected_pulse():
    result = analyze(make_reflection_simulation(include_reflection=False))

    assert bool(result["reflection_detected"]) is False
    assert bool(result["temporal_criterion"]) is False
    assert bool(result["residual_criterion"]) is False
    assert np.isnan(result["reflection_coefficient"])


def test_analyze_reflection_raises_for_empty_arrival_window():
    simulation = make_reflection_simulation()
    simulation["snapshot_times"] = np.arange(0.0, 1.0, 0.01)
    simulation["field_snapshots"] = simulation["field_snapshots"][:100]

    with pytest.raises(ValueError, match="Empty arrival window for CFL = 1.0"):
        analyze(simulation)


def test_analyze_reflection_raises_for_empty_residual_window():
    simulation = make_reflection_simulation()
    simulation["snapshot_times"] = simulation["snapshot_times"][:203]
    simulation["field_snapshots"] = simulation["field_snapshots"][:203]

    with pytest.raises(ValueError, match="Empty residual window for CFL = 1.0"):
        analyze(simulation)
