import numpy as np
from scipy.interpolate import LinearNDInterpolator
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from electrical.config import (
    um, x_min, x_max,
    x_rib_left, x_rib_right,
    y_bottom, y_slab, y_top
)

# Load electrical and optical simulation results
electrical = np.load("electro_optical/material_maps.npz")
optical = np.load("results/data/optical_mode_rib.npz")

voltages = electrical["voltages_V"]

# Convert electrical coordinates from cm to um
x_e = electrical["x_cm"] / um
y_e = electrical["y_cm"] / um

# Load electrical material perturbations
dn = electrical["delta_n"]
alpha = electrical["alpha_cm1"]

# Load optical mode
E_squared = optical["E_squared"]
epsilon = optical["epsilon"]

nx, ny = E_squared.shape

width = float(optical["cell_width_um"])
height = float(optical["cell_height_um"])

# Reconstruct the periodic MPB coordinate grid
x = np.linspace(-width / 2, width / 2, nx, endpoint=False)
y = np.linspace(-height / 2, height / 2, ny, endpoint=False)

X, Y = np.meshgrid(x, y, indexing="ij")

# Identify silicon slab and raised rib
# Silicon slab
slab = (
    (X >= x_min / um) &
    (X <= x_max / um) &
    (Y >= y_bottom / um) &
    (Y <= y_slab / um)
)

# Raised silicon rib
rib = (
    (X >= x_rib_left / um) &
    (X <= x_rib_right / um) &
    (Y >= y_slab / um) &
    (Y <= y_top / um)
)

silicon = slab | rib

# Interpolate all voltage states onto silicon grid points
points = np.column_stack((x_e, y_e))
targets = np.column_stack((X[silicon], Y[silicon]))

dn_interp = LinearNDInterpolator(points, dn.T)
alpha_interp = LinearNDInterpolator(points, alpha.T)

dn_values = dn_interp(targets)
alpha_values = alpha_interp(targets)

# Reject invalid interpolation results
if not np.all(np.isfinite(dn_values)):
    raise ValueError("Invalid index interpolation inside silicon")

if not np.all(np.isfinite(alpha_values)):
    raise ValueError("Invalid absorption interpolation inside silicon")

# Set material perturbations to zero outside silicon
dn_grid = np.zeros((dn.shape[0], nx, ny))
alpha_grid = np.zeros_like(dn_grid)

dn_grid[:, silicon] = dn_values.T
alpha_grid[:, silicon] = alpha_values.T

# Save aligned material maps
np.savez_compressed(
    "electro_optical/aligned_maps.npz",
    x_um=x,
    y_um=y,
    voltages_V=voltages,
    delta_n=dn_grid,
    alpha_cm1=alpha_grid,
    silicon_mask=silicon
)

# Estimate electric energy confinement in silicon
energy = epsilon * E_squared
confinement = np.sum(energy[silicon]) / np.sum(energy)

print("Aligned index map:", dn_grid.shape)
print("Aligned absorption map:", alpha_grid.shape)
print("Silicon grid points:", np.sum(silicon))
print(f"Silicon confinement: {100 * confinement:.2f}%")

print(f"Maximum dn at -1 V: {np.max(dn_grid[-1]):.6e}")
print(f"Maximum |dn| at 0 V: {np.max(np.abs(dn_grid[0])):.6e}")

# Visualize electrical and optical alignment
fig, axes = plt.subplots(1, 3, figsize=(15, 5))

maps = [
    E_squared / np.max(E_squared),
    dn_grid[-1],
    dn_grid[-1] * E_squared / np.max(E_squared)
]

titles = [
    "Normalized optical field",
    "Material index change at -1 V",
    "Field-weighted index change"
]

for ax, values, title in zip(axes, maps, titles):
    im = ax.pcolormesh(
        x, y, values.T,
        shading="nearest",
        cmap="inferno"
    )

    ax.contour(x, y, silicon.T, levels=[0.5], colors="cyan")

    ax.set_title(title)
    ax.set_xlabel("X (um)")
    ax.set_ylabel("Y (um)")
    ax.set_xlim(-0.65, 0.65)
    ax.set_ylim(-0.25, 0.45)
    ax.set_aspect("equal")

    fig.colorbar(im, ax=ax)

fig.tight_layout()
fig.savefig("results/figures/grid_alignment.png", dpi=300)
plt.close(fig)