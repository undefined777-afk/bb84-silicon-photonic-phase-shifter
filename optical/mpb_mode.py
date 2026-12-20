import meep as mp
from meep import mpb
import numpy as np
import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

# 1 MPB unit = 1 micrometer
# Define the 2D cross-section cell (X and Y). Propagation is along Z.
# Make the cell large enough so the fields decay before hitting the edges.
cell_size = mp.Vector3(4.0, 4.0, 0)
geometry_lattice = mp.Lattice(size=cell_size)


eps_si = 3.48**2    # Silicon core
eps_sio2 = 1.44**2  # Oxide cladding

# Geometry: Core is 0.5um wide (X) and 0.22um tall (Y). Infinite along Z.
geometry = [
    mp.Block(
        center=mp.Vector3(0, 0, 0),
        size=mp.Vector3(0.5, 0.22, mp.inf),
        material=mp.Medium(epsilon=eps_si)
    )
]

# Target frequency for 1550 nm (1 / 1.55)
target_freq = 1 / 1.55

# Define the solver with the lattice, geometry, and cladding background
ms = mpb.ModeSolver(
    geometry_lattice=geometry_lattice,
    geometry=geometry,
    default_material=mp.Medium(epsilon=eps_sio2),
    resolution=128 # Pixels per micrometer
)

# Tell MPB to search for the propagation constant (k) along the Z axis 
k_direction = mp.Vector3(0, 0, 1)
k_guess = target_freq * 2.5 

print("---- Finding k-vector for target wavelength 1550nm ----")

# Using mp.NO_PARITY satisfies the first required argument so parameters map correctly
k_magnitudes = ms.find_k(
    mp.NO_PARITY,     # 1. Parity constraint (none)
    target_freq,      # 2. Our target frequency
    1,                # 3. Band number min (1 = fundamental mode)
    1,                # 4. Band number max
    k_direction,      # 5. Propagation direction vector
    1e-6,             # 6. Tolerance for convergence
    k_guess,          # 7. Initial guess for k magnitude
    k_guess * 0.1,    # 8. Minimum value for k search boundary
    k_guess * 4.0     # 9. Maximum value for k search boundary
)

# Extract the converged k-value from the returned list
k_z = k_magnitudes[0]
n_eff = k_z / target_freq

print(f"\nTarget Frequency: {target_freq:.4f}")
print(f"Converged k_z:    {k_z:.4f}")
print(f"Calculated neff:  {n_eff:.4f}")

# Solve at the converged propagation constant
ms.k_points = [mp.Vector3(0, 0, k_z)]
ms.run()

group_velocity = ms.compute_group_velocity_component(
    mp.Vector3(0, 0, 1)
)[0]

n_group = 1 / group_velocity

epsilon = np.squeeze(np.asarray(ms.get_epsilon()))

print("Normalized group velocity:", group_velocity)
print("Group index:", n_group)
print("Permittivity shape:", epsilon.shape)

# Retrieve the fundamental mode's electric field
E = np.squeeze(np.asarray(ms.get_efield(1, bloch_phase=False)))

# Separate vector components
Ex = E[:, :, 0]
Ey = E[:, :, 1]
Ez = E[:, :, 2]

# Calculate squared field magnitude
E_squared = np.abs(Ex)**2 + np.abs(Ey)**2 + np.abs(Ez)**2

np.savez_compressed(
    "results/data/optical_mode.npz",
    Ex=Ex,
    Ey=Ey,
    Ez=Ez,
    E_squared=E_squared,
    n_eff=n_eff,
    wavelength_um=1.55,
    resolution=128,
    cell_width_um=4.0,
    cell_height_um=4.0,
    n_group=n_group,
    epsilon=epsilon,
)

total = np.sum(E_squared)

print("\nElectric field component fractions:")
print(f"Ex: {100 * np.sum(np.abs(Ex)**2) / total:.2f}%")
print(f"Ey: {100 * np.sum(np.abs(Ey)**2) / total:.2f}%")
print(f"Ez: {100 * np.sum(np.abs(Ez)**2) / total:.2f}%")

E_normalized = E_squared / np.max(E_squared)

fig, ax = plt.subplots(figsize=(8, 6))

im = ax.imshow(
    E_normalized.T,
    origin="lower",
    extent=[-2, 2, -2, 2],
    cmap="inferno"
)

# Mark silicon waveguide boundaries
ax.add_patch(
    Rectangle(
        (-0.25, -0.11),
        0.5, 0.22,
        fill=False,
        edgecolor="white",
        linestyle="--",
        label="Silicon core"
    )
)

fig.colorbar(im, ax=ax, label="Normalized |E|²")

ax.set_xlabel("X (µm)")
ax.set_ylabel("Y (µm)")
ax.set_title("Fundamental Optical Mode at 1550 nm")
ax.set_xlim(-0.8, 0.8)
ax.set_ylim(-0.6, 0.6)
ax.legend()

fig.tight_layout()
fig.savefig("results/figures/mpb_fundamental_mode.png", dpi=300)

plt.close(fig)

