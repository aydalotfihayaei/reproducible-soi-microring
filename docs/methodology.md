# Methodology

## 1. Straight-waveguide baseline

The project starts from a 400 nm × 180 nm silicon strip waveguide on silica and tracks the fundamental quasi-TE mode near 1550 nm. Domain and mesh refinement were completed before wavelength-dependent quantities were accepted.

At 1550 nm, the converged direct modal result used by the downstream analysis was `neff = 1.908883743`. A recovered frequency sweep over 1500–1600 nm was cross-checked against the direct solve. The frequency-interpolated sweep estimate of neff was 1.908877582. The interpolated native group index was `4.538092401`; the native and independently derived group-index values agreed to a relative difference of approximately `1.37e-5`.

## 2. Bend-radius characterization

The MODE FDE bent-waveguide formulation was used with continuation-based mode tracking from larger to smaller radii. The public release includes the coarse radius dataset and selected field/radius plots. The portfolio design uses a 10 µm centerline radius.

In the coarse screen at R = 10 µm (4 µm span), the tracked mode had a TE fraction of approximately 0.9416, power coupling to the straight reference of approximately 0.99965, and passed the exterior-field decay screen used in this project.

The 5 µm span confirmation gave neff ≈ 1.909102904824. R10 required one consecutive pass and R8 required two. This comparison cannot establish the minimum radius. The logarithmic loss figure uses a plotting floor for small negative numerical estimates at R ≥ 6 µm. Those points cannot quantify physical loss or gain. See the raw signed CSV column.

## 3. Coupling-gap pre-screen

Two identical straight SOI waveguides were solved as a coupled supermode pair. The higher-index even and lower-index odd modes were tracked over a physical gap sweep. The supermode splitting

`Δneff = n_high - n_low`

was converted to a full-transfer-length proxy

`L100 = λ / (2 Δneff)`.

At 200 nm gap, `Δneff = 0.0542363` and `L100 ≈ 14.289 µm`. This step was used only to characterize gap dependence; the selected gap was evaluated in the complete curved-ring simulation. The early ring sweep did not yield comparable converged spectra across the four gaps.

## 4. Full add-drop ring

The final structure is a symmetric add-drop microring with centerline radius R = 10 µm and physical ring–bus gap = 200 nm. The full device was simulated in Ansys Lumerical MODE varFDTD over 1500–1600 nm.

Numerical stability required stabilized PML. Time-decay studies were continued until the final refined model ended by the requested auto-shutoff criterion rather than by the maximum physical simulation time.

## 5. Physical spectrum normalization

Raw `transmission()` values normalized to source power showed non-physical values above unity in the resonant structure. A straight-bus control demonstrated that propagation itself was well behaved. The final device metrics therefore use the signed monitor power `P` from mode-expansion-associated monitors and are normalized to the simulated net input power.

For monitor normals along +x:

- through = `+P_through / P_input_net`
- drop-left = `-P_drop_left / P_input_net`
- port-4 leakage = `+P_leak_right / P_input_net`

In the 1510–1590 nm band the median ratio was 0.997510, with a minimum of 0.683056 and a maximum of 1.000149. Of 3199 samples, 242 fell below 0.95 and 99 below 0.90. The cause of the deficits has not been isolated. This diagnostic cannot establish a full scattering matrix or device efficiency.

## 6. Final convergence check

The final refined calculation changed the coupling-region mesh from 20/10 nm to 15/7.5 nm and increased spectral sampling from 1001 to 4001 points at fixed geometry. The time ceiling also changed from 150 to 170 ps. V15 stopped at 152.773 ps. These comparisons do not isolate mesh error. The accepted release satisfied all explicit P1 criteria:

- auto-shutoff termination: PASS
- max net-flux balance ≤ 1.01: PASS
- median FSR change ≤ 1%: PASS
- median resonance shift ≤ 0.15 nm: PASS
- same-grid median-Q change ≤ 20%: PASS

These thresholds are project-specific numerical acceptance criteria, not general standards for all microring simulations.

## 7. Extraction and interpretation

V11 uses V7 run data. V14 uses the incomplete-decay V12 run. V15 used the same refined mesh with an extended time ceiling. V14 and V15 median Q differed by 0.00141%. The solver log, held separately, records V15 auto-shutoff.

The detector smooths three samples, finds local minima and requires 5% depth relative to the average of the two neighboring maxima within 0.35 expected FSR. Candidates are separated by at least 0.55 expected FSR. For each retained wavelength the code uses unsmoothed power. Within ±0.45 expected FSR it takes the median of the highest fifth of samples as the local baseline. Linear half-depth crossings give FWHM. Loaded Q ≈ wavelength / FWHM. ER = 10 log10(baseline / notch power). The expected FSR of 8.42578 nm is a straight-waveguide estimate used for windowing.

Spacings and wavelength shifts use each spectrum's native grid. For the Q comparison only, interpolate V15 through power onto the V11 grid before extracting notches. This gives a V15 median Q of 2187.98 versus 2011.47 for V11. The native V15 median is 2215.37. The sixth matched Q changed by −45.29%. Only aggregate refinement criteria were tested.
