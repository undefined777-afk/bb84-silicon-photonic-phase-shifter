# BB84 Phase Shifter — Design Parameters

**Revision:** 0.1

**Status:** Preliminary 2-D design, pending numerical validation.

## 1. Optical and physical geometry

| Parameter | Python variable | Value |
|---|---|---:|
| Wavelength | wavelength | 1550 nm |
| Rib width | rib_width | 500 nm |
| Total silicon thickness | rib_height | 220 nm |
| Slab thickness | slab_height | 90 nm |
| Etch depth | rib_height - slab_height | 130 nm |
| Total slab width | slab_width | 3000 nm |
| Junction offset | x_junction | 0 nm |

## 2. Electrical parameters

| Parameter | Variable | Value |
|---|---|---:|
| Actuation mechanism | — | Carrier depletion |
| Junction geometry | — | Lateral PN |
| Acceptor concentration | NA | 1e18 cm⁻³ |
| Donor concentration | ND | 1e18 cm⁻³ |
| Initial reverse bias | reverse_bias | −1 V |

## 3. X-axis mesh configuration

| Position | Coordinate | Target spacing |
|---|---:|---:|
| x_min | −1500 nm | 20 nm |
| x_rib_left | −250 nm | 5 nm |
| x_junction | 0 nm | 1 nm |
| x_rib_right | 250 nm | 5 nm |
| x_max | 1500 nm | 20 nm |

## 4. Y-axis mesh configuration

| Position | Coordinate | Target spacing |
|---|---:|---:|
| y_bottom | 0 nm | 5 nm |
| y_slab | 90 nm | 5 nm |
| y_top | 220 nm | 5 nm |

Both negative and positive mesh spacing are initially equal.

## 5. Simulation environments

- Electrical: DEVSIM (`source ~/devsim-env/bin/activate`)
- Optical: MPB/MEEP (`conda activate mp`)
- Electrical length units: centimetres
- Optical length units: micrometres

## 6. Parameters yet to be determined

- P+ and N+ doping concentrations
- Contact dimensions and positions
- Contact separation
- Phase shifter length
- Operating voltage range
- Optimal mesh resolution

## 7. Validation requirements

- Mesh convergence
- Equilibrium carrier distributions
- Reverse-bias carrier distributions
- Optical mode confinement
- Electrical–optical grid alignment
- Effective index change
- Optical propagation loss
- Modulation efficiency
- RC bandwidth

All initial parameters are preliminary engineering choices, not optimized results.