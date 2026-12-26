# Unit conversions to centimetres
nm = 1e-7
um = 1e-4

# Fundamental physical constants
q = 1.602176634e-19       # Elementary charge (C)
k_B = 1.380649e-23        # Boltzmann constant (J/K)
epsilon_0 = 8.8541878e-14 # Vacuum permittivity (F/cm)

# Silicon electrical properties
temperature = 300         # K
epsilon_r_si = 11.7       # Relative static permittivity
epsilon_si = epsilon_r_si * epsilon_0

ni = 1e10                 # Intrinsic carrier density (cm^-3)
mu_n = 400                # Electron mobility (cm^2/V/s)
mu_p = 200                # Hole mobility (cm^2/V/s)

tau_n = 1e-8              # Electron lifetime (s)
tau_p = 1e-8              # Hole lifetime (s)

V_T = k_B * temperature / q

# Optical properties
wavelength = 1550 * nm
n_si = 3.48
n_sio2 = 1.44

# Geometry
rib_width = 500 * nm
rib_height = 220 * nm
slab_height = 90 * nm
slab_width = 3 * um

# Doping concentrations (cm^-3)
NA = 1e18
ND = 1e18

# Bias sweep
reverse_bias = -1.0
num_bias_points = 11

# Boundaries
x_min = -slab_width / 2
x_max = slab_width / 2

x_rib_left = -rib_width / 2
x_rib_right = rib_width / 2

y_bottom = 0
y_slab = slab_height
y_top = rib_height

x_junction = 0

# Electrical driver
R_driver = 50.0  # Ohms