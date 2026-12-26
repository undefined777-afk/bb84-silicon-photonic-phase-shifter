import numpy as np


def carrier_index(n, p):
    # Carrier-induced refractive index perturbation at 1550 nm
    return -8.8e-22 * n - 8.5e-18 * p**0.8


def carrier_absorption(n, p):
    # Free-carrier absorption coefficient in cm^-1
    return 8.5e-18 * n + 6.0e-18 * p


def plasma_dispersion(n0, p0, n, p):
    # Optical properties relative to zero-bias equilibrium
    delta_n = carrier_index(n, p) - carrier_index(n0, p0)

    alpha0 = carrier_absorption(n0, p0)
    alpha = carrier_absorption(n, p)

    delta_alpha = alpha - alpha0

    return delta_n, alpha, delta_alpha


if __name__ == "__main__":
    # Test complete depletion of 1e18 cm^-3 electrons
    dn, alpha, da = plasma_dispersion(
        1e18, 0.0, 0.0, 0.0
    )

    print(f"Index change: {dn:.6e}")
    print(f"Final absorption: {alpha:.6f} cm^-1")
    print(f"Absorption change: {da:.6f} cm^-1")