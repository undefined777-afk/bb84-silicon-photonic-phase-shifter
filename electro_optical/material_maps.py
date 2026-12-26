import numpy as np
from soref_bennett import plasma_dispersion

# Load electrical simulation results
data = np.load("electrical/carrier_data_2d.npz")

voltages = data["voltages_V"]

x_cm = data["x_cm"]
y_cm = data["y_cm"]

electrons = data["electron_sweep_cm3"]
holes = data["hole_sweep_cm3"]

# Use the zero-bias state as our reference
n0 = electrons[0]
p0 = holes[0]

# Convert carrier distributions into optical properties
delta_n, alpha, delta_alpha = plasma_dispersion(
    n0, p0, electrons, holes
)

# Export optical material maps
np.savez_compressed(
    "electro_optical/material_maps.npz",
    x_cm=x_cm,
    y_cm=y_cm,
    delta_n=delta_n,
    alpha_cm1=alpha,
    delta_alpha_cm1=delta_alpha,
    voltages_V=voltages,
)

# Validate the generated maps
print("Index map shape:", delta_n.shape)
print("Absorption map shape:", alpha.shape)

print(f"Zero-bias maximum |dn|: {np.max(np.abs(delta_n[0])):.6e}")
print(f"Final-bias maximum dn: {np.max(delta_n[-1]):.6e}")
print(f"Final-bias minimum dn: {np.min(delta_n[-1]):.6e}")
print(f"Final-bias minimum da: {np.min(delta_alpha[-1]):.6e} cm^-1")