from pathlib import Path
import json
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
FIG = ROOT / "runs" / "plots"
FIG.mkdir(parents=True,exist_ok=True)

sp = pd.read_csv(DATA / "final" / "final_net_flux_spectrum.csv")
fig, ax = plt.subplots(figsize=(9.0, 5.4))
ax.plot(sp["wavelength_nm"], sp["through_net_flux_normalized"], label="Through")
ax.plot(sp["wavelength_nm"], sp["drop_net_flux_normalized"], label="Drop")
ax.plot(sp["wavelength_nm"], sp["leak_net_flux_normalized"], label="Port-4 leakage")
ax.set_xlabel("Wavelength (nm)")
ax.set_ylabel("Power / simulated net input")
ax.set_title("SOI add-drop microring — final net-flux-normalized spectrum")
ax.grid(True)
ax.legend()
fig.tight_layout()
fig.savefig(FIG / "final_spectrum.png", dpi=250, bbox_inches="tight")
plt.close(fig)

# Recreate compact intermediate plots from curated CSVs.
ng = pd.read_csv(DATA / "intermediate" / "group_index_vs_wavelength.csv")
# infer columns robustly
xcol = next(c for c in ng.columns if "wavelength" in c.lower())
ycol = next(c for c in ng.columns if "group" in c.lower() or c.lower() in {"ng","n_g"})
fig, ax = plt.subplots(figsize=(7.5,4.8))
ax.plot(ng[xcol], ng[ycol])
ax.set_xlabel(xcol.replace('_',' ')); ax.set_ylabel(ycol.replace('_',' ')); ax.grid(True)
ax.set_title("Group index vs wavelength")
fig.tight_layout(); fig.savefig(FIG / "group_index_replotted.png", dpi=220, bbox_inches="tight"); plt.close(fig)

print("Plots regenerated in", FIG)
