import numpy as np
from .fields import initialize_fields
from .source import gaussian_source, sinusoidal_source, cosine_ramp_envelope
from .grid import create_grid
from .update import (
    apply_mur_boundaries,
    update_electric_field,
    update_magnetic_field,
)


def _run_simulation(
    domain_length,
    spatial_step,
    permittivity,
    permeability,
    cfl_number,
    num_time_steps,
    source_amplitude,
    source_position_index,
    source_generator,
):
    # Validate the number of time steps
    if isinstance(num_time_steps, (bool, np.bool_)) or not isinstance(
        num_time_steps, (int, np.integer)
    ):
        raise TypeError("num_time_steps must be an integer")

    if num_time_steps <= 0:
        raise ValueError("num_time_steps must be positive")

    # Validate spatial parameters
    spatial_parameters = {
        "domain_length": domain_length,
        "spatial_step": spatial_step,
    }

    for name, value in spatial_parameters.items():
        if isinstance(value, (bool, np.bool_)) or not isinstance(
            value, (int, float, np.integer, np.floating)
        ):
            raise TypeError(f"{name} must be a real numeric scalar")

        if not np.isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be positive and finite")

    # Validate physical parameters
    physical_parameters = {
        "permittivity": permittivity,
        "permeability": permeability,
    }

    for name, value in physical_parameters.items():
        if isinstance(value, (bool, np.bool_)) or not isinstance(
            value, (int, float, np.integer, np.floating)
        ):
            raise TypeError(f"{name} must be a real numeric scalar")

        if not np.isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be positive and finite")

    # Validate CFL number
    if isinstance(cfl_number, (bool, np.bool_)) or not isinstance(
        cfl_number, (int, float, np.integer, np.floating)
    ):
        raise TypeError("cfl_number must be a real numeric scalar")

    if not np.isfinite(cfl_number) or not 0 < cfl_number <= 1:
        raise ValueError("CFL number must be in the interval (0, 1]")

    # Validate source parameters
    source_parameters = {
        "source_amplitude": source_amplitude,
    }

    for name, value in source_parameters.items():
        if isinstance(value, (bool, np.bool_)) or not isinstance(
            value, (int, float, np.integer, np.floating)
        ):
            raise TypeError(f"{name} must be a real numeric scalar")

        if not np.isfinite(value):
            raise ValueError(f"{name} must be finite")

    if not callable(source_generator):
        raise TypeError("source_generator must be callable")

    # Create spatial grids
    num_cells, electric_grid, magnetic_grid = create_grid(
        domain_length,
        spatial_step,
    )

    # Validate source position index
    if isinstance(source_position_index, (bool, np.bool_)) or not isinstance(
        source_position_index, (int, np.integer)
    ):
        raise TypeError("source_position_index must be an integer")

    if not 1 <= source_position_index <= num_cells - 1:
        raise ValueError("Source position index must be between 1 and num_cells - 1")

    # Calculate electromagnetic wave propagation speed
    wave_speed = 1 / np.sqrt(permeability * permittivity)

    # Calculate time step using the CFL condition
    time_step = cfl_number * spatial_step / wave_speed

    # Initialize electromagnetic fields
    electric_field, magnetic_field = initialize_fields(num_cells)

    # Initialize data storage
    field_snapshots = []
    magnetic_snapshots = []

    snapshot_times = []
    magnetic_snapshot_times = []

    electric_energy = []
    magnetic_energy = []
    total_energy = []
    energy_times = []

    # FDTD time-stepping loop
    for time_index in range(num_time_steps):
        # Evaluate source at the half-time step
        source_time = (time_index + 0.5) * time_step

        # Store previous electric field for Mur boundary conditions
        previous_electric_field = electric_field.copy()

        # Update magnetic field: H^(n+1/2)
        magnetic_field = update_magnetic_field(
            electric_field,
            magnetic_field,
            time_step,
            spatial_step,
            permeability,
        )

        magnetic_snapshots.append(magnetic_field.copy())
        magnetic_snapshot_times.append((time_index + 0.5) * time_step)

        source = source_generator(
            source_time,
            source_amplitude,
            num_cells,
            source_position_index,
        )

        # Update electric field: E^(n+1)
        electric_field = update_electric_field(
            electric_field,
            magnetic_field,
            time_step,
            spatial_step,
            permittivity,
            source,
        )

        # Apply Mur absorbing boundary conditions
        electric_field = apply_mur_boundaries(
            electric_field,
            previous_electric_field,
            cfl_number,
        )

        field_snapshots.append(electric_field.copy())
        snapshot_times.append((time_index + 1) * time_step)

        # Synchronize electric field to the half-time step
        synchronized_electric_field = (previous_electric_field + electric_field) / 2

        # Calculate synchronized electric energy
        electric_energy.append(
            0.5
            * permittivity
            * spatial_step
            * (
                0.5 * synchronized_electric_field[0] ** 2
                + np.sum(synchronized_electric_field[1:-1] ** 2)
                + 0.5 * synchronized_electric_field[-1] ** 2
            )
        )

        # Calculate magnetic energy
        magnetic_energy.append(
            0.5 * permeability * spatial_step * np.sum(magnetic_field**2)
        )

        # Calculate total electromagnetic energy
        total_energy.append(electric_energy[-1] + magnetic_energy[-1])

        # Store energy evaluation time
        energy_times.append((time_index + 0.5) * time_step)

    # Convert stored data to NumPy arrays
    return {
        "wave_speed": wave_speed,
        "time_step": time_step,
        "num_cells": num_cells,
        "electric_grid": electric_grid,
        "magnetic_grid": magnetic_grid,
        "field_snapshots": np.array(field_snapshots),
        "magnetic_snapshots": np.array(magnetic_snapshots),
        "snapshot_times": np.array(snapshot_times),
        "magnetic_snapshot_times": np.array(magnetic_snapshot_times),
        "electric_energy": np.array(electric_energy),
        "magnetic_energy": np.array(magnetic_energy),
        "total_energy": np.array(total_energy),
        "energy_times": np.array(energy_times),
        "final_electric_field": electric_field,
        "final_magnetic_field": magnetic_field,
    }


