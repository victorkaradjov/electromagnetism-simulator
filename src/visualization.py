import matplotlib.pyplot as plt
import numpy as np


def plot_fields(results):
    if len(results) < 2:
        raise ValueError("At least two simulation results are required")
    # Extract simulation results
    result_0 = results[0]
    result_1 = results[-1]

    # Electric field
    electric_max = max(
        np.max(np.abs(result_0["field_snapshots"])),
        np.max(np.abs(result_1["field_snapshots"])),
    )

    fig, axs = plt.subplots(1, 2, figsize=(10, 5))

    image = [
        axs[0].pcolormesh(
            result_0["electric_grid"],
            result_0["snapshot_times"],
            result_0["field_snapshots"],
            vmin=-electric_max,
            vmax=electric_max,
            shading="auto",
            cmap="RdBu_r",
        ),
        axs[1].pcolormesh(
            result_1["electric_grid"],
            result_1["snapshot_times"],
            result_1["field_snapshots"],
            vmin=-electric_max,
            vmax=electric_max,
            shading="auto",
            cmap="RdBu_r",
        ),
    ]

    axs[0].set_title("CFL: 0.5")
    axs[1].set_title("CFL: 1.0")

    for ax in axs:
        ax.set_xlabel("Position z (m)")
        ax.set_ylabel("Time (s)")

    fig.suptitle("Electric field propagation")
    fig.subplots_adjust(right=0.88, top=0.85, wspace=0.25)

    cax = fig.add_axes([0.91, 0.15, 0.02, 0.7])
    fig.colorbar(image[0], cax=cax, label="Electric field Ex (V/m)")

    # Magnetic field
    magnetic_max = max(
        np.max(np.abs(result_0["magnetic_snapshots"])),
        np.max(np.abs(result_1["magnetic_snapshots"])),
    )

    fig, axs = plt.subplots(1, 2, figsize=(10, 5))

    image = [
        axs[0].pcolormesh(
            result_0["magnetic_grid"],
            result_0["magnetic_snapshot_times"],
            result_0["magnetic_snapshots"],
            vmin=-magnetic_max,
            vmax=magnetic_max,
            shading="auto",
            cmap="RdBu_r",
        ),
        axs[1].pcolormesh(
            result_1["magnetic_grid"],
            result_1["magnetic_snapshot_times"],
            result_1["magnetic_snapshots"],
            vmin=-magnetic_max,
            vmax=magnetic_max,
            shading="auto",
            cmap="RdBu_r",
        ),
    ]

    axs[0].set_title("CFL: 0.5")
    axs[1].set_title("CFL: 1.0")

    for ax in axs:
        ax.set_xlabel("Position z (m)")
        ax.set_ylabel("Time (s)")

    fig.suptitle("Magnetic field propagation")
    fig.subplots_adjust(right=0.88, top=0.85, wspace=0.25)

    cax = fig.add_axes([0.91, 0.15, 0.02, 0.7])
    fig.colorbar(image[0], cax=cax, label="Magnetic field Hy (A/m)")



def plot_energy(results):
    if len(results) < 2:
        raise ValueError("At least two simulation results are required")
    # Extract simulation results
    result_0 = results[0]
    result_1 = results[-1]

    fig, axs = plt.subplots(1, 2, figsize=(12, 5))

    for ax, result, cfl in zip(
        axs, [result_0, result_1], [0.5, 1.0]
    ):
        snapshot_times = result["snapshot_times"]

        ax.plot(
            snapshot_times,
            result["electric_energy"],
            label="Electric energy",
        )
        ax.plot(
            snapshot_times,
            result["magnetic_energy"],
            label="Magnetic energy",
        )
        ax.plot(
            snapshot_times,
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
    results, probe_signals, cfl_values, incident_arrivals, reflected_arrivals
):
    fig, axs = plt.subplots(1, 2, figsize=(12, 5))

    for index, ax in zip([0,-1], axs):
        snapshot_times = results[index]["snapshot_times"]

        ax.plot(
            snapshot_times,
            probe_signals[index],
            label=f"CFL number: {cfl_values[index]}",
        )

        ax.axvline(
            incident_arrivals[0],
            linestyle="--",
            color="red",
            label="Incident arrival",
        )

        ax.axvline(
            reflected_arrivals[0],
            linestyle="--",
            color="blue",
            label="Reflected arrival",
        )

        ax.axhline(0, linestyle="--", color="black", alpha=0.5)

        ax.set_xlim(2.1e-9, 2.9e-9)
        ax.set_ylim(-2e-5, 3e-5)

        ax.set_title(f"CFL: {cfl_values[index]}")
        ax.set_xlabel("Time (s)")
        ax.set_ylabel("Electric field Ex (V/m)")
        ax.grid(True, alpha=0.3)
        ax.legend()

    fig.suptitle("Electric field at observation point")
    fig.tight_layout()

def plot_reflection_coefficient(cfl_values, reflection_coefficients):
    # Plot positive reflection coefficients on a logarithmic scale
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
