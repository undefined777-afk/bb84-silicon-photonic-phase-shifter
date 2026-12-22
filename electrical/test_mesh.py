import devsim
import numpy as np
from pathlib import Path
from config import nm

# Simulation identifiers
mesh = "pn_mesh_2d"
device = "pn_device_2d"
region = "silicon"

# Locate generated Gmsh mesh
mesh_file = Path(__file__).parent / "pn_rib.msh"

# Import Gmsh mesh
devsim.create_gmsh_mesh(
    mesh=mesh,
    file=str(mesh_file)
)

# Map physical surface to silicon region
devsim.add_gmsh_region(
    mesh=mesh,
    gmsh_name="silicon",
    region=region,
    material="Silicon"
)

# Map physical boundaries to electrical contacts
for contact in ["anode", "cathode"]:
    devsim.add_gmsh_contact(
        mesh=mesh,
        gmsh_name=contact,
        region=region,
        name=contact,
        material="Metal"
    )

# Finalize mesh and create simulation device
devsim.finalize_mesh(mesh=mesh)
devsim.create_device(mesh=mesh, device=device)

# Extract node coordinates
x = np.array(devsim.get_node_model_values(
    device=device, region=region, name="x"
))

y = np.array(devsim.get_node_model_values(
    device=device, region=region, name="y"
))

# Validate geometry and contacts
print("Regions:", devsim.get_region_list(device=device))
print("Contacts:", devsim.get_contact_list(device=device))
print("X range (nm):", x.min() / nm, x.max() / nm)
print("Y range (nm):", y.min() / nm, y.max() / nm)
print("Silicon nodes:", len(x))

import matplotlib.pyplot as plt

# Plot silicon mesh nodes in nanometres
plt.figure(figsize=(12, 4))
plt.scatter(x / nm, y / nm, s=0.3)

# Mark PN junction position
plt.axvline(0, color="red", linestyle="--",
            label="PN junction")

# Configure plot
plt.xlabel("X (nm)")
plt.ylabel("Y (nm)")
plt.title("2D Silicon Rib Waveguide Mesh")
plt.axis("equal")
plt.legend()
plt.tight_layout()

# Save mesh visualization
plt.savefig(
    Path(__file__).parent / "pn_rib_mesh.png",
    dpi=300
)