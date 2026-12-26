import os
import meep as mp
from meep import mpb
import numpy as np
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

import sys
from pathlib import Path

# Allow access to shared project configuration
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from electrical.config import (
    wavelength, um, n_si, n_sio2,
    rib_width, rib_height,
    slab_width, slab_height
)

# Configurable simulation parameters for convergence testing
resolution = int(os.environ.get("MPB_RESOLUTION", "128"))
cell_width = float(os.environ.get("MPB_WIDTH", "4.0"))
cell_height = float(os.environ.get("MPB_HEIGHT", "4.0"))

wavelength_um = wavelength / um

os.makedirs("results/data", exist_ok=True)
os.makedirs("results/figures", exist_ok=True)

# Define the transverse simulation cell
cell_size = mp.Vector3(cell_width, cell_height, 0)
geometry_lattice = mp.Lattice(size=cell_size)

# Relative permittivities at 1550 nm
eps_si = n_si**2
eps_sio2 = n_sio2**2

# Rib geometry matching the electrical simulation
# Convert shared geometry from cm to um
rib_width_um = rib_width / um
rib_height_um = rib_height / um
slab_width_um = slab_width / um
slab_height_um = slab_height / um

etch_depth_um = rib_height_um - slab_height_um

geometry = [
    # Silicon slab
    mp.Block(
        center=mp.Vector3(0, slab_height_um / 2, 0),
        size=mp.Vector3(slab_width_um, slab_height_um, mp.inf),
        material=mp.Medium(epsilon=eps_si)
    ),

    # Raised silicon rib
    mp.Block(
        center=mp.Vector3(
            0,
            slab_height_um + etch_depth_um / 2,
            0
        ),
        size=mp.Vector3(rib_width_um, etch_depth_um, mp.inf),
        material=mp.Medium(epsilon=eps_si)
    )
]

# Normalized optical frequency
target_freq = 1 / wavelength_um

# Initialize electromagnetic eigenmode solver
ms = mpb.ModeSolver(
    geometry_lattice=geometry_lattice,
    geometry=geometry,
    default_material=mp.Medium(epsilon=eps_sio2),
    resolution=resolution,
    num_bands=1
)

# Search for propagation constant along Z
k_direction = mp.Vector3(0, 0, 1)
k_guess = target_freq * 2.5

print("--- Simulation Configuration ---")
print(f"Resolution: {resolution} pixels/um")
print(f"Cell: {cell_width} x {cell_height} um")
print(f"Grid spacing: {1000 / resolution:.4f} nm")

k_magnitudes = ms.find_k(
    mp.NO_PARITY,
    target_freq,
    1,
    1,
    k_direction,
    1e-6,
    k_guess,
    k_guess * 0.1,
    k_guess * 4.0
)

# Calculate modal effective index
k_z = k_magnitudes[0]
n_eff = k_z / target_freq

# Solve at the converged propagation constant
ms.k_points = [mp.Vector3(0, 0, k_z)]
ms.run()

# Extract normalized group velocity and group index
group_velocity = ms.compute_group_velocity_component(
    mp.Vector3(0, 0, 1)
)[0]

n_group = 1 / group_velocity

# Extract relative permittivity distribution
epsilon = np.squeeze(np.asarray(ms.get_epsilon()))

# Extract complex electric field components
E = np.squeeze(
    np.asarray(ms.get_efield(1, bloch_phase=False))
)

Ex = E[:, :, 0]
Ey = E[:, :, 1]
Ez = E[:, :, 2]

# Calculate total squared electric field magnitude
E_squared = (
    np.abs(Ex)**2
    + np.abs(Ey)**2
    + np.abs(Ez)**2
)

# Calculate electric field component fractions
total = np.sum(E_squared)

Ex_fraction = np.sum(np.abs(Ex)**2) / total
Ey_fraction = np.sum(np.abs(Ey)**2) / total
Ez_fraction = np.sum(np.abs(Ez)**2) / total

# Check optical field decay near simulation boundaries
edge_max = max(
    np.max(E_squared[0, :]),
    np.max(E_squared[-1, :]),
    np.max(E_squared[:, 0]),
    np.max(E_squared[:, -1])
)

boundary_ratio = edge_max / np.max(E_squared)

# Export electromagnetic mode data
np.savez_compressed(
    "results/data/optical_mode_rib.npz",
    Ex=Ex,
    Ey=Ey,
    Ez=Ez,
    E_squared=E_squared,
    epsilon=epsilon,
    n_eff=n_eff,
    n_group=n_group,
    wavelength_um=wavelength_um,
    resolution=resolution,
    cell_width_um=cell_width,
    cell_height_um=cell_height,
    boundary_ratio=boundary_ratio
)

print("\n--- Optical Mode Results ---")
print(f"Converged k_z: {k_z:.8f}")
print(f"Effective index: {n_eff:.8f}")
print(f"Group index: {n_group:.8f}")
print(f"Normalized group velocity: {group_velocity:.8f}")
print(f"Permittivity shape: {epsilon.shape}")

print("\n--- Field Component Fractions ---")
print(f"Ex: {100 * Ex_fraction:.2f}%")
print(f"Ey: {100 * Ey_fraction:.2f}%")
print(f"Ez: {100 * Ez_fraction:.2f}%")

print("\n--- Boundary Confinement ---")
print(f"Boundary-to-peak field ratio: {boundary_ratio:.6e}")

# Normalize field for visualization
E_normalized = E_squared / np.max(E_squared)

fig, ax = plt.subplots(figsize=(8, 6))

im = ax.imshow(
    E_normalized.T,
    origin="lower",
    extent=[
        -cell_width / 2,
        cell_width / 2,
        -cell_height / 2,
        cell_height / 2
    ],
    cmap="inferno"
)

# Mark silicon slab
ax.add_patch(
    Rectangle(
        (-1.5, 0),
        3.0, 0.09,
        fill=False,
        edgecolor="white",
        linestyle="--",
        label="Silicon slab"
    )
)

# Mark raised silicon rib
ax.add_patch(
    Rectangle(
        (-0.25, 0.09),
        0.5, 0.13,
        fill=False,
        edgecolor="cyan",
        linestyle="--",
        label="Silicon rib"
    )
)

fig.colorbar(im, ax=ax, label="Normalized |E|²")

ax.set_xlabel("X (um)")
ax.set_ylabel("Y (um)")
ax.set_title(
    f"Rib Waveguide Mode at 1550 nm\n"
    f"Resolution: {resolution} pixels/um"
)

ax.set_xlim(-1.6, 1.6)
ax.set_ylim(-0.6, 0.6)
ax.legend()

fig.tight_layout()

fig.savefig(
    "results/figures/mpb_rib_mode.png",
    dpi=300
)

plt.close(fig)