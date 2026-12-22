import devsim
import numpy as np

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
# Determine if the point is in the silicon region (in cm)
def is_silicon(x, y):
    in_slab = (x_min <= x <= x_max) and (y_bottom <= y <= y_slab)
    in_rib = (x_rib_left <= x <= x_rib_right) and (y_slab <= y <= y_top)
    return in_slab or in_rib

mesh = "pn_mesh_2d"
device = "pn_device_2d"
region = "silicon"

devsim.create_2d_mesh(mesh=mesh)
# Define the mesh lines for the 2D mesh
# X-axis mesh configuration (position, spacing)
x_mesh_lines = [
    (x_min,       20 * nm),
    (x_rib_left,   5 * nm),
    (x_junction,   1 * nm),
    (x_rib_right,  5 * nm),
    (x_max,       20 * nm),
]

for position, spacing in x_mesh_lines:
    devsim.add_2d_mesh_line(
        mesh=mesh,
        dir="x",
        pos=position,
        ns=spacing,
        ps=spacing,
    )

y_mesh_lines = [
    (y_bottom,     5 * nm),
    (y_slab,       5 * nm),
    (y_top,        5 * nm),
]

for position, spacing in y_mesh_lines:
    devsim.add_2d_mesh_line(
        mesh=mesh,
        dir="y",
        pos=position,
        ns=spacing,
        ps=spacing,
    )

# Create the region for the slab
devsim.add_2d_region(
    mesh=mesh,
    region=region,
    material="Silicon",
    xl=x_min,
    xh=x_max,
    yl=y_bottom,
    yh=y_slab
)
# Create the region for the upper rib
devsim.add_2d_region(
    mesh=mesh,
    region=region,
    material="Silicon",
    xl=x_rib_left,
    xh=x_rib_right,
    yl=y_slab,
    yh=y_top
)

# Create the anode contact
devsim.add_2d_contact(
    mesh=mesh,
    region=region,
    name="anode",
    material="Metal",
    xl=x_min,
    xh=x_min,
    yl=y_bottom,
    yh=y_slab
)

# Create the cathode contact
devsim.add_2d_contact(
    mesh=mesh,
    region=region,
    name="cathode",
    material="Metal",
    xl=x_max,
    xh=x_max,
    yl=y_bottom,
    yh=y_slab
)

# Finalize the mesh
devsim.finalize_mesh(mesh=mesh)

# Create the simulation device
devsim.create_device(mesh=mesh, device=device)

print("Regions:", devsim.get_region_list(device=device))
print("Contacts:", devsim.get_contact_list(device=device))

x = np.array(devsim.get_node_model_values(
    device=device,
    region=region,
    name="x"
))

y = np.array(devsim.get_node_model_values(
    device=device,
    region=region,
    name="y"
))

print("X range (nm):", x.min() / nm, x.max() / nm)
print("Y range (nm):", y.min() / nm, y.max() / nm)
print("Silicon nodes:", len(x))
