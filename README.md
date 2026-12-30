# Electromagnetism Simulator

A Python-based numerical simulator for studying and visualizing electromagnetic wave propagation using the Finite-Difference Time-Domain (FDTD) method.

## Overview

This project implements a one-dimensional (1D) electromagnetic simulator based on Maxwell's equations. It uses the Finite-Difference Time-Domain (FDTD) method to calculate the time evolution of electric and magnetic fields in space.

The current implementation models electromagnetic wave propagation in a homogeneous, isotropic, linear, and lossless medium.

The solver uses the Yee scheme, which discretizes the electric and magnetic fields on staggered spatial and temporal grids.

## Numerical Method

The simulator implements the following numerical features:

- One-dimensional electromagnetic wave propagation.
- Yee staggered spatial and temporal discretization.
- Gaussian current-density source.
- First-order Mur absorbing boundary conditions.
- Courant-Friedrichs-Lewy (CFL) stability condition.
- Electric, magnetic, and total electromagnetic energy monitoring.
- Propagation and reflection analysis.
- Field and energy visualization.

The time step is determined using the CFL condition to ensure numerical stability.

## Physical Model and Assumptions

The current solver assumes:

- A homogeneous medium with constant permittivity and permeability.
- An isotropic and linear material.
- No electrical conductivity or material losses.
- No material dispersion.
- One-dimensional wave propagation.

The electromagnetic wave propagation speed is calculated from:

$$
v = \frac{1}{\sqrt{\mu\epsilon}}
$$

where $\mu$ is the magnetic permeability and $\epsilon$ is the electric permittivity.

The electromagnetic energy is evaluated using a one-dimensional spatial integration, assuming a unit transverse cross-sectional area.

## Project Structure

```text
fdtd-simulator/
├── .github/
│   └── workflows/
│       └── tests.yml
├── docs/
│   ├── theory/
│   ├── numerical_methods/
│   └── results/
├── results/
│   ├── data/
│   └── figures/
├── src/
│   ├── fdtd/
│   ├── analysis/
│   ├── experiments/
│   │   ├── mur_reflection.py
│   │   ├── numerical_dispersion.py
│   │   └── spatial_convergence.py
│   ├── tests/
│   ├── main.py
│   └── visualization.py
├── pyproject.toml
├── pytest.ini
├── README.md
└── LICENSE
```

## Technologies

- Python
- NumPy
- Matplotlib
- pytest
- Git and GitHub

## Installation

Clone the repository:

```bash
git clone https://github.com/victorkaradjov/electromagnetism-simulator.git
cd electromagnetism-simulator
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the project and its dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -e .
python -m pip install pytest
```

## Running the Simulation

From the project root:

```powershell
python -m main
```

The simulation runs two configurations using different CFL numbers (0.75 and 1.0), performs propagation and reflection analyses, and displays the resulting visualizations.

## Running the Tests

From the project root:

```powershell
python -m pytest -v
```

This command runs the automated test suite and displays detailed results for each test.

## Current Status

Version 1.0.0 of the 1D FDTD electromagnetic simulator has been implemented and locally validated.

The current implementation includes:

- Electromagnetic field initialization and time-stepping using the Yee scheme.
- Gaussian source injection.
- First-order Mur absorbing boundary conditions.
- Electric, magnetic, and total electromagnetic energy monitoring.
- Numerical propagation and reflection analysis.
- Spatial convergence and numerical dispersion studies.
- Automated unit tests.

The numerical implementation has been evaluated through dedicated experiments. The spatial convergence study produced an observed convergence order of approximately 2.00, consistent with the expected second-order accuracy of the numerical scheme.

The project has also been packaged and successfully installed in an independent Python virtual environment.

## Future Goals

Potential extensions of the simulator include:

- Extending the solver to two-dimensional (2D) electromagnetic simulations.
- Introducing spatially varying material properties and configurations.
- Implementing more advanced absorbing boundary conditions, such as Perfectly Matched Layers (PML).
- Exploring electromagnetic wave propagation in lossy and dispersive media.
- Improving numerical analysis and validation for more complex physical configurations.

## Author

**Victor Karadjov**  
Physical Engineering Student — Polytechnique Montréal

[GitHub Profile](https://github.com/victorkaradjov)