def run_simulation(
    domain_length,
    spatial_step,
    permittivity,
    permeability,
    cfl_number,
    num_time_steps,
    source_center_time,
    source_width,
    source_amplitude,
    source_position_index,
):

    if isinstance(source_center_time, (bool, np.bool_)) or not isinstance(
        source_center_time, (int, float, np.integer, np.floating)
    ):
        raise TypeError("source_center_time must be a real numeric scalar")

    if not np.isfinite(source_center_time):
        raise ValueError("source_center_time must be finite")

    if isinstance(source_width, (bool, np.bool_)) or not isinstance(
        source_width, (int, float, np.integer, np.floating)
    ):
        raise TypeError("source_width must be a real numeric scalar")

    if not np.isfinite(source_width) or source_width <= 0:
        raise ValueError("source_width must be finite and strictly positive")

    def gaussian_generator(
        source_time,
        source_amplitude,
        num_cells,
        source_position_index,
    ):
        return gaussian_source(
            source_time,
            source_center_time,
            source_width,
            source_amplitude,
            num_cells,
            source_position_index,
        )

    return _run_simulation(
        domain_length=domain_length,
        spatial_step=spatial_step,
        permittivity=permittivity,
        permeability=permeability,
        cfl_number=cfl_number,
        num_time_steps=num_time_steps,
        source_amplitude=source_amplitude,
        source_position_index=source_position_index,
        source_generator=gaussian_generator,
    )


def run_sinusoidal_simulation(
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
):
    if isinstance(source_start_time, (bool, np.bool_)) or not isinstance(
        source_start_time, (int, float, np.integer, np.floating)
    ):
        raise TypeError("source_start_time must be a real numeric scalar")

    if not np.isfinite(source_start_time):
        raise ValueError("source_start_time must be finite")

    if isinstance(source_frequency, (bool, np.bool_)) or not isinstance(
        source_frequency, (int, float, np.integer, np.floating)
    ):
        raise TypeError("source_frequency must be a real numeric scalar")

    if not np.isfinite(source_frequency) or source_frequency <= 0:
        raise ValueError("source_frequency must be finite and strictly positive")

    if isinstance(source_rise_time, (bool, np.bool_)) or not isinstance(
        source_rise_time, (int, float, np.integer, np.floating)
    ):
        raise TypeError("source_rise_time must be a real numeric scalar")

    if not np.isfinite(source_rise_time) or source_rise_time <= 0:
        raise ValueError("source_rise_time must be finite and strictly positive")

    def sinusoidal_generator(
        source_time,
        source_amplitude,
        num_cells,
        source_position_index,
    ):

        amplitude_envelope = cosine_ramp_envelope(
            source_time, source_start_time, source_rise_time
        )

        return sinusoidal_source(
            source_time,
            source_start_time,
            source_amplitude,
            source_frequency,
            amplitude_envelope,
            num_cells,
            source_position_index,
        )

    return _run_simulation(
        domain_length=domain_length,
        spatial_step=spatial_step,
        permittivity=permittivity,
        permeability=permeability,
        cfl_number=cfl_number,
        num_time_steps=num_time_steps,
        source_amplitude=source_amplitude,
        source_position_index=source_position_index,
        source_generator=sinusoidal_generator,
    )
