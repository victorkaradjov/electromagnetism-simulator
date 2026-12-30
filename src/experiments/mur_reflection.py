import csv

import matplotlib.pyplot as plt
import numpy as np
from analysis.reflection import analyze_reflection
from fdtd.grid import cell_num
from fdtd.simulation import run_simulation

# Spatial parameters

domain_length = 1.0
spatial_step = 0.0005


# Physical properties: vacuum

permittivity = 8.8541878128e-12
permeability = 1.25663706212e-6

theoretical_wave_speed = 1 / np.sqrt(permeability * permittivity)


# Time-step parameters

cfl_numbers = [0.5, 0.75, 0.9, 0.99, 1.0]
target_duration = 4e-9


# Source parameters

source_center_time = 0.5e-9
source_width = 0.1e-9
source_amplitude = 1.0


# Grid configuration

num_cells = cell_num(domain_length, spatial_step)
source_position_index = num_cells // 2


# Mur reflection analysis parameters

window_width = 3 * source_width

residual_start_factor = 3
residual_end_factor = 8

temporal_threshold = 0.1 * source_width
residual_detection_factor = 10


# Results storage

csv_rows = []


# Run simulations

for cfl_number in cfl_numbers:
    time_step = cfl_number * spatial_step / theoretical_wave_speed
    num_time_steps = int(np.ceil(target_duration / time_step))

    simulated_duration = time_step * num_time_steps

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

    # Reflection analysis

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

    # Store simulation results

    csv_rows.append(
        {
            "cfl_number": cfl_number,
            "spatial_step_m": spatial_step,
            "time_step_s": time_step,
            "num_time_steps": num_time_steps,
            "simulated_duration_s": simulated_duration,
            "reflection_coefficient": reflection["reflection_coefficient"],
            "reflection_detected": reflection["reflection_detected"],
            "incident_arrival_theoretical_s": (
                reflection["incident_arrival_theoretical"]
            ),
            "incident_arrival_numerical_s": (reflection["incident_arrival_numerical"]),
            "reflected_arrival_theoretical_s": (
                reflection["reflected_arrival_theoretical"]
            ),
            "reflected_arrival_numerical_s": (
                reflection["reflected_arrival_numerical"]
            ),
            "temporal_criterion": reflection["temporal_criterion"],
            "residual_criterion": reflection["residual_criterion"],
            "incident_peak_v_m": reflection["incident_peak"],
            "reflected_peak_v_m": reflection["reflected_peak"],
            "residual_peak_v_m": reflection["residual_peak"],
            "residual_percentile_95_v_m": (reflection["residual_percentile_95"]),
            "reflected_peak_index": reflection["reflected_peak_index"],
        }
    )


# Export results to CSV

fieldnames = [
    "cfl_number",
    "spatial_step_m",
    "time_step_s",
    "num_time_steps",
    "simulated_duration_s",
    "reflection_coefficient",
    "reflection_detected",
    "incident_arrival_theoretical_s",
    "incident_arrival_numerical_s",
    "reflected_arrival_theoretical_s",
    "reflected_arrival_numerical_s",
    "temporal_criterion",
    "residual_criterion",
    "incident_peak_v_m",
    "reflected_peak_v_m",
    "residual_peak_v_m",
    "residual_percentile_95_v_m",
    "reflected_peak_index",
]

with open(
    "results/data/mur_reflection.csv",
    mode="w",
    newline="",
    encoding="utf-8",
) as file:
    writer = csv.DictWriter(file, fieldnames=fieldnames)

    writer.writeheader()
    writer.writerows(csv_rows)


# Prepare reflection measurements

cfl_array = np.array(
    [row["cfl_number"] for row in csv_rows],
    dtype=float,
)

reflection_coefficients = np.array(
    [row["reflection_coefficient"] for row in csv_rows],
    dtype=float,
)

valid_measurements = (
    np.array(
        [row["reflection_detected"] for row in csv_rows],
        dtype=bool,
    )
    & np.isfinite(reflection_coefficients)
    & (reflection_coefficients > 0)
)


# Plot reflection coefficient

fig, ax = plt.subplots(figsize=(9, 5))

ax.plot(
    cfl_array[valid_measurements],
    reflection_coefficients[valid_measurements],
    marker="o",
    linestyle="-",
    label="Validated measurements",
)


# Identify non-validated measurements

invalid_cfl_numbers = cfl_array[~valid_measurements]

if len(invalid_cfl_numbers) > 0:
    invalid_values = ", ".join(f"{cfl:.2f}" for cfl in invalid_cfl_numbers)

    ax.text(
        0.03,
        0.04,
        f"Not validated: CFL = {invalid_values}",
        transform=ax.transAxes,
    )


# Configure plot

ax.set_yscale("log")

ax.set_title("Measured reflection coefficient of the first-order Mur boundary")
ax.set_xlabel("Courant number (CFL)")
ax.set_ylabel("Electric-field amplitude reflection coefficient (-)")

ax.set_xticks([0.50, 0.75, 0.90, 1.00])
ax.set_xlim(0.48, 1.02)

ax.grid(True, which="both", linestyle="--", alpha=0.5)
ax.legend()

fig.tight_layout()


# Save and display figure

fig.savefig(
    "results/figures/mur_reflection.png",
    dpi=300,
    bbox_inches="tight",
)

plt.show()
