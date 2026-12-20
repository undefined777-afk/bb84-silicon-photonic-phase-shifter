import devsim as ds
from devsim.python_packages.simple_physics import (
    SetSiliconParameters,
    CreateNodeModel,
    CreateSolution,
    CreateSiliconPotentialOnly,
    GetContactBiasName,
    CreateSiliconPotentialOnlyContact,
    CreateSiliconDriftDiffusion,
    CreateSiliconDriftDiffusionAtContact
)

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


ds.create_1d_mesh(mesh="pn_mesh")
# Define physical dimensions
ds.add_1d_mesh_line(
    mesh="pn_mesh",
    pos=0,
    ps=1e-7,
    tag="left"
)

ds.add_1d_mesh_line(
    mesh="pn_mesh",
    pos=250e-7,
    ps=0.5e-7,
    tag="junction"
)

ds.add_1d_mesh_line(
    mesh="pn_mesh",
    pos=500e-7,
    ps=1e-7,
    tag="right"
)

# Connecting external contacts to the mesh
ds.add_1d_contact(
    mesh="pn_mesh",
    name="p_contact",
    tag="left",
    material="metal"
)

ds.add_1d_contact(
    mesh="pn_mesh",
    name="n_contact",
    tag="right",
    material="metal"
)
# Define the semiconductor region between the contacts
ds.add_1d_region(
    mesh="pn_mesh",
    material="Si",
    region="silicon_region",
    tag1="left",
    tag2="right"
)

ds.finalize_mesh(mesh="pn_mesh")

ds.create_device(mesh="pn_mesh", device="phase_shifter")

SetSiliconParameters("phase_shifter", "silicon_region", 300)


# Implementing a simple step function for doping profiles in the silicon region
CreateNodeModel(
    "phase_shifter", 
    "silicon_region", 
    "Acceptors", 
    "1e18 * step(250e-7 - x)")

CreateNodeModel(
    "phase_shifter", 
    "silicon_region", 
    "Donors", 
    "1e18 * step(x - 250e-7)")

# Net doping equation
CreateNodeModel(
    "phase_shifter",
    "silicon_region",
    "NetDoping",
    "Donors - Acceptors"
)

# Array containing the x-coordinates of the mesh nodes in centimeters
x = ds.get_node_model_values(
    device="phase_shifter",
    region="silicon_region",
    name="x"
)

# Array containing the net doping values at each mesh node in cm^-3
net_doping = ds.get_node_model_values(
    device="phase_shifter",
    region="silicon_region",
    name="NetDoping"
)

print("Number of nodes:", len(x))
print("First 5 doping values:", net_doping[:5])
print("Last 5 doping values:", net_doping[-5:])
#Solution for the potential distribution across the PN junction
CreateSolution(
    device="phase_shifter",
    region="silicon_region",
    name="Potential",
)
#Physical equations governing the potential distribution in the silicon region
CreateSiliconPotentialOnly(
    "phase_shifter",
    "silicon_region"
)
# P-side contact bias
p_bias = GetContactBiasName("p_contact")

ds.set_parameter(
    device="phase_shifter",
    name=p_bias,
    value=0.0
)

CreateSiliconPotentialOnlyContact(
    "phase_shifter",
    "silicon_region",
    "p_contact"
)

# N-side contact bias
n_bias = GetContactBiasName("n_contact")

ds.set_parameter(
    device="phase_shifter",
    name=n_bias,
    value=0.0
)       

CreateSiliconPotentialOnlyContact(
    "phase_shifter",        
    "silicon_region",
    "n_contact"
)

# Solve Poisson's equation at thermal equilibrium
ds.solve(
    type="dc",
    absolute_error=1.0,
    relative_error=1e-12,
    maximum_iterations=30
)
# Retrieve the computed potential values at each mesh node
potential = ds.get_node_model_values(
    device="phase_shifter",
    region="silicon_region",
    name="Potential"
)

print("P-side potential:", potential[0])
print("N-side potential:", potential[-1])
print("Built-in potential:", potential[-1] - potential[0])

electrons = ds.get_node_model_values(
    device="phase_shifter",
    region="silicon_region",
    name="IntrinsicElectrons"
)

holes = ds.get_node_model_values(
    device="phase_shifter",
    region="silicon_region",
    name="IntrinsicHoles"
) 

print("P-side electron concentration:", electrons[0])
print("N-side electron concentration:", electrons[-1])

print("P-side hole concentration:", holes[0])
print("N-side hole concentration:", holes[-1])

# Convert position from cm to nm
x_nm = np.array(x) * 1e7

plt.figure(figsize=(8, 5))

plt.semilogy(x_nm, electrons, label="Electrons")
plt.semilogy(x_nm, holes, label="Holes")

plt.xlabel("Position (nm)")
plt.ylabel("Carrier concentration (cm^-3)")
plt.title("PN Junction at Thermal Equilibrium")
plt.axvline(250, linestyle="--", label="Junction")
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig("results/figures/pn_equilibrium.png", dpi=300)
plt.close()

#Solution variables for electrons and holes

CreateSolution(
    device="phase_shifter",     
    region="silicon_region",
    name="Electrons"
)   

CreateSolution(
    device="phase_shifter",     
    region="silicon_region",
    name="Holes"
)

#Initialize carrier concentrations

ds.set_node_values(
    device="phase_shifter",
    region="silicon_region",
    name="Electrons",
    init_from="IntrinsicElectrons"
)

ds.set_node_values(
    device="phase_shifter",
    region="silicon_region",
    name="Holes",
    init_from="IntrinsicHoles"
)

#Register the drift-diffusion equations for electrons and holes

ds.set_parameter(
    device="phase_shifter",
    region="silicon_region",
    name="taun",
    value=1e-8
)

ds.set_parameter(
    device="phase_shifter",
    region="silicon_region",
    name="taup",
    value=1e-8
)

CreateSiliconDriftDiffusion(
    "phase_shifter",
    "silicon_region"
)

# Register the contact conditions for drift-diffusion

CreateSiliconDriftDiffusionAtContact(
    "phase_shifter",
    "silicon_region",
    "p_contact"
)

CreateSiliconDriftDiffusionAtContact(
    "phase_shifter",
    "silicon_region",
    "n_contact"
)

ds.solve(
    type="dc",
    absolute_error=1e10,
    relative_error=1e-10,
    maximum_iterations=30
)

# Apply reverse bias in small increments
for voltage in np.linspace(0, -1.0, 101)[1:]:

    print("Attempting bias:", voltage, "V", flush=True)

    ds.set_parameter(
        device="phase_shifter",
        name=p_bias,
        value=float(voltage)
    )

    ds.solve(
        type="dc",
        absolute_error=1e10,
        relative_error=1e-10,
        maximum_iterations=30
    )

    print("Solved at bias:", voltage, "V")

# Visualize the electron and hole concentrations after applying reverse bias

electrons_reverse = ds.get_node_model_values(
    device="phase_shifter",
    region="silicon_region",
    name="Electrons"
)

holes_reverse = ds.get_node_model_values(
    device="phase_shifter",
    region="silicon_region",
    name="Holes"
)

plt.figure(figsize=(9, 5))

plt.semilogy(x_nm, electrons, "b--", label="Electrons (0 V)")
plt.semilogy(x_nm, holes, "r--", label="Holes (0 V)")

plt.semilogy(x_nm, electrons_reverse, "b-", label="Electrons (-1 V)")
plt.semilogy(x_nm, holes_reverse, "r-", label="Holes (-1 V)")

plt.xlabel("Position (nm)")
plt.ylabel("Carrier concentration (cm^-3)")
plt.title("Voltage-Controlled Carrier Depletion")
plt.axvline(250, color="gray", linestyle=":")
plt.legend()
plt.grid(True)
plt.tight_layout()

plt.savefig("results/figures/pn_reverse_bias.png", dpi=300)
plt.close()

np.savez_compressed(
    "results/data/carrier_profiles.npz",
    x_nm=x_nm,
    electrons_0V=np.array(electrons),
    holes_0V=np.array(holes),
    electrons_reverse=np.array(electrons_reverse),
    holes_reverse=np.array(holes_reverse),
    reverse_bias_V=-1.0
)