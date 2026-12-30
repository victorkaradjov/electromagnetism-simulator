import csv

import matplotlib.pyplot as plt
import numpy as np

from fdtd.grid import cell_num
from fdtd.simulation import run_sinusoidal_simulation


# Physical properties: vacuum
permittivity = 8.8541878128e-12
permeability = 1.25663706212e-6
wave_speed = 1 / np.sqrt(permeability * permittivity)

# Experiment parameters
cfl_numbers = [0.5]
theoretical_points_per_wavelength = np.arange(4, 41, 1)
simulation_points_per_wavelength = [5, 6, 7, 9, 10]

# Theoretical dispersion
theoretical_results = []

for points_per_wavelength in theoretical_points_per_wavelength:
    for cfl_number in cfl_numbers:
        normalized_phase_velocity = np.pi / (
            points_per_wavelength
            * np.arcsin(
                (1 / cfl_number) * np.sin(cfl_number * np.pi / points_per_wavelength)
            )
        )
        phase_velocity_error_percent = np.abs(normalized_phase_velocity - 1) * 100

        theoretical_results.append(
            (
                points_per_wavelength,
                cfl_number,
                normalized_phase_velocity,
                phase_velocity_error_percent,
            )
        )

# Spatial parameters
domain_length = 1.0
spatial_step = 0.0005
num_cells = cell_num(domain_length, spatial_step)
source_position_index = num_cells // 2

# Numerical simulations
numerical_results = []

for points_per_wavelength in simulation_points_per_wavelength:
    source_frequency = wave_speed / (points_per_wavelength * spatial_step)
    source_period = 1 / source_frequency

    source_start_time = 0.0
    source_rise_time = 3 * source_period
    target_duration = 16 * source_period
    source_amplitude = 1.0

    for cfl_number in cfl_numbers:
        time_step = cfl_number * spatial_step / wave_speed
        num_time_steps = int(np.ceil(target_duration / time_step))

        simulation = run_sinusoidal_simulation(
            domain_length,
            spatial_step,
            permittivity,
            permeability,
            cfl_number,
            num_time_steps,
            source_start_time,
            source_frequency,
            source_amplitude,
            source_position_index,
            source_rise_time,
        )

        probe_1_index = source_position_index + points_per_wavelength
        probe_2_index = probe_1_index + int(np.round(points_per_wavelength / 4))

        electric_snapshots = simulation["field_snapshots"]
        time_values = simulation["snapshot_times"]

        probe_1_signal = electric_snapshots[:, probe_1_index]
        probe_2_signal = electric_snapshots[:, probe_2_index]

        # Fit the steady-state signals to extract their phases
        steady_state_mask = time_values > 5 * source_period
        fit_times = time_values[steady_state_mask]

        angular_frequency = 2 * np.pi * source_frequency
        sin_coefficient = np.sin(angular_frequency * fit_times)
        cos_coefficient = np.cos(angular_frequency * fit_times)
        constant_coefficient = np.ones_like(fit_times)

        coefficient_matrix = np.column_stack(
            (sin_coefficient, cos_coefficient, constant_coefficient)
        )

        solution, *_ = np.linalg.lstsq(
            coefficient_matrix, probe_1_signal[steady_state_mask], rcond=None
        )
        phase_probe_1 = np.arctan2(solution[1], solution[0])

        solution, *_ = np.linalg.lstsq(
            coefficient_matrix, probe_2_signal[steady_state_mask], rcond=None
        )
        phase_probe_2 = np.arctan2(solution[1], solution[0])

        probe_distance = (probe_2_index - probe_1_index) * spatial_step
        phase_difference = np.angle(np.exp(1j * (phase_probe_2 - phase_probe_1)))

        numerical_wavenumber = np.abs(phase_difference) / probe_distance
        numerical_wave_speed = angular_frequency / numerical_wavenumber

        phase_velocity_error_percent = (
            np.abs(numerical_wave_speed - wave_speed) / wave_speed * 100
        )
        normalized_phase_velocity = numerical_wave_speed / wave_speed

        numerical_results.append(
            (
                points_per_wavelength,
                cfl_number,
                normalized_phase_velocity,
                phase_velocity_error_percent,
            )
        )

# Export theoretical and numerical results
csv_rows = []
csv_rows.extend(
    {
        "method": "theory",
        "points_per_wavelength": data[0],
        "cfl_number": data[1],
        "normalized_phase_velocity": data[2],
        "phase_velocity_error_percent": data[3],
    }
    for data in theoretical_results
)

csv_rows.extend(
    {
        "method": "simulation",
        "points_per_wavelength": data[0],
        "cfl_number": data[1],
        "normalized_phase_velocity": data[2],
        "phase_velocity_error_percent": data[3],
    }
    for data in numerical_results
)

fieldnames = [
    "method",
    "points_per_wavelength",
    "cfl_number",
    "normalized_phase_velocity",
    "phase_velocity_error_percent",
]

with open(
    "results/data/numerical_dispersion.csv",
    mode="w",
    newline="",
    encoding="utf-8",
) as file:
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(csv_rows)

# Plot theoretical and numerical phase velocities
fig, ax = plt.subplots(figsize=(9, 6))

ax.axhline(
    1.0,
    color="black",
    linestyle="--",
    linewidth=1,
    label="Non-dispersive phase velocity",
)

for cfl_number in cfl_numbers:
    theoretical_phase_velocity = [
        data[2] for data in theoretical_results if data[1] == cfl_number
    ]
    numerical_phase_velocity = [
        data[2] for data in numerical_results if data[1] == cfl_number
    ]

    ax.plot(
        simulation_points_per_wavelength,
        numerical_phase_velocity,
        marker="o",
        markersize=5,
        linestyle="none",
        label=f"Simulation, CFL = {cfl_number:.2f}",
        zorder=3,
    )

    ax.plot(
        theoretical_points_per_wavelength,
        theoretical_phase_velocity,
        linestyle="-",
        label=f"Theory, CFL = {cfl_number:.2f}",
        zorder=2,
    )

ax.set_title("Numerical dispersion of the 1D Yee scheme")
ax.set_xlabel("Points per wavelength")
ax.set_ylabel(r"Normalized phase velocity ($v_p/c_0$)")
ax.set_xlim(4, 40)
ax.set_ylim(0.89, 1.005)
ax.grid(True, linestyle="--", alpha=0.4)
ax.legend()

fig.tight_layout()
fig.savefig(
    "results/figures/numerical_dispersion.png",
    dpi=300,
    bbox_inches="tight",
)
plt.close(fig)
