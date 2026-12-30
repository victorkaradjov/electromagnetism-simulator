import csv

import matplotlib.pyplot as plt
import numpy as np
from analysis.propagation import analyze_propagation
from fdtd.grid import cell_num
from fdtd.simulation import run_simulation

# Physical parameters

permittivity = 8.8541878128e-12
permeability = 1.25663706212e-6
domain_length = 1.0

theoretical_wave_speed = 1 / np.sqrt(permeability * permittivity)


# Spatial and temporal parameters

spatial_steps = [0.00025, 0.0005, 0.001, 0.002]
cfl_number = 0.75
target_duration = 4e-9


# Source parameters

source_center_time = 0.5e-9
source_width = 0.1e-9
source_amplitude = 1.0


# Propagation analysis parameters

peak_search_offset = 0.05
measurement_start_time = source_center_time + 4 * source_width
measurement_end_fraction = 0.8
interpolation_threshold = 1e-6


# Results storage

relative_errors = []
numerical_wave_speeds = []
time_steps = []
time_step_counts = []


# Run simulations

for spatial_step in spatial_steps:
    time_step = cfl_number * spatial_step / theoretical_wave_speed
    num_time_steps = int(np.ceil(target_duration / time_step))

    time_steps.append(time_step)
    time_step_counts.append(num_time_steps)

    # Grid configuration

    num_cells = cell_num(domain_length, spatial_step)
    source_position_index = num_cells // 2

    # Simulation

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

    # Propagation analysis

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

    # Retrieve simulation results

    numerical_wave_speed = propagation["interpolated_numerical_speed"]

    numerical_wave_speeds.append(numerical_wave_speed)

    relative_error = (
        abs(numerical_wave_speed - theoretical_wave_speed) / theoretical_wave_speed
    )

    relative_errors.append(relative_error)


# Calculate local convergence orders

csv_rows = []

for index, spatial_step in enumerate(spatial_steps):
    if index < len(spatial_steps) - 1:
        local_convergence_order = np.log(
            relative_errors[index] / relative_errors[index + 1]
        ) / np.log(spatial_steps[index] / spatial_steps[index + 1])
    else:
        local_convergence_order = None

    csv_rows.append(
        {
            "spatial_step_mm": spatial_step * 1000,
            "time_step_s": time_steps[index],
            "num_time_steps": time_step_counts[index],
            "simulated_duration_s": (time_steps[index] * time_step_counts[index]),
            "numerical_wave_speed_m_s": numerical_wave_speeds[index],
            "relative_error_percent": 100 * relative_errors[index],
            "local_convergence_order": local_convergence_order,
        }
    )


# Export results to CSV

fieldnames = [
    "spatial_step_mm",
    "time_step_s",
    "num_time_steps",
    "simulated_duration_s",
    "numerical_wave_speed_m_s",
    "relative_error_percent",
    "local_convergence_order",
]

with open(
    "results/data/spatial_convergence.csv",
    mode="w",
    newline="",
    encoding="utf-8",
) as file:
    writer = csv.DictWriter(file, fieldnames=fieldnames)

    writer.writeheader()
    writer.writerows(csv_rows)


# Global convergence analysis

global_convergence_order, log_error_intercept = np.polyfit(
    np.log(spatial_steps),
    np.log(relative_errors),
    1,
)

print(f"Global spatial convergence order: {global_convergence_order:.6f}")


# Generate regression line

fit_spatial_steps = np.geomspace(
    min(spatial_steps),
    max(spatial_steps),
    200,
)

fit_relative_errors = (
    np.exp(log_error_intercept) * fit_spatial_steps**global_convergence_order
)


# Plot convergence results

fig, ax = plt.subplots(figsize=(8, 6))

ax.plot(
    spatial_steps,
    relative_errors,
    marker="o",
    linestyle="none",
    label="Simulation results",
)

ax.plot(
    fit_spatial_steps,
    fit_relative_errors,
    linestyle="-",
    label=f"Linear regression (q = {global_convergence_order:.4f})",
)

ax.set_xscale("log")
ax.set_yscale("log")

ax.set_title(f"Spatial convergence of FDTD solver (CFL = {cfl_number})")
ax.set_xlabel("Spatial step Δx (m)")
ax.set_ylabel("Relative error in propagation speed (-)")

ax.grid(True, which="both", linestyle="--", alpha=0.5)
ax.legend()

fig.tight_layout()

fig.savefig(
    "results/figures/spatial_convergence.png",
    dpi=300,
    bbox_inches="tight",
)

plt.show()
