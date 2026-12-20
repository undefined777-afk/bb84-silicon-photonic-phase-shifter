
import meep as mp
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import TwoSlopeNorm
from matplotlib.patches import Rectangle

# Units: micrometers
resolution = 20
wl_target = 1.55
freq = 1 / wl_target

# 3D simulation cell
cell_size = mp.Vector3(14, 4, 3)

# Material permittivities
eps_si = 3.48**2
eps_sio2 = 1.44**2

# Silicon strip waveguide: X = propagation, Y = width, Z = height
geometry = [
    mp.Block(
        center=mp.Vector3(0, 0, 0),
        size=mp.Vector3(mp.inf, 0.5, 0.22),
        material=mp.Medium(epsilon=eps_si)
    )
]

# Launch the fundamental guided mode
sources = [
    mp.EigenModeSource(
        src=mp.ContinuousSource(frequency=freq),
        center=mp.Vector3(-4.5, 0, 0),
        size=mp.Vector3(0, 2, 1.5),
        component=mp.Ey,
        eig_band=1,
        direction=mp.X,
        eig_match_freq=True
    )
]

sim = mp.Simulation(
    cell_size=cell_size,
    geometry=geometry,
    default_material=mp.Medium(epsilon=eps_sio2),
    sources=sources,
    boundary_layers=[mp.PML(1.0)],
    resolution=resolution
)

# Run the simulation
sim.run(until=60)

# Extract Ey in the XY plane through the waveguide center
ey_data = sim.get_array(
    center=mp.Vector3(0, 0, 0),
    size=mp.Vector3(10, 2.5, 0),
    component=mp.Ey
)

# Plot the field
fig, ax = plt.subplots(figsize=(12, 5), dpi=180)

vmax = max(float(np.max(np.abs(ey_data))), 1e-12)
norm = TwoSlopeNorm(vmin=-vmax, vcenter=0, vmax=vmax)

im = ax.imshow(
    ey_data.T,
    origin="lower",
    extent=[-5, 5, -1.25, 1.25],
    cmap="RdBu",
    norm=norm,
    interpolation="nearest",
    aspect="auto",
    rasterized=True
)

# Mark the silicon core width in this slice
ax.add_patch(
    Rectangle(
        (-5, -0.25), 10, 0.5,
        fill=False,
        edgecolor="black",
        linestyle="--",
        linewidth=1.0,
        label="Silicon core (schematic)"
    )
)

ax.set_title(
    "1550 nm SOI Waveguide: Electric Field",
    fontsize=14,
    fontweight="semibold",
    pad=12
)
ax.set_xlabel("Propagation direction X (µm)")
ax.set_ylabel("Transverse coordinate Y (µm)")
ax.set_xticks(np.arange(-5, 5.1, 1))
ax.set_yticks(np.arange(-1, 1.26, 0.25))
ax.legend(loc="upper right", fontsize=8)

cbar = fig.colorbar(im, ax=ax, pad=0.025)
cbar.set_label(r"$E_y$ (arbitrary field units)")

fig.tight_layout()
fig.savefig(
    "soi_waveguide_guided_mode.png",
    dpi=300,
    bbox_inches="tight",
    facecolor="white"
)
plt.show()

print("Simulation complete.")
print("Saved soi_waveguide_guided_mode.png")
