import numpy as np

optical = np.load("results/data/optical_mode.npz")
electrical = np.load("results/data/plasma_dispersion.npz")

print("Optical keys:", optical.files)
print("Electrical keys:", electrical.files)

print("Optical field shape:", optical["E_squared"].shape)
print("Electrical profile shape:", electrical["delta_n"].shape)

# Align the cooardinate systems for the electrical and optical data

E_squared = optical["E_squared"]

x_nm = electrical["x_nm"]
delta_n = electrical["delta_n"]
delta_alpha = electrical["delta_alpha"]

x_electrical = (x_nm - 250) / 1000

print("Electrical coordinate range:")
print(x_electrical.min(), x_electrical.max())

#Interpolate the electrical data to match the optical grid

cell_width = float(optical["cell_width_um"])
cell_height = float(optical["cell_height_um"])

Nx, Ny = E_squared.shape

dx = cell_width / Nx
dy = cell_height / Ny

x_optical = (np.arange(Nx) - Nx // 2) * dx
y_optical = (np.arange(Ny) - Ny // 2) * dy

print("Optical grid spacing:", dx, dy)

delta_n_interp = np.interp(
    x_optical,
    x_electrical,
    delta_n,
    left=0,
    right=0
)

delta_alpha_interp = np.interp(
    x_optical,
    x_electrical,
    delta_alpha,
    left=0,
    right=0
)

print("Interpolated index shape:", delta_n_interp.shape)
print("Interpolated absorption shape:", delta_alpha_interp.shape)
print("Peak interpolated index change:", np.max(delta_n_interp))
print("Peak interpolated absorption change:", np.min(delta_alpha_interp))

# Coordinate mesh

X, Y = np.meshgrid(
    x_optical,
    y_optical,
    indexing="ij"
)

# Create silicon mask

silicon_mask = (
    (np.abs(X) <= 0.25) &
    (np.abs(Y) <= 0.11)
)

# Extend the electrical profile vertically

delta_n_2D = np.repeat(
    delta_n_interp[:, None],
    Ny,
    axis=1
)

delta_n_2D = delta_n_2D * silicon_mask

delta_alpha_2D = np.repeat(
    delta_alpha_interp[:, None],
    Ny,
    axis=1
)

delta_alpha_2D = delta_alpha_2D * silicon_mask

print("Silicon mask shape:", silicon_mask.shape)
print("Silicon grid points:", np.sum(silicon_mask))
print("2D index shape:", delta_n_2D.shape)
print("2D absorption shape:", delta_alpha_2D.shape)

print("Index change outside silicon:",
      np.max(np.abs(delta_n_2D[~silicon_mask])))

# Calculate electric field overlap with the silicon

total_field = np.sum(E_squared) * dx * dy

silicon_field = np.sum(
    E_squared * silicon_mask
) * dx * dy

field_overlap = silicon_field / total_field

print("Silicon electric field overlap:", field_overlap)
print("Percentage:", field_overlap * 100)

# Multiply the electric field by the refractive index at each point

weighted_index = np.sum(
    delta_n_2D * E_squared
) * dx * dy

average_index_change = weighted_index / total_field

print("Field-weighted index change:",
      average_index_change)

# Calculate effective refractive index change
n_group = float(optical["n_group"])
epsilon = optical["epsilon"]

n_silicon = 3.48

numerator = np.sum(
    n_silicon * delta_n_2D * E_squared
) * dx * dy

denominator = np.sum(
    epsilon * E_squared
) * dx * dy

delta_n_eff = n_group * numerator / denominator

print("Effective index change:", delta_n_eff)

# Phase shifter performance
wavelength_um = float(optical["wavelength_um"])
voltage = 1.0

L_pi_um = wavelength_um / (2 * abs(delta_n_eff))
L_pi_mm = L_pi_um / 1000
L_pi_cm = L_pi_um / 10000

Vpi_L = voltage * L_pi_cm

print("Half-wave length (um):", L_pi_um)
print("Half-wave length (mm):", L_pi_mm)
print("VpiL (V.cm):", Vpi_L)

# Load absolute absorption profiles
alpha_0V = electrical["alpha_0V"]
alpha_reverse = electrical["alpha_reverse"]

alpha_0V_interp = np.interp(
    x_optical, x_electrical, alpha_0V,
    left=0, right=0
)

alpha_reverse_interp = np.interp(
    x_optical, x_electrical, alpha_reverse,
    left=0, right=0
)

# Extend into 2D

alpha_0V_2D = np.repeat(
    alpha_0V_interp[:, None], Ny, axis=1
) * silicon_mask

alpha_reverse_2D = np.repeat(
    alpha_reverse_interp[:, None], Ny, axis=1
) * silicon_mask

# Calculate modal absorption coefficients

alpha_eff_0V = n_group * np.sum(
    n_silicon * alpha_0V_2D * E_squared
) * dx * dy / denominator

alpha_eff_reverse = n_group * np.sum(
    n_silicon * alpha_reverse_2D * E_squared
) * dx * dy / denominator

# Calculate modal loss in dB/cm
loss_0V = 4.343 * alpha_eff_0V
loss_reverse = 4.343 * alpha_eff_reverse

print("Modal loss at 0 V (dB/cm):", loss_0V)
print("Modal loss at -1 V (dB/cm):", loss_reverse)
print("Loss change (dB/cm):", loss_reverse - loss_0V)

# Figure of merit: VpiL * loss_change
FOM_0V = Vpi_L * loss_0V
FOM_reverse = Vpi_L * loss_reverse

print("FOM at 0 V (V.dB):", FOM_0V)
print("FOM at -1 V (V.dB):", FOM_reverse)

print("Total pi-shifter loss at 0 V (dB):",
      loss_0V * L_pi_cm)

print("Total pi-shifter loss at -1 V (dB):",
      loss_reverse * L_pi_cm)