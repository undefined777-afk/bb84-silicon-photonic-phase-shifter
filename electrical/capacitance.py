import numpy as np
from scipy.interpolate import LinearNDInterpolator

# Load simulated carrier concentrations
data = np.load("electrical/carrier_data_2d.npz")

x = data["x_cm"].ravel() * 1e4
y = data["y_cm"].ravel() * 1e4

n = data["electron_sweep_cm3"]
p = data["hole_sweep_cm3"]

q = 1.602176634e-19

# Reverse-bias magnitude
voltage = np.linspace(0, 1, n.shape[0])

# Charge density change relative to equilibrium
delta_rho = q * ((p - p[0]) - (n - n[0]))

# Interpolate charge density from the electrical mesh
points = np.column_stack((x, y))
rho_interp = LinearNDInterpolator(points, delta_rho.T)


def integrate_charge(xmin, xmax, ymin, ymax):
    # Fine integration grid inside a silicon rectangle
    nx = round((xmax - xmin) / 0.001)
    ny = round((ymax - ymin) / 0.002)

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
    dA = dx * dy * 1e-8

    return np.sum(rho, axis=0) * dA


# Integrate charge separately on both junction sides
Q_left = (
    integrate_charge(-1.5, 0, 0, 0.09)
    + integrate_charge(-0.25, 0, 0.09, 0.22)
)

Q_right = (
    integrate_charge(0, 1.5, 0, 0.09)
    + integrate_charge(0, 0.25, 0.09, 0.22)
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