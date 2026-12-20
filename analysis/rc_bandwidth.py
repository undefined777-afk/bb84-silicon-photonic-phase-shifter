import numpy as np

# Physical constants (SI units)
q = 1.602e-19
epsilon_0 = 8.854e-12
epsilon_si = 11.7 * epsilon_0

# Junction parameters
Na = 1e24  # m^-3
Nd = 1e24  # m^-3
V_bi = 0.95371944
V_reverse = 1.0

# Device dimensions
height = 220e-9
length = 7.754022318975333e-3

# Depletion width
W = np.sqrt(
    (2 * epsilon_si / q)
    * (1 / Na + 1 / Nd)
    * (V_bi + V_reverse)
)

# Junction capacitance
area = height * length
C = epsilon_si * area / W

# Assumed driver resistance
R = 50

# Lumped RC bandwidth
f_3dB = 1 / (2 * np.pi * R * C)

print("Depletion width (nm):", W * 1e9)
print("Junction capacitance (pF):", C * 1e12)
print("RC bandwidth (GHz):", f_3dB / 1e9)