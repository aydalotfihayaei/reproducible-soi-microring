"""Recompute the spectral metrics and compare them with the stored release."""
from pathlib import Path
import csv
import json
import re
import hashlib
import numpy as np
from run_final_microring import select_resonances, q_row

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
FINAL = DATA / 'final'
summary = json.loads((FINAL / 'final_summary.json').read_text())
ring = summary['final_full_ring']
conv = summary['convergence']

def require(ok, message):
    if not ok:
        raise ValueError(message)

def close(actual, expected):
    np.testing.assert_allclose(actual, expected, rtol=1e-10, atol=1e-10, equal_nan=False)

def load(path, count):
    a = np.loadtxt(path, delimiter=',', skiprows=1)
    require(a.shape == (count, 5) and np.isfinite(a).all(), str(path))
    require((np.diff(a[:,0]) > 0).all(), 'Wavelengths must increase')
    close(a[:,1:4].sum(axis=1), a[:,4])
    return a

def extract(wavelength, through):
    x, y, minima = select_resonances(wavelength, through)
    rows = [q_row(x, y, w) for w, _ in minima]
    require(len(rows) == 10 and all(rows), 'Expected ten resolved notches')
    return np.array([[r[k] for k in ('wavelength_nm','through_min','baseline',
                      'fwhm_nm','loaded_Q','extinction_dB')] for r in rows])

b = load(DATA/'comparison/v11.csv', 1001)
t = load(DATA/'comparison/v14.csv', 4001)
a = load(FINAL/'final_net_flux_spectrum.csv', 4001)
r, old, provisional = [extract(z[:,0], z[:,1]) for z in (a,b,t)]
close(r, np.loadtxt(FINAL/'final_resonances.csv', delimiter=',', skiprows=1))
close(r[:,0], ring['resonance_wavelengths_nm'])
close(r[:,4], r[:,0]/r[:,3])
close(r[:,5], 10*np.log10(r[:,2]/r[:,1]))
fsr = np.diff(r[:,0])
close([np.median(fsr),np.mean(fsr)], [ring['FSR_median_nm'],ring['FSR_mean_nm']])
for col, key in [(4,'loaded_Q'), (5,'extinction_dB')]:
    for kind in ('min','max','mean','median'):
        close(getattr(np,kind)(r[:,col]), ring[key][kind])
close(np.median(r[:,3]),ring['FWHM_median_nm'])
flux = a[(a[:,0]>=1510)&(a[:,0]<=1590),4]
require((len(flux),sum(flux<.9),sum(flux<.95))==(3199,99,242),'Flux counts')
for kind in ('min','median','max'):
    close(getattr(np,kind)(flux),ring['net_flux_balance_'+kind])
same = extract(b[:,0],np.interp(b[:,0],a[:,0],a[:,1]))
shifts = np.abs(r[:,0]-old[:,0])
require(max(shifts)<.15 and max(abs(same[:,0]-old[:,0]))<.2, 'Check resonance matching')
dq = np.median(same[:,4])/np.median(old[:,4])-1
dfsr = abs(np.median(fsr)/np.median(np.diff(old[:,0]))-1)
close([np.median(shifts),max(shifts),dfsr,abs(dq)],
      [conv[k] for k in ('median_resonance_shift_nm','max_resonance_shift_nm',
                         'FSR_relative_change','coarsegrid_Q_relative_change')])
require(max(flux)<=1.01 and dfsr<=.01 and np.median(shifts)<=.15 and abs(dq)<=.20,'Aggregate checks')
close(t[:,0],a[:,0])
close(provisional[:,0],r[:,0])
print('V15 median FSR, loaded Q, FWHM, ER:',np.median(fsr),*np.median(r[:,[4,3,5]],axis=0))
print('V11 to V15 signed same-grid Q changes (%):',100*(same[:,4]/old[:,4]-1))
print('V14 to V15 median Q change (%):',100*(np.median(r[:,4])/np.median(provisional[:,4])-1))
print('PASS: 9003 spectral rows, 60 V15 table values, four numerical gates.')
print('Termination is historical metadata. No electromagnetic solver was run.')
records = re.findall(r'^- `([^`]+)` — `([0-9a-f]{64})`$',(ROOT/'MANIFEST.md').read_text(encoding='utf-8'),re.M)
require(len(records) == 31, 'Unexpected manifest size')
for name, expected in records:
    require(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==expected,name)
print('Listed file hashes match.')
