import matplotlib.pyplot as plt
import numpy as np


def plot_fields(*results, cfl_values):
    if len(results) < 2:
        raise ValueError("At least two simulation results are required")

    selected_results = [results[0], results[-1]]
    selected_cfl = [cfl_values[0], cfl_values[-1]]

    # Electric field
    electric_max = max(
        np.max(np.abs(result["field_snapshots"])) for result in selected_results
    )

    fig, axs = plt.subplots(1, 2, figsize=(12, 5))

    for ax, result, cfl in zip(axs, selected_results, selected_cfl):
        image = ax.pcolormesh(
            result["electric_grid"],
            result["snapshot_times"],
            result["field_snapshots"],
            vmin=-electric_max,
            vmax=electric_max,
            shading="auto",
            cmap="RdBu_r",
        )

        ax.set_title(f"CFL: {cfl}")
        ax.set_xlabel("Position z (m)")
        ax.set_ylabel("Time (s)")

    cax = fig.add_axes([0.91, 0.15, 0.02, 0.7])
    colorbar = fig.colorbar(
        image,
        cax=cax,
    )
    colorbar.set_label(
        "Electric field Ex (V/m)",
        rotation=90,
        labelpad=15,
        fontsize=10,
    )

    # Magnetic field
    magnetic_max = max(
        np.max(np.abs(result["magnetic_snapshots"])) for result in selected_results
    )

    fig, axs = plt.subplots(1, 2, figsize=(12, 5))

    for ax, result, cfl in zip(axs, selected_results, selected_cfl):
        image = ax.pcolormesh(
            result["magnetic_grid"],
            result["magnetic_snapshot_times"],
            result["magnetic_snapshots"],
            vmin=-magnetic_max,
            vmax=magnetic_max,
            shading="auto",
            cmap="RdBu_r",
        )

        ax.set_title(f"CFL: {cfl}")
        ax.set_xlabel("Position z (m)")
        ax.set_ylabel("Time (s)")

    fig.suptitle("Magnetic field propagation")
    cax = fig.add_axes([0.91, 0.15, 0.02, 0.7])
    colorbar = fig.colorbar(
        image,
        cax=cax,
    )
    colorbar.set_label("Magnetic field Hy (A/m)", rotation=90, labelpad=15, fontsize=10)


def plot_energy(*results, cfl_values):
    if len(results) < 2:
        raise ValueError("At least two simulation results are required")

    selected_results = [results[0], results[-1]]
    selected_cfl = [cfl_values[0], cfl_values[-1]]

    fig, axs = plt.subplots(1, 2, figsize=(12, 5))

    for ax, result, cfl in zip(axs, selected_results, selected_cfl):
        energy_times = result["energy_times"]

        ax.plot(
            energy_times,
            result["electric_energy"],
            label="Electric energy",
        )
        ax.plot(
            energy_times,
            result["magnetic_energy"],
            label="Magnetic energy",
        )
        ax.plot(
            energy_times,
            result["total_energy"],
            label="Total energy",
        )

        ax.set_title(f"CFL: {cfl}")
        ax.set_xlabel("Time (s)")
        ax.set_ylabel("Energy (J)")
        ax.grid(True, alpha=0.3)
        ax.legend()

    fig.suptitle("Electromagnetic energy")
    fig.tight_layout()


def plot_probe(
    results,
    probe_signals,
    cfl_values,
    incident_arrivals,
    reflected_arrivals,
):
    fig, axs = plt.subplots(1, 2, figsize=(12, 5))

    for index, ax in zip([0, -1], axs):
        snapshot_times = results[index]["snapshot_times"]

        ax.plot(
            snapshot_times,
            probe_signals[index],
            label=f"CFL number: {cfl_values[index]}",
        )

        ax.axvline(
            incident_arrivals[index],
            linestyle="--",
            color="red",
            label="Incident arrival",
        )

        ax.axvline(
            reflected_arrivals[index],
            linestyle="--",
            color="blue",
            label="Reflected arrival",
        )

        ax.axhline(0, linestyle="--", color="black", alpha=0.5)

        ax.set_xlabel("Time (s)")
        ax.set_ylabel("Electric field Ex (V/m)")
        ax.grid(True, alpha=0.3)
        ax.legend()

    fig.suptitle("Electric field at observation point")
    fig.tight_layout()


def plot_reflection_coefficient(cfl_values, reflection_coefficients):
    cfl_values = np.asarray(cfl_values)
    reflection_coefficients = np.asarray(reflection_coefficients)

    valid = np.isfinite(reflection_coefficients) & (reflection_coefficients > 0)

    fig, ax = plt.subplots(figsize=(8, 5))

    ax.plot(
        cfl_values[valid],
        reflection_coefficients[valid],
        marker="o",
    )

    ax.set_xlabel("CFL number")
    ax.set_ylabel("Reflection coefficient")
    ax.set_title("Mur boundary reflection coefficient")

    ax.set_yscale("log")
    ax.grid(True, which="both", alpha=0.3)

    fig.tight_layout()


def show_plots():
    plt.show()
