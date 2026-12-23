#!/usr/bin/env python3
"""Rebuild and run the final public P1 add-drop microring model.

This is a cleaned public reproduction script. It contains no developer-specific
absolute paths and builds the final geometry from parameters.

Requires Ansys Lumerical MODE and an importable ``lumapi`` module.
"""
from pathlib import Path
import argparse, csv, json, math, time
import numpy as np
import matplotlib.pyplot as plt

C0 = 299792458.0
WG_W = 400e-9
WG_H = 180e-9
R = 10e-6
GAP = 200e-9
SI = "Si (Silicon) - Palik"
SIO2 = "SiO2 (Glass) - Palik"
LAM0, LAM1 = 1.50e-6, 1.60e-6
MAX_TIME = 170_000e-15
AUTO_SHUTOFF = 1e-5
SOLVER_X_SPAN, SOLVER_Y_SPAN, SOLVER_Z_SPAN = 27e-6, 26e-6, 1e-6
BUS_X_SPAN = 30e-6
SOURCE_X, INPUT_X, THROUGH_X, DROP_X, LEAK_X = -12e-6, -11.5e-6, 12e-6, -12e-6, 12e-6
SPAN_Y = 3e-6
MONITOR_POINTS = 4001
MESH_DX, MESH_DY = 15e-9, 7.5e-9
EXPECTED_FSR_NM = 8.425781517670744


def add_rect(m, name, x, xs, y, ys, z, zs, material):
    m.addrect(); m.set("name", name); m.set("x", x); m.set("x span", xs)
    m.set("y", y); m.set("y span", ys); m.set("z", z); m.set("z span", zs); m.set("material", material)


def add_power(m, name, x, y):
    m.addpower(); m.set("name", name); m.set("monitor type", "Linear Y")
    m.set("x", x); m.set("y", y); m.set("y span", SPAN_Y)
    m.set("override global monitor settings", 1); m.set("frequency points", MONITOR_POINTS)


def dataset_power(d):
    def key(*names):
        lut={''.join(ch for ch in str(k).lower() if ch.isalnum()):k for k in d}
        for n in names:
            z=''.join(ch for ch in n.lower() if ch.isalnum())
            if z in lut:return lut[z]
        raise KeyError(names)
    wl=np.real(np.asarray(d[key("lambda","wavelength")])).reshape(-1)*1e9
    p=np.real(np.asarray(d[key("P")])).reshape(-1)
    o=np.argsort(wl); return wl[o],p[o]


def interp(xs, ys, x): return np.interp(np.asarray(x,float),np.asarray(xs,float),np.asarray(ys,float))


def local_minima(y): return np.where((y[1:-1] < y[:-2]) & (y[1:-1] <= y[2:]))[0]+1


def moving_average(y,n=3):
    k=np.ones(n)/n; pad=n//2; yp=np.pad(np.asarray(y,float),(pad,pad),mode='edge')
    return np.convolve(yp,k,mode='valid')[:len(y)]


def select_resonances(wl, t):
    m=(wl>=1510)&(wl<=1590); x=wl[m]; y=t[m]; ys=moving_average(y,3); ids=local_minima(ys)
    cand=[]; window=.35*EXPECTED_FSR_NM
    for i in ids:
        l=(x>=x[i]-window)&(x<x[i]); r=(x>x[i])&(x<=x[i]+window)
        if l.sum()<3 or r.sum()<3: continue
        baseline=.5*(ys[l].max()+ys[r].max()); depth=(baseline-ys[i])/max(baseline,1e-15)
        if depth>=.05:cand.append((float(x[i]),float(depth)))
    cand=sorted(cand,key=lambda q:q[1],reverse=True); kept=[]
    for lam,dep in cand:
        if all(abs(lam-k[0])>=.55*EXPECTED_FSR_NM for k in kept): kept.append((lam,dep))
    return x,y,sorted(kept)


def crossing(x1,y1,x2,y2,target):
    return .5*(x1+x2) if y2==y1 else x1+(target-y1)*(x2-x1)/(y2-y1)


def q_row(x,y,lam):
    i=int(np.argmin(abs(x-lam))); ids=np.where((x>=lam-.45*EXPECTED_FSR_NM)&(x<=lam+.45*EXPECTED_FSR_NM))[0]
    if len(ids)<10:return None
    loc=y[ids]; n=max(5,int(.2*len(loc))); base=float(np.median(np.sort(loc)[-n:])); ymin=float(y[i])
    if base<=ymin:return None
    half=.5*(base+ymin); L=Rr=None
    for j in range(i-1,ids[0]-1,-1):
        if (y[j]-half)*(y[j+1]-half)<=0: L=crossing(x[j],y[j],x[j+1],y[j+1],half); break
    for j in range(i,ids[-1]):
        if (y[j]-half)*(y[j+1]-half)<=0: Rr=crossing(x[j],y[j],x[j+1],y[j+1],half); break
    if L is None or Rr is None or Rr<=L:return None
    fwhm=Rr-L
    return {"wavelength_nm":lam,"through_min":ymin,"baseline":base,"fwhm_nm":fwhm,
            "loaded_Q":lam/fwhm,"extinction_dB":10*math.log10(max(base,1e-15)/max(ymin,1e-15))}


def main(outdir):
    import lumapi
    out=Path(outdir).resolve()
    out.mkdir(parents=True,exist_ok=True)
    if any(out.iterdir()):
        raise FileExistsError("Choose an empty output directory to preserve previous runs.")
    with lumapi.MODE(hide=True) as m:
        add_rect(m,"substrate_SiO2",0,34e-6,0,34e-6,-2e-6,4e-6,SIO2)
        inner=R-WG_W/2; outer=R+WG_W/2; bus_y=R+WG_W+GAP
        m.addring(); m.set("name","ring"); m.set("x",0); m.set("y",0); m.set("z",WG_H/2); m.set("z span",WG_H)
        m.set("inner radius",inner); m.set("outer radius",outer); m.set("theta start",0); m.set("theta stop",360); m.set("material",SI)
        add_rect(m,"bus_top",0,BUS_X_SPAN,+bus_y,WG_W,WG_H/2,WG_H,SI)
        add_rect(m,"bus_bottom",0,BUS_X_SPAN,-bus_y,WG_W,WG_H/2,WG_H,SI)
        cc=R+WG_W/2+GAP/2
        for name,yc in [("mesh_coupling_top",+cc),("mesh_coupling_bottom",-cc)]:
            m.addmesh(); m.set("name",name); m.set("x",0); m.set("x span",5e-6); m.set("y",yc); m.set("y span",1.4e-6)
            m.set("z",WG_H/2); m.set("z span",.8e-6); m.set("override x mesh",1); m.set("override y mesh",1); m.set("override z mesh",0)
            m.set("set maximum mesh step",1); m.set("dx",MESH_DX); m.set("dy",MESH_DY)
        m.addvarfdtd(); m.setactivesolver("varFDTD"); m.set("x",0); m.set("x span",SOLVER_X_SPAN); m.set("y",0); m.set("y span",SOLVER_Y_SPAN)
        m.set("z",0); m.set("z span",SOLVER_Z_SPAN); m.set("simulation time",MAX_TIME); m.set("mesh accuracy",1)
        m.set("bandwidth","broadband"); m.set("polarization","E mode (TE)"); m.set("x0",0); m.set("y0",bus_y)
        m.set("same settings on all boundaries",1)
        for p in ["x min bc","x max bc","y min bc","y max bc"]: m.set(p,"PML")
        m.set("pml profile",2); m.set("use early shutoff",1); m.set("auto shutoff min",AUTO_SHUTOFF); m.set("use divergence checking",1)
        m.addmodesource(); m.set("name","source"); m.set("injection axis","x"); m.set("direction","Forward")
        m.set("x",SOURCE_X); m.set("y",bus_y); m.set("y span",SPAN_Y); m.set("wavelength start",LAM0); m.set("wavelength stop",LAM1); m.set("mode selection","fundamental mode")
        add_power(m,"input_top_left",INPUT_X,+bus_y); add_power(m,"through_top_right",THROUGH_X,+bus_y)
        add_power(m,"drop_bottom_left",DROP_X,-bus_y); add_power(m,"leak_bottom_right",LEAK_X,-bus_y)
        m.addmodeexpansion(); m.set("name","expansion_top"); m.set("monitor type","Linear Y"); m.set("x",INPUT_X); m.set("y",bus_y); m.set("y span",SPAN_Y)
        m.set("mode selection","fundamental mode"); m.set("override global monitor settings",1); m.set("frequency points",1)
        m.setexpansion("input","input_top_left"); m.setexpansion("through","through_top_right")
        m.addmodeexpansion(); m.set("name","expansion_bottom"); m.set("monitor type","Linear Y"); m.set("x",DROP_X); m.set("y",-bus_y); m.set("y span",SPAN_Y)
        m.set("mode selection","fundamental mode"); m.set("override global monitor settings",1); m.set("frequency points",1)
        m.setexpansion("drop_left","drop_bottom_left"); m.setexpansion("leak_right","leak_bottom_right")
        m.save(str(out/'final_model.lms'))
        t0=time.perf_counter(); m.run(); runtime=time.perf_counter()-t0
        status=int(round(float(np.real(np.asarray(m.getresult("varFDTD","status")).reshape(-1)[0]))))
        m.save(str(out/'final_model.lms'))
        if status!=2: raise RuntimeError(f"Expected status=2 (autoshutoff), got {status}")
        ds=[m.getresult("expansion_top","expansion for input"),m.getresult("expansion_top","expansion for through"),
            m.getresult("expansion_bottom","expansion for drop_left"),m.getresult("expansion_bottom","expansion for leak_right")]
    wl,pin=dataset_power(ds[0]); w2,pth=dataset_power(ds[1]); w3,pdl=dataset_power(ds[2]); w4,plr=dataset_power(ds[3])
    pth=interp(w2,pth,wl); pdl=interp(w3,pdl,wl); plr=interp(w4,plr,wl)
    if not np.all(np.isfinite(pin)) or np.any(np.abs(pin)<1e-30):
        raise ValueError("Invalid net input power")
    through=pth/pin; drop=-pdl/pin; leak=plr/pin; total=through+drop+leak
    with open(out/'final_net_flux_spectrum.csv','w',newline='') as f:
        w=csv.writer(f); w.writerow(['wavelength_nm','through_net_flux_normalized','drop_net_flux_normalized','leak_net_flux_normalized','total_out_over_net_input'])
        w.writerows(zip(wl,through,drop,leak,total))
    x,y,res=select_resonances(wl,through); q=[q_row(x,y,lam) for lam,_ in res]; q=[r for r in q if r]
    with open(out/'final_resonances.csv','w',newline='') as f:
        keys=['wavelength_nm','through_min','baseline','fwhm_nm','loaded_Q','extinction_dB']; w=csv.DictWriter(f,fieldnames=keys); w.writeheader(); w.writerows(q)
    rw=np.array([r['wavelength_nm'] for r in q]); fsr=np.diff(rw); qv=np.array([r['loaded_Q'] for r in q]); ex=np.array([r['extinction_dB'] for r in q])
    summary={'solver_status':status,'runtime_s':runtime,'radius_um':R*1e6,'gap_nm':GAP*1e9,'mesh_dx_nm':MESH_DX*1e9,'mesh_dy_nm':MESH_DY*1e9,
             'points':MONITOR_POINTS,'FSR_median_nm':float(np.median(fsr)),'Q_median':float(np.median(qv)),'extinction_median_dB':float(np.median(ex)),
             'net_flux_median':float(np.median(total[(wl>=1510)&(wl<=1590)])),'net_flux_max':float(np.max(total[(wl>=1510)&(wl<=1590)]))}
    (out/'summary.json').write_text(json.dumps(summary,indent=2))
    fig,ax=plt.subplots(figsize=(9,5.4)); ax.plot(wl,through,label='Through'); ax.plot(wl,drop,label='Drop'); ax.plot(wl,leak,label='Port-4 leakage')
    ax.set_xlabel('Wavelength (nm)'); ax.set_ylabel('Power / simulated net input'); ax.grid(True); ax.legend(); fig.tight_layout(); fig.savefig(out/'spectrum.png',dpi=250,bbox_inches='tight'); plt.close(fig)
    print(json.dumps(summary,indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--output-dir',default='reproduced_run'); a=p.parse_args(); main(a.output_dir)
