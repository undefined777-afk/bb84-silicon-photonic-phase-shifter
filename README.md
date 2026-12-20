# BB84 Silicon Photonic Phase Shifter

An open-source multiphysics simulation project investigating silicon carrier-depletion optical phase shifters for integrated BB84 quantum key distribution.

## Objective

Design, simulate and characterize a silicon PN-junction phase shifter operating at a wavelength of 1550 nm using open-source computational tools.

This project is inspired by the HardHAQ 2025 Lumerical QKD challenge.

## Technical Approach

- Optical eigenmode simulation and effective index extraction using MPB.
- Electromagnetic propagation simulation using MEEP.
- Semiconductor junction modelling using DEVSIM.
- Carrier-induced refractive index and absorption modelling.
- Electro-optical performance characterization.
- Physical layout generation using GDSFactory.
- System-level investigation of BB84 optical state encoding.

## Baseline Design

| Parameter | Value |
|---|---|
| Platform | Silicon-on-insulator |
| Wavelength | 1550 nm |
| Waveguide width | 500 nm |
| Waveguide height | 220 nm |
| Actuation mechanism | PN carrier depletion |
| Preliminary effective index | 2.447 |

## Target Performance Metrics

- Modulation efficiency (VπL)
- Optical propagation loss
- Efficiency-loss figure of merit
- Estimated RC-limited bandwidth
- Junction geometry and doping trade-offs

## Project Status

Under active development. Preliminary optical and electrical simulations have been completed. Coupled electro-optical modelling and performance validation are ongoing.
