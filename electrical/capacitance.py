import numpy as np
from scipy.interpolate import LinearNDInterpolator

from config import (
    q, um,
    x_min, x_max,
    x_rib_left, x_rib_right,
    x_junction,
    y_bottom, y_slab, y_top
)

# Load simulated carrier concentrations
data = np.load("electrical/carrier_data_2d.npz")

x = data["x_cm"].ravel() / um
y = data["y_cm"].ravel() / um

n = data["electron_sweep_cm3"]
p = data["hole_sweep_cm3"]


# Reverse-bias magnitude
# Read actual applied voltages
applied_voltage = data["voltages_V"]

# Convert to positive reverse-bias magnitude
voltage = -applied_voltage

if voltage.shape != (n.shape[0],):
    raise ValueError("Voltage and carrier sweep dimensions differ")

if not np.isclose(voltage[0], 0.0):
    raise ValueError("Voltage sweep must begin at equilibrium")

if not np.all(np.diff(voltage) > 0):
    raise ValueError("Reverse-bias magnitude must increase")

# Charge density change relative to equilibrium
delta_rho = q * ((p - p[0]) - (n - n[0]))

# Interpolate charge density from the electrical mesh
points = np.column_stack((x, y))
rho_interp = LinearNDInterpolator(points, delta_rho.T)


def integrate_charge(xmin, xmax, ymin, ymax):

    # Handle empty integration regions
    if xmax <= xmin or ymax <= ymin:
        return np.zeros(n.shape[0])

    # Fine integration grid inside a silicon rectangle
    nx = max(1, round((xmax - xmin) / 0.001))
    ny = max(1, round((ymax - ymin) / 0.002))

    dx = (xmax - xmin) / nx
    dy = (ymax - ymin) / ny

    xg = xmin + (np.arange(nx) + 0.5) * dx
    yg = ymin + (np.arange(ny) + 0.5) * dy

    X, Y = np.meshgrid(xg, yg, indexing="ij")

    targets = np.column_stack((X.ravel(), Y.ravel()))
    rho = rho_interp(targets)

    if not np.all(np.isfinite(rho)):
        raise ValueError("Invalid charge interpolation")

    # Convert integration area from um^2 to cm^2
    dA = dx * dy * um**2

    return np.sum(rho, axis=0) * dA


# Convert geometry to micrometres
xl = x_min / um
xr = x_max / um
xrl = x_rib_left / um
xrr = x_rib_right / um
xj = x_junction / um

yb = y_bottom / um
ys = y_slab / um
yt = y_top / um

# Integrate charge on the P-side
Q_left = (
    integrate_charge(xl, xj, yb, ys)
    + integrate_charge(xrl, min(xj, xrr), ys, yt)
)

# Integrate charge on the N-side
Q_right = (
    integrate_charge(xj, xr, yb, ys)
    + integrate_charge(max(xj, xrl), xrr, ys, yt)
)

# Average the charge magnitudes without double counting
Q_junction = (np.abs(Q_left) + np.abs(Q_right)) / 2

# Differential capacitance per unit length (F/cm)
C_per_cm = np.diff(Q_junction) / np.diff(voltage)

# Convert F/cm to fF/um
C_per_um = C_per_cm * 1e11

# Voltage midpoint for each differentiation interval
V_mid = (voltage[:-1] + voltage[1:]) / 2

print("--- Junction Charge ---")

for v, left, right in zip(voltage, Q_left, Q_right):
    print(f"{v:.2f} V: left={left:.6e}, right={right:.6e} C/cm")

print("\n--- Junction Capacitance ---")

for v, c in zip(V_mid, C_per_um):
    print(f"{v:.2f} V: {c:.6f} fF/um")

np.savez_compressed(
    "results/data/capacitance.npz",
    voltage_V=V_mid,
    capacitance_F_cm=C_per_cm,
    capacitance_fF_um=C_per_um,
    Q_left_C_cm=Q_left,
    Q_right_C_cm=Q_right
)