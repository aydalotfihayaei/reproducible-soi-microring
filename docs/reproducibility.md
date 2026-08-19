# Reproducibility

## Requirements

The post-processing path requires only Python, NumPy, pandas, and Matplotlib. Re-running the electromagnetic model additionally requires **Ansys Lumerical MODE** and the Lumerical Python API (`lumapi`).

Ansys distributes `lumapi.py` with Lumerical. When using an external Python environment, add the Lumerical `api/python` directory to `PYTHONPATH` or otherwise make it importable before running the simulation script.

## Lightweight reproduction

From the repository root:

```bash
python -m pip install -r requirements.txt
python scripts/plot_results.py
```

This recreates public plots from the committed CSV/JSON results without requiring a Lumerical license.

## Electromagnetic reproduction

Inside the Lumerical CAD Python editor, or from an external Python environment configured for `lumapi`:

```bash
python scripts/run_final_microring.py --output-dir reproduced_run
```

The script rebuilds the public final geometry from parameters rather than loading a private local project path.

### Expected computational cost

The original refined full-ring run was computationally expensive (several hours on the compute workstation used for the final run). Runtime is hardware-, license-, resource-configuration-, and software-version-dependent; the repository does not promise a fixed runtime.

## Large binary model

The original final `.lms` analysis file is intentionally excluded from normal Git history because it is about 160 MiB. GitHub rejects Git objects larger than 100 MiB in normal repositories. If binary distribution is needed, use Git LFS or a separate release asset. The public Python runner is the preferred reproducibility path.

## Provenance

The accepted internal baseline project was SHA-256 checked during the automated workflow. The final release summary retains only the hash, not the developer's local filesystem paths.

## Version scope

The development workflow used an Ansys Lumerical MODE installation compatible with the `lumapi` calls in the included runner. Minor property names may differ across future Lumerical releases; consult the corresponding Ansys Python API and varFDTD documentation if adapting the code.
