import numpy as np
from analysis.propagation import analyze_propagation
from analysis.reflection import analyze_reflection
from fdtd.grid import cell_num
from fdtd.simulation import run_simulation
from visualization import (
    plot_energy,
    plot_fields,
    plot_probe,
    plot_reflection_coefficient,
    show_plots,
)


def main():
    # Spatial parameters

    domain_length = 1.0
    spatial_step = 0.001

    # Physical properties: vacuum

    permittivity = 8.8541878128e-12
    permeability = 1.25663706212e-6
    wave_speed = 1 / np.sqrt(permeability * permittivity)

    # Time-step parameters

    cfl_values = [0.5, 0.75, 0.99, 1.0]
    target_duration = 1000 * 0.99 * spatial_step / wave_speed

    # Source parameters

    source_center_time = 0.5e-9
    source_width = 0.1e-9
    source_amplitude = 1.0

    # Grid configuration

    num_cells = cell_num(domain_length, spatial_step)
    source_position_index = num_cells // 2

    # Propagation analysis parameters

    peak_search_offset = 0.05
    measurement_start_time = source_center_time + 4 * source_width
    measurement_end_fraction = 0.8
    interpolation_threshold = 1e-6

    # Mur reflection analysis parameters

    window_width = 3 * source_width

    residual_start_factor = 3
    residual_end_factor = 8

    temporal_threshold = 0.1 * source_width
    residual_detection_factor = 10

    # Simulation results

    simulation_results = []
    probe_signals = []

    # Propagation speed diagnostics

    interpolated_speed_errors = []
    speed_errors = []

    # Position regression diagnostics

    max_interpolated_position_residuals = []
    rms_interpolated_position_residuals = []

    max_position_residuals = []
    rms_position_residuals = []

    # Interpolation diagnostics

    rejected_counts = []
    rejection_rates = []

    displacement_min = []
    displacement_max = []

    # Arrival-time diagnostics

    incident_arrivals_theoretical = []
    reflected_arrivals_theoretical = []

    incident_arrivals_numerical = []
    reflected_arrivals_numerical = []

    incident_errors = []
    reflected_errors = []

    # Reflection diagnostics
    reflection_coefficients = []

    # Run simulations for each CFL value

    for cfl_number in cfl_values:
        time_step = cfl_number * spatial_step / wave_speed

        num_time_steps = int(np.ceil(target_duration / time_step))

        simulation = run_simulation(
            domain_length=domain_length,
            spatial_step=spatial_step,
            permittivity=permittivity,
            permeability=permeability,
            cfl_number=cfl_number,
            num_time_steps=num_time_steps,
            source_center_time=source_center_time,
            source_width=source_width,
            source_amplitude=source_amplitude,
            source_position_index=source_position_index,
        )

        propagation = analyze_propagation(
            simulation=simulation,
            cfl_number=cfl_number,
            source_position_index=source_position_index,
            source_center_time=source_center_time,
            measurement_start_time=measurement_start_time,
            measurement_end_fraction=measurement_end_fraction,
            peak_search_offset=peak_search_offset,
            interpolation_threshold=interpolation_threshold,
            spatial_step=spatial_step,
        )

        # Retrieve simulation data
        numerical_wave_speed = simulation["wave_speed"]

        # Propagation diagnostics

        interpolated_speed_errors.append(propagation["interpolated_speed_error"])

        speed_errors.append(propagation["speed_error"])

        rejected_counts.append(propagation["rejected_count"])
        rejection_rates.append(propagation["rejection_rate"])

        displacement_min.append(propagation["displacement_min"])
        displacement_max.append(propagation["displacement_max"])

        max_interpolated_position_residuals.append(
            propagation["max_interpolated_position_residual"]
        )

        rms_interpolated_position_residuals.append(
            propagation["rms_interpolated_position_residual"]
        )

        max_position_residuals.append(propagation["max_position_residual"])

        rms_position_residuals.append(propagation["rms_position_residual"])

        simulation_results.append(simulation)

        # Propagation speed results

        print(f"\n{'=' * 55}")
        print(f"CFL = {cfl_number:.2f}")
        print(f"{'=' * 55}")

        print(f"Reference wave speed: {numerical_wave_speed:.6e} m/s")

        print(
            f"Numerical wave speed (interpolated): "
            f"{propagation['interpolated_numerical_speed']:.6e} m/s"
        )

        print(
            f"Relative error (interpolated): "
            f"{propagation['interpolated_speed_error']:.6f} %"
        )

        print(f"Numerical wave speed (grid): {propagation['numerical_speed']:.6e} m/s")

        print(f"Relative error (grid): {propagation['speed_error']:.6f} %")

        print(
            f"Accepted measurements: "
            f"{propagation['accepted_count']}/{propagation['selected_count']}"
        )

        print(
            f"Rejected measurements: "
            f"{propagation['rejected_count']} "
            f"({propagation['rejection_rate']:.2f} %)"
        )

        print(
            f"Interpolation displacement range: "
            f"[{propagation['displacement_min']:.4f}, "
            f"{propagation['displacement_max']:.4f}] cells"
        )

        # Mur boundary reflection analysis

        reflection = analyze_reflection(
            simulation=simulation,
            cfl_number=cfl_number,
            source_position_index=source_position_index,
            source_center_time=source_center_time,
            source_width=source_width,
            window_width=window_width,
            residual_start_factor=residual_start_factor,
            residual_end_factor=residual_end_factor,
            temporal_threshold=temporal_threshold,
            residual_detection_factor=residual_detection_factor,
        )

        # Store reflection diagnostics

        probe_signals.append(reflection["probe_field"])

        incident_arrivals_theoretical.append(reflection["incident_arrival_theoretical"])

        reflected_arrivals_theoretical.append(
            reflection["reflected_arrival_theoretical"]
        )

        incident_arrivals_numerical.append(reflection["incident_arrival_numerical"])

        reflected_arrivals_numerical.append(reflection["reflected_arrival_numerical"])

        incident_errors.append(reflection["incident_error"])
        reflected_errors.append(reflection["reflected_error"])

        reflection_coefficients.append(reflection["reflection_coefficient"])

        # Reflection results

        print(f"Reflection detected: {reflection['reflection_detected']}")
        print(f"Temporal criterion: {reflection['temporal_criterion']}")
        print(f"Residual criterion: {reflection['residual_criterion']}")

    # Reflection reduction relative to the first valid CFL number
    reference_coefficient = np.nan

    for coefficient in reflection_coefficients:
        if np.isfinite(coefficient):
            reference_coefficient = coefficient
            break

    if not np.isfinite(reference_coefficient):
        print("Reflection reduction not available: no valid reference coefficient.")

    if np.isfinite(reference_coefficient) and reference_coefficient > 0:
        # Calculate reflection reductions
        for cfl_number, coefficient in zip(cfl_values, reflection_coefficients):
            if np.isfinite(coefficient):
                reduction = (
                    (reference_coefficient - coefficient) / reference_coefficient * 100
                )
                print(
                    f"CFL = {cfl_number:.2f}: reflection reduction = {reduction:.2f}%"
                )

            else:
                print(f"CFL = {cfl_number:.2f}: reflection reduction not available")

    # Optional visualizations

    plot_fields(simulation_results)
    plot_energy(simulation_results)
    plot_probe(
        simulation_results,
        probe_signals,
        cfl_values,
        incident_arrivals_theoretical,
        reflected_arrivals_theoretical,
    )
    plot_reflection_coefficient(cfl_values, reflection_coefficients)
    show_plots()


if __name__ == "__main__":
    main()
