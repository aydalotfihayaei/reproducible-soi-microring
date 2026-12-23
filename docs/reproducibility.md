# Reproducing the numerical analysis

From the repository root in an isolated Python environment, run the three commands in the README. The offline check uses the same notch extractor as the model runner. It compares all 60 V15 resonance entries, checks port sums in three spectra, reproduces four numerical criteria and verifies the listed file hashes. The historical termination status comes from the original run log. The stored spectra do not contain the time history needed to determine it.

The plot script writes the V15 port spectrum and group-index plot into runs/plots. The other eight figures are archived illustrations. The original signed bend-loss data are in data/intermediate. The near-zero plateau in the logarithmic plot is a display floor.

## Optional model build

A licensed Lumerical MODE installation with an importable lumapi module is required for scripts/run_final_microring.py. Use a fresh empty output directory. The script constructs the ring and writes a model, spectrum, resonance table, plot and run summary. The run summary is a subset of the curated JSON. This single run cannot reproduce a refinement comparison by itself. Compare to the archived V11 data separately. Software versions, resources and settings can affect the result. The public runner was checked offline only. The original model and machine-specific logs are outside this repository.
