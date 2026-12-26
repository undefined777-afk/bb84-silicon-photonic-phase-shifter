import devsim
import numpy as np
from pathlib import Path

from config import (
    nm, NA, ND, x_junction, reverse_bias,
    q, k_B, epsilon_si, temperature,
    ni, mu_n, mu_p, tau_n, tau_p, V_T,
    num_bias_points
)
from devsim.python_packages.model_create import CreateSolution

from devsim.python_packages.simple_physics import (
    SetSiliconParameters,
    CreateSiliconPotentialOnly,
    CreateSiliconPotentialOnlyContact,
    CreateSiliconDriftDiffusion,
    CreateSiliconDriftDiffusionAtContact,
    GetContactBiasName,
)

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

# Define silicon region
devsim.add_gmsh_region(
    mesh=mesh,
    gmsh_name="silicon",
    region=region,
    material="Silicon"
)

# Define electrical contacts
for contact in ["anode", "cathode"]:
    devsim.add_gmsh_contact(
        mesh=mesh,
        gmsh_name=contact,
        region=region,
        name=contact,
        material="Metal"
    )

# Finalize mesh and create device
devsim.finalize_mesh(mesh=mesh)
devsim.create_device(mesh=mesh, device=device)


# --------------------------------------------------
# Material properties and doping
# --------------------------------------------------

# Initialize DEVSIM silicon parameters
SetSiliconParameters(device, region, temperature)

# Apply our centralized physical parameters
parameters = {
    "Permittivity": epsilon_si,
    "ElectronCharge": q,
    "T": temperature,
    "kT": k_B * temperature,
    "V_t": V_T,
    "n_i": ni,
    "mu_n": mu_n,
    "mu_p": mu_p,
    "n1": ni,
    "p1": ni,
    "taun": tau_n,
    "taup": tau_p,
}

for name, value in parameters.items():
    devsim.set_parameter(
        device=device,
        region=region,
        name=name,
        value=value
    )
# Set doping parameters
devsim.set_parameter(
    device=device, region=region,
    name="NA", value=NA
)

devsim.set_parameter(
    device=device, region=region,
    name="ND", value=ND
)

devsim.set_parameter(
    device=device, region=region,
    name="x_junction", value=x_junction
)

# P-type doping on the left
devsim.node_model(
    device=device,
    region=region,
    name="Acceptors",
    equation="NA * step(x_junction - x)"
)

# N-type doping on the right
devsim.node_model(
    device=device,
    region=region,
    name="Donors",
    equation="ND * step(x - x_junction)"
)

# Calculate net doping concentration
devsim.node_model(
    device=device,
    region=region,
    name="NetDoping",
    equation="Donors - Acceptors"
)


# --------------------------------------------------
# Equilibrium electrostatics
# --------------------------------------------------

# Create electrostatic potential solution
CreateSolution(device, region, "Potential")

# Define Poisson equation
CreateSiliconPotentialOnly(device, region)

# Set equilibrium contact boundary conditions
for contact in devsim.get_contact_list(device=device):

    devsim.set_parameter(
        device=device,
        name=GetContactBiasName(contact),
        value=0.0
    )

    CreateSiliconPotentialOnlyContact(
        device, region, contact
    )

# Solve equilibrium electrostatics
devsim.solve(
    type="dc",
    absolute_error=1.0,
    relative_error=1e-12,
    maximum_iterations=50
)


# --------------------------------------------------
# Drift-diffusion
# --------------------------------------------------



# Create electron and hole solution variables
CreateSolution(device, region, "Electrons")
CreateSolution(device, region, "Holes")

# Initialize electrons from equilibrium solution
devsim.set_node_values(
    device=device,
    region=region,
    name="Electrons",
    init_from="IntrinsicElectrons"
)

# Initialize holes from equilibrium solution
devsim.set_node_values(
    device=device,
    region=region,
    name="Holes",
    init_from="IntrinsicHoles"
)

# Define coupled semiconductor transport equations
CreateSiliconDriftDiffusion(device, region)

# Define carrier boundary conditions at contacts
for contact in devsim.get_contact_list(device=device):

    CreateSiliconDriftDiffusionAtContact(
        device, region, contact
    )

# Solve coupled equations at equilibrium
devsim.solve(
    type="dc",
    absolute_error=1e10,
    relative_error=1e-10,
    maximum_iterations=50
)


# --------------------------------------------------
# Extract equilibrium results
# --------------------------------------------------

# Retrieve node model values as a NumPy array
def get_nodes(model):
    return np.array(devsim.get_node_model_values(
        device=device,
        region=region,
        name=model
    ))

# Extract coordinates and doping
x = get_nodes("x")
y = get_nodes("y")
net_doping = get_nodes("NetDoping")

# Store equilibrium carrier concentrations and potential
n0 = get_nodes("Electrons")
p0 = get_nodes("Holes")
potential_0 = get_nodes("Potential")

print("\n--- Equilibrium Results ---")
print("Silicon nodes:", len(x))
print("Minimum doping (cm^-3):", net_doping.min())
print("Maximum doping (cm^-3):", net_doping.max())
print("Built-in potential (V):", np.ptp(potential_0))


# --------------------------------------------------
# Reverse-bias sweep
# --------------------------------------------------

# Generate voltages from 0 V to -1 V
voltages = np.linspace(0, reverse_bias, num_bias_points)

# Initialize sweep results at equilibrium
electron_sweep = [n0]
hole_sweep = [p0]
potential_sweep = [potential_0]

# Increase reverse bias gradually
for voltage in voltages[1:]:

    # Apply voltage to anode
    devsim.set_parameter(
        device=device,
        name=GetContactBiasName("anode"),
        value=float(voltage)
    )

    # Solve coupled equations at current bias
    devsim.solve(
        type="dc",
        absolute_error=1e10,
        relative_error=1e-10,
        maximum_iterations=50
    )

    # Store results at current bias
    electron_sweep.append(get_nodes("Electrons"))
    hole_sweep.append(get_nodes("Holes"))
    potential_sweep.append(get_nodes("Potential"))

    print(f"Converged at {voltage:.2f} V")

# Extract final reverse-bias results
n_bias = electron_sweep[-1]
p_bias = hole_sweep[-1]
potential_bias = potential_sweep[-1]

# Calculate changes relative to equilibrium
delta_n = n_bias - n0
delta_p = p_bias - p0


# --------------------------------------------------
# Export electrical simulation results
# --------------------------------------------------

output = Path(__file__).parent / "carrier_data_2d.npz"

np.savez_compressed(
    output,
    x_cm=x,
    y_cm=y,
    bias_V=reverse_bias,
    voltages_V=voltages,
    net_doping_cm3=net_doping,
    n0_cm3=n0,
    p0_cm3=p0,
    n_bias_cm3=n_bias,
    p_bias_cm3=p_bias,
    delta_n_cm3=delta_n,
    delta_p_cm3=delta_p,
    potential_0_V=potential_0,
    potential_bias_V=potential_bias,
    electron_sweep_cm3=np.array(electron_sweep),
    hole_sweep_cm3=np.array(hole_sweep),
    potential_sweep_V=np.array(potential_sweep)
)

# Display final results
print("\n--- Reverse Bias Results ---")
print("Applied voltage (V):", reverse_bias)
print("Potential range (V):", np.ptp(potential_bias))
print("Carrier data saved to:", output)