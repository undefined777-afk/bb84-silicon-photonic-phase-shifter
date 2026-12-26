import numpy as np

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from electrical.config import n_si, um

# Load aligned material maps and optical mode
material = np.load("electro_optical/aligned_maps.npz")
optical = np.load("results/data/optical_mode_rib.npz")

dn = material["delta_n"]
alpha = material["alpha_cm1"]

E_squared = optical["E_squared"]
epsilon = optical["epsilon"]

n_group = float(optical["n_group"])


wavelength_cm = float(optical["wavelength_um"]) * um

# Voltage sweep from 0 to -1 V in 0.1 V increments
voltage = material["voltages_V"]

# Validate voltage sweep
if voltage.shape != (dn.shape[0],):
    raise ValueError("Voltage and material map dimensions differ")

if not np.isclose(voltage[0], 0.0):
    raise ValueError("Voltage sweep must begin at equilibrium")

if not np.all(np.diff(voltage) < 0):
    raise ValueError("Expected increasing reverse bias")

# Electromagnetic energy normalization
denominator = np.sum(epsilon * E_squared)

# First-order effective index perturbation
delta_neff = (
    n_group * n_si
    * np.sum(dn * E_squared, axis=(1, 2))
    / denominator
)

# Modal free-carrier absorption in cm^-1
alpha_eff = (
    n_group * n_si
    * np.sum(alpha * E_squared, axis=(1, 2))
    / denominator
)

# Convert absorption to dB/cm
loss_db_cm = 10 * np.log10(np.e) * alpha_eff

# Calculate pi-shift length for the 0 to -1 V swing
L_pi_cm = wavelength_cm / (2 * abs(delta_neff[-1]))

# Voltage-length product in V*cm
VpiL = abs(voltage[-1] - voltage[0]) * L_pi_cm

# Loss-efficiency figure of merit at zero bias
FOM = VpiL * loss_db_cm[0]

print("\n--- Voltage Sweep ---")
print("Voltage (V)   Delta neff      Loss (dB/cm)")

for v, index, loss in zip(voltage, delta_neff, loss_db_cm):
    print(f"{v:8.2f}      {index:.6e}    {loss:.4f}")

print("\n--- Phase Shifter Performance ---")

print(f"Delta neff at -1 V: {delta_neff[-1]:.6e}")
print(f"Pi-shift length: {L_pi_cm * 10:.4f} mm")
print(f"VpiL: {VpiL:.4f} V*cm")
print(f"Loss at 0 V: {loss_db_cm[0]:.4f} dB/cm")
print(f"Loss at -1 V: {loss_db_cm[-1]:.4f} dB/cm")
print(f"FOM (zero-bias loss): {FOM:.4f} V*dB")

# Export performance data
np.savez_compressed(
    "results/data/performance.npz",
    voltage_V=voltage,
    delta_neff=delta_neff,
    loss_db_cm=loss_db_cm,
    L_pi_cm=L_pi_cm,
    VpiL_Vcm=VpiL,
    FOM_VdB=FOM
)