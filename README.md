# Reproducible SOI Microring Resonator

**Ansys Lumerical MODE / varFDTD + Python (`lumapi`) automation**
**Author:** Ayda Lotfi Hayaei

A reproducible computational integrated-photonics project that progresses from a converged SOI strip-waveguide model to dispersion analysis, bend-radius characterization, coupling-gap pre-screening, and a full add-drop microring resonator. The selected V15 simulation met five project-defined checks for termination, flux and numerical refinement.

> **Scope:** This is a simulation study in **MODE/varFDTD**. Full 3D FDTD and experimental validation remain outside the scope.

![Final microring spectrum](figures/final_spectrum.png)

## Highlights

- SOI strip waveguide: **400 nm × 180 nm** silicon core.
- Fundamental quasi-TE mode characterized over **1500–1600 nm**.
- At 1550 nm (direct effective index and interpolated group index): `neff = 1.908883743`, `ng = 4.538092401`.
- Native/derived group-index cross-check relative difference: **1.37×10⁻⁵**.
- Bend-radius characterization with continuation-based mode tracking; selected portfolio design uses **R = 10 µm**.
- Straight two-waveguide supermode gap sweep from **80–500 nm**, with monotonic decrease of `Δneff` as separation increases.
- Full symmetric add-drop ring evaluated at **gap = 200 nm**.
- Final spectrum: **4001 frequency-grid samples** with **15 nm × 7.5 nm** coupling-region mesh.
- Final run ended by **auto-shutoff**, not by the maximum physical-time ceiling.
- Final median **FSR = 8.00455 nm**.
- Final median **loaded Q = 2215.37**.
- Final median **extinction ratio = 11.79 dB**.
- Median net-flux balance = **0.99751**; maximum = **1.00015** in the analysis band.
- Refinement checks: FSR change **0.643%**, median resonance shift **0.0259 nm**, same-grid median-Q change **8.78%**.

## Workflow

```text
SOI strip-waveguide baseline
        ↓
domain / mesh convergence
        ↓
neff(λ), group index, dispersion
        ↓
bent-waveguide radius characterization
        ↓
straight-coupler supermode gap pre-screen
        ↓
full add-drop microring (varFDTD)
        ↓
time-decay / auto-shutoff validation
        ↓
net-flux normalization
        ↓
mesh + spectral refinement
        ↓
FSR / loaded-Q / extinction extraction
```

## Final design point

| Parameter | Value |
|---|---:|
| Platform | SOI |
| Silicon waveguide | 400 nm × 180 nm |
| Ring centerline radius | 10 µm |
| Physical ring–bus gap | 200 nm |
| Architecture | Symmetric add-drop ring, `Lc = 0` |
| Solver | Ansys Lumerical MODE `varFDTD` |
| Wavelength range | 1500–1600 nm |
| Coupling-region mesh | 15 nm × 7.5 nm |
| Spectrum samples | 4001 |
| Time-decay criterion | auto-shutoff = `1e-5` |

## Final numerical results

The analysis uses 10 through-port notches from 1510 to 1590 nm and their 9 adjacent spacings. The Q values are spectral estimates of loaded Q. No notch was identified at exactly 1550 nm.

| Metric | Result |
|---|---:|
| Median FSR | **8.00455 nm** |
| Median FWHM | 0.70639 nm |
| Mean FSR | 8.21387 nm |
| Loaded Q, median | **2215.37** |
| Loaded Q, range | 853–4614 |
| Extinction ratio, median | **11.79 dB** |
| Net-flux balance, median | **0.99751** |
| Net-flux balance, minimum | 0.68306 |
| Net-flux balance, maximum | **1.00015** |

The final resonance table is in [`data/final/final_resonances.csv`](data/final/final_resonances.csv), and the full net-flux-normalized spectrum is in [`data/final/final_net_flux_spectrum.csv`](data/final/final_net_flux_spectrum.csv).

## Convergence evidence

The public release keeps the numerical acceptance criteria explicit rather than presenting a single unconverged spectrum as a final result.

| Check | Result | Release criterion | Status |
|---|---:|---:|---|
| Solver termination | auto-shutoff | must reach auto-shutoff | PASS |
| Net-flux maximum | 1.00015 | ≤ 1.01 | PASS |
| FSR relative change | 0.643% | ≤ 1% | PASS |
| Median resonance shift | 0.0259 nm | ≤ 0.15 nm | PASS |
| Same-grid median-Q change | 8.78% | ≤ 20% | PASS |

These are **project-specific portfolio convergence criteria**, not universal Ansys accuracy standards.

The upper flux limit does not test deficits. Of 3199 central samples, 99 fall below 0.90. The balance is a diagnostic ratio and cannot be interpreted as device efficiency. On the common grid, Q for the sixth notch fell by 45.29% even though the median passed. See [methods](docs/methodology.md) for limitations.

![Convergence comparison](figures/final_convergence_comparison.png)

## Intermediate physics checks

### Dispersion and group index

![Group index](figures/group_index_vs_wavelength.png)

The 1550-nm native group index and an independently derived value agreed to a relative difference of approximately `1.37e-5`.

### Bend-radius characterization

![Bend radius](figures/neff_vs_bend_radius.png)

The R = 10 µm tracked mode retained strong overlap with the straight reference and passed the exterior-field decay screen used in the study.

### Coupling-gap pre-screen

![Coupling gap](figures/delta_neff_vs_gap.png)

The even/odd supermode splitting decreased monotonically with physical separation. The 200-nm design point was then evaluated in the complete curved-ring model. The gap sweep supports pre-screening only.

## Repository structure

```text
data/
  final/          final public spectrum, resonances, summary
  comparison/     V11 baseline and provisional V14 spectra
  intermediate/   curated dispersion, bend and gap datasets
figures/           publication/portfolio figures
scripts/           clean reproduction and plotting scripts
docs/              methodology and reproducibility notes
```

Development diagnostics, failed exploratory runs, local absolute paths, and temporary recovery files are deliberately excluded from the public release.

## Reproduction

Check the archived spectra and regenerate two plots in runs/plots without Lumerical using Python 3.10+ and the listed dependencies.

```bash
python -m pip install -r requirements.txt
python scripts/check_results.py
python scripts/plot_results.py
```

To reproduce the final electromagnetic model, Ansys Lumerical MODE and its Python API (`lumapi`) are required. The `lumapi` module ships with Lumerical; see `docs/reproducibility.md` for setup and expected runtime notes.

```bash
python scripts/run_final_microring.py --output-dir reproduced_run
```

The final `.lms` analysis file produced during development is approximately **160 MiB**, so it is intentionally **not committed to normal Git history**. GitHub enforces a 100 MiB single-object limit. The runner targets the V15 configuration. Its end-to-end execution has not been independently verified.

## Software

- Ansys Lumerical MODE / varFDTD
- Python 3
- `lumapi`
- NumPy
- Matplotlib
- pandas (lightweight result plotting only)

## Scientific limitations

- The full-ring solver uses the varFDTD approximation.
- The reported Q is therefore a varFDTD loaded-Q estimate for the stated model and convergence settings.
- The project is computational; fabrication and experimental validation are outside the present release.
- The selected radius and gap are design choices. Global optimality remains untested.

## License

No open-source license has been assigned in this release. Please contact the author before reuse beyond normal academic viewing/citation.
