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

\[
v = \frac{1}{\sqrt{\mu\epsilon}}
\]

where \(\mu\) is the magnetic permeability and \(\epsilon\) is the electric permittivity.

The electromagnetic energy is evaluated using a one-dimensional spatial integration, assuming a unit transverse cross-sectional area.

## Project Structure

```text
fdtd-simulator/
├── docs/
│   ├── theory/
│   └── numerical_methods/
├── src/
│   ├── fdtd/
│   │   ├── fields.py
│   │   ├── grid.py
│   │   ├── source.py
│   │   ├── update.py
│   │   └── simulation.py
│   ├── analysis/
│   │   ├── propagation.py
│   │   └── reflection.py
│   ├── tests/
│   ├── main.py
│   └── visualization.py
├── pytest.ini
└── README.md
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

Install the dependencies:

```bash
pip install numpy matplotlib pytest
```

## Running the Simulation

From the project root, set the source directory in the Python path:

```powershell
$env:PYTHONPATH = "$PWD\src"
python .\src\main.py
```

The simulation will run and display visualizations of electromagnetic field propagation and field energy over time.

## Running the Tests

From the project root:

```powershell
$env:PYTHONPATH = "$PWD\src"
python -m pytest -v
```

## Current Status

The first working version of the 1D FDTD solver has been implemented.

The current implementation includes:

- Electromagnetic field initialization and time-stepping.
- Numerical grid generation using the Yee scheme.
- Gaussian source injection.
- First-order Mur absorbing boundary conditions.
- Energy monitoring.
- Propagation and reflection analysis.
- Automated unit tests.

Current development focuses on validating the numerical implementation, improving test coverage, and documenting the physical and numerical foundations of the solver.

## Future Goals

- Extend the solver to two-dimensional (2D) electromagnetic simulations.
- Introduce different material properties and configurations.
- Implement additional absorbing boundary conditions.
- Investigate numerical dispersion and more advanced numerical methods.
- Explore more complex electromagnetic phenomena.

## Author

**Victor Karadjov**  
Physical Engineering Student — Polytechnique Montréal

[GitHub Profile](https://github.com/victorkaradjov)