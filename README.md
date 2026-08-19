# Reproducible SOI Microring Resonator

**Ansys Lumerical MODE / varFDTD + Python (`lumapi`) automation**
**Author:** Ayda Lotfi Hayaei

A reproducible computational integrated-photonics project that progresses from a converged SOI strip-waveguide model to dispersion analysis, bend-radius characterization, coupling-gap pre-screening, and a full add-drop microring resonator. The final device model was validated with explicit time-decay and mesh/spectral convergence checks.

> **Scope:** this repository reports a convergence-validated **MODE/varFDTD** model. It does **not** claim 3D-FDTD validation.

![Final microring spectrum](figures/final_spectrum.png)

## Highlights

- SOI strip waveguide: **400 nm × 180 nm** silicon core.
- Fundamental quasi-TE mode characterized over **1500–1600 nm**.
- At 1550 nm: `neff = 1.908883743`, `ng = 4.538092401`.
- Native/derived group-index cross-check relative difference: **1.37×10⁻⁵**.
- Bend-radius characterization with continuation-based mode tracking; selected portfolio design uses **R = 10 µm**.
- Straight two-waveguide supermode gap sweep from **80–500 nm**, with monotonic decrease of `Δneff` as separation increases.
- Full symmetric add-drop ring validated at **gap = 200 nm**.
- Final spectrum: **4001 wavelength samples** with **15 nm × 7.5 nm** coupling-region mesh.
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

| Metric | Result |
|---|---:|
| Median FSR | **8.00455 nm** |
| Mean FSR | 8.21387 nm |
| Loaded Q, median | **2215.37** |
| Loaded Q, range | 853–4614 |
| Extinction ratio, median | **11.79 dB** |
| Net-flux balance, median | **0.99751** |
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

The even/odd supermode splitting decreased monotonically with physical separation. The 200-nm design point was then validated in the complete curved-ring model; the straight-coupler sweep was used only as a pre-screen, not as the final gap proof.

## Repository structure

```text
data/
  final/          final public spectrum, resonances, summary
  intermediate/   curated dispersion, bend and gap datasets
figures/           publication/portfolio figures
scripts/           clean reproduction and plotting scripts
docs/              methodology and reproducibility notes
```

Development diagnostics, failed exploratory runs, local absolute paths, and temporary recovery files are deliberately excluded from the public release.

## Reproduction

The lightweight figures can be regenerated without Ansys:

```bash
python scripts/plot_results.py
```

To reproduce the final electromagnetic model, Ansys Lumerical MODE and its Python API (`lumapi`) are required. The `lumapi` module ships with Lumerical; see `docs/reproducibility.md` for setup and expected runtime notes.

```bash
python scripts/run_final_microring.py --output-dir reproduced_run
```

The final `.lms` analysis file produced during development is approximately **160 MiB**, so it is intentionally **not committed to normal Git history**. GitHub enforces a 100 MiB single-object limit. The model can be regenerated with the supplied script; alternatively, a binary can be distributed separately via Git LFS or a release asset.

## Software

- Ansys Lumerical MODE / varFDTD
- Python 3
- `lumapi`
- NumPy
- Matplotlib
- pandas (lightweight result plotting only)

## Scientific limitations

- The final electromagnetic validation in this release is **varFDTD**, not full 3D FDTD.
- The reported Q is therefore a varFDTD loaded-Q estimate for the stated model and convergence settings.
- The project is computational; fabrication and experimental validation are outside the present release.
- The selected 200-nm gap is a validated design point, **not a claim of global optimality** over all possible ring/coupler geometries.

## License

No open-source license has been assigned in this release. Please contact the author before reuse beyond normal academic viewing/citation.
