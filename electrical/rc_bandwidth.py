import numpy as np

from config import (
    q, NA, ND, mu_n, mu_p,
    slab_height, x_min, x_max,
    x_junction, R_driver
)

# Load extracted capacitance and optical performance
cap = np.load("results/data/capacitance.npz")
performance = np.load("results/data/performance.npz")

voltage = cap["voltage_V"]
C_per_cm = cap["capacitance_F_cm"]

L_cm = float(performance["L_pi_cm"])



# Majority-carrier conductivity
sigma_n = q * ND * mu_n
sigma_p = q * NA * mu_p

# Semiconductor resistivity
rho_n = 1 / sigma_n
rho_p = 1 / sigma_p



# Cross-sectional area for lateral current flow
area_cm2 = slab_height * L_cm

# Lateral access distances
access_length_n = x_max - x_junction
access_length_p = x_junction - x_min

# Semiconductor access resistance
R_n = rho_n * access_length_n / area_cm2
R_p = rho_p * access_length_p / area_cm2

R_access = R_n + R_p

# Assume a 50-ohm driver output resistance
R_total = R_driver + R_access

# Total junction capacitance
C_total = C_per_cm * L_cm

# Lumped RC cutoff frequency
bandwidth_Hz = 1 / (2 * np.pi * R_total * C_total)

# Check charge balance between junction sides
Q_left = cap["Q_left_C_cm"][1:]
Q_right = cap["Q_right_C_cm"][1:]

imbalance = (
    np.abs(Q_left + Q_right)
    / (np.abs(Q_left) + np.abs(Q_right))
)

print("--- Access Resistance ---")
print(f"N-side resistance: {R_n:.6f} ohm")
print(f"P-side resistance: {R_p:.6f} ohm")
print(f"Total access resistance: {R_access:.6f} ohm")
print(f"Total resistance with driver: {R_total:.6f} ohm")

print("\n--- Charge Balance ---")
print(f"Maximum imbalance: {100 * np.max(imbalance):.6f}%")

print("\n--- RC Bandwidth ---")

for v, c, f in zip(voltage, C_total, bandwidth_Hz):
    print(f"{v:.2f} V: C={c * 1e12:.4f} pF, "
          f"Bandwidth={f * 1e-9:.4f} GHz")

# Export final electrical performance
np.savez_compressed(
    "results/data/rc_bandwidth.npz",
    voltage_V=voltage,
    resistance_access_ohm=R_access,
    resistance_total_ohm=R_total,
    capacitance_F=C_total,
    bandwidth_Hz=bandwidth_Hz
)