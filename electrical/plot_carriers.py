import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

from config import nm, x_junction

# Load exported DEVSIM results
directory = Path(__file__).parent
data = np.load(directory / "carrier_data_2d.npz")

# Convert coordinates from cm to nm
x = data["x_cm"] / nm
y = data["y_cm"] / nm

# Extract equilibrium carrier concentrations
n0 = data["n0_cm3"]
p0 = data["p0_cm3"]

# Extract reverse-bias carrier concentrations
n_bias = data["n_bias_cm3"]
p_bias = data["p_bias_cm3"]

bias = float(data["bias_V"])

# Calculate total mobile carrier concentrations
carriers_0 = n0 + p0
carriers_bias = n_bias + p_bias

# Calculate mobile carrier reduction
depletion = carriers_0 - carriers_bias

# Create three side-by-side plots
fig, axes = plt.subplots(
    1, 3, figsize=(15, 5),
    constrained_layout=True
)

# Use the same concentration scale for both bias states
vmax = max(carriers_0.max(), carriers_bias.max())

# Equilibrium carrier distribution
plot1 = axes[0].scatter(
    x, y, c=carriers_0,
    s=3, cmap="viridis",
    vmin=0, vmax=vmax
)

axes[0].set_title("Equilibrium (0 V)")

# Reverse-bias carrier distribution
plot2 = axes[1].scatter(
    x, y, c=carriers_bias,
    s=3, cmap="viridis",
    vmin=0, vmax=vmax
)

axes[1].set_title(f"Reverse Bias ({bias:.1f} V)")

# Carrier reduction distribution
limit = max(np.abs(depletion).max(), 1.0)

plot3 = axes[2].scatter(
    x, y, c=depletion,
    s=3, cmap="RdBu_r",
    vmin=-limit, vmax=limit
)

axes[2].set_title("Carrier Reduction")

# Configure axes and zoom into junction
for ax in axes:
    ax.set_xlabel("X (nm)")
    ax.set_ylabel("Y (nm)")
    ax.set_aspect("equal")
    ax.set_xlim(-150, 150)
    ax.set_ylim(0, 220)
    ax.axvline(
        x_junction / nm,
        color="black", linestyle="--"
    )

# Add concentration colorbars
fig.colorbar(
    plot1, ax=axes[:2],
    label="Mobile carriers (cm$^{-3}$)"
)

fig.colorbar(
    plot3, ax=axes[2],
    label="Carrier reduction (cm$^{-3}$)"
)

# Save visualization
plt.savefig(directory / "carrier_distributions.png", dpi=300)

print("Maximum carrier reduction:", depletion.max())
print("Minimum electron concentration:", n_bias.min())
print("Minimum hole concentration:", p_bias.min())

plt.show()