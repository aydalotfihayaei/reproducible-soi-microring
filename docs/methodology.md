# Methodology

## 1. Straight-waveguide baseline

The project starts from a 400 nm × 180 nm silicon strip waveguide on silica and tracks the fundamental quasi-TE mode near 1550 nm. Domain and mesh refinement were completed before wavelength-dependent quantities were accepted.

At 1550 nm, the converged direct modal result used by the downstream analysis was `neff = 1.908883743`. A recovered frequency sweep over 1500–1600 nm was cross-checked against the direct solve. The interpolated native group index was `4.538092401`; the native and independently derived group-index values agreed to a relative difference of approximately `1.37e-5`.

## 2. Bend-radius characterization

The MODE FDE bent-waveguide formulation was used with continuation-based mode tracking from larger to smaller radii. The public release includes the coarse radius dataset and selected field/radius plots. The portfolio design uses a 10 µm centerline radius.

At R = 10 µm, the tracked mode had a TE fraction of approximately 0.9416, power coupling to the straight reference of approximately 0.99965, and passed the exterior-field decay screen used in this project.

## 3. Coupling-gap pre-screen

Two identical straight SOI waveguides were solved as a coupled supermode pair. The higher-index even and lower-index odd modes were tracked over a physical gap sweep. The supermode splitting

`Δneff = n_high - n_low`

was converted to a full-transfer-length proxy

`L100 = λ / (2 Δneff)`.

At 200 nm gap, `Δneff = 0.0542363` and `L100 ≈ 14.289 µm`. This step was used only to characterize gap dependence; the final gap was validated in the complete curved-ring simulation.

## 4. Full add-drop ring

The final structure is a symmetric add-drop microring with centerline radius R = 10 µm and physical ring–bus gap = 200 nm. The full device was simulated in Ansys Lumerical MODE varFDTD over 1500–1600 nm.

Numerical stability required stabilized PML. Time-decay studies were continued until the final refined model ended by the requested auto-shutoff criterion rather than by the maximum physical simulation time.

## 5. Physical spectrum normalization

Raw `transmission()` values normalized to source power showed non-physical values above unity in the resonant structure. A straight-bus control demonstrated that propagation itself was well behaved. The final device metrics therefore use the signed monitor power `P` from mode-expansion-associated monitors and are normalized to the measured net input power.

For monitor normals along +x:

- through = `+P_through / P_input_net`
- drop-left = `-P_drop_left / P_input_net`
- port-4 leakage = `+P_leak_right / P_input_net`

The resulting four-port net-flux balance was close to unity across the analysis band.

## 6. Final convergence check

The final refined calculation changed the coupling-region mesh from 20/10 nm to 15/7.5 nm and increased spectral sampling from 1001 to 4001 points while preserving geometry and physical solver settings. The accepted release satisfied all explicit P1 criteria:

- auto-shutoff termination: PASS
- max net-flux balance ≤ 1.01: PASS
- median FSR change ≤ 1%: PASS
- median resonance shift ≤ 0.15 nm: PASS
- same-grid median-Q change ≤ 20%: PASS

These thresholds are project-specific numerical acceptance criteria, not general standards for all microring simulations.
