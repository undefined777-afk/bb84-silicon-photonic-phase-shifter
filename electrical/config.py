#conversions to cm
nm = 1e-7
um = 1e-4

# Geometry
rib_width = 500 * nm
rib_height = 220 * nm
slab_height = 90 * nm
slab_width = 3 * um

# Doping
NA = 1e18
ND = 1e18

# Bias
reverse_bias = -1.0

# Boundaries
x_min = -slab_width / 2
x_max = slab_width / 2

x_rib_left = -rib_width / 2
x_rib_right = rib_width / 2

y_bottom = 0
y_slab = slab_height
y_top = rib_height

x_junction = 0