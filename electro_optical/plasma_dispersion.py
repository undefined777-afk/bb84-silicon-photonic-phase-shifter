import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

data = np.load("results/data/carrier_profiles.npz")

print(data.files)

#Extract the data from the .npz file
x_nm = data["x_nm"]
electrons_0V = data["electrons_0V"]
holes_0V = data["holes_0V"]
electrons_reverse = data["electrons_reverse"]
holes_reverse = data["holes_reverse"]

# Soref-Bennet equations for refractive index change in silicon
def refractive_index(electrons, holes):
    return -8.8e-22 * electrons - 8.5e-18 * holes**0.8

# Soref-Bennet equations for absorption change in silicon
def absorption(electrons, holes):
    return 8.5e-18 * electrons + 6.0e-18 * holes

# Calculate refractive index profiles for 0 V and reverse bias
index_0V = refractive_index(electrons_0V, holes_0V)

index_reverse = refractive_index(
    electrons_reverse, holes_reverse
)

delta_n = index_reverse - index_0V

print("Maximum index change:", np.max(delta_n))
print("Minimum index change:", np.min(delta_n))

# Calculate absorption profiles for 0 V and reverse bias
absorption_0V = absorption(electrons_0V, holes_0V)

absorption_reverse = absorption(
    electrons_reverse, holes_reverse
)

delta_alpha = absorption_reverse - absorption_0V

print("Maximum absorption change:", np.max(delta_alpha))
print("Minimum absorption change:", np.min(delta_alpha))

# Visualize the refractive index and absorption changes
fig, ax = plt.subplots(2, 1, figsize=(8, 7), sharex=True)

ax[0].plot(x_nm, delta_n)
ax[0].set_ylabel("Refractive index change")
ax[0].set_title("Plasma Dispersion at -1 V")

ax[1].plot(x_nm, delta_alpha)
ax[1].set_ylabel("Absorption change (cm^-1)")
ax[1].set_xlabel("Position (nm)")

for a in ax:
    a.axvline(250, color="gray", linestyle="--")
    a.grid(True)

plt.tight_layout()
plt.savefig("results/figures/plasma_dispersion.png", dpi=300)
plt.close()

np.savez_compressed(
    "results/data/plasma_dispersion.npz",
    x_nm=x_nm,
    delta_n=delta_n,
    delta_alpha=delta_alpha,
    alpha_0V=absorption_0V,
    alpha_reverse=absorption_reverse
)