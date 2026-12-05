import json, math, numpy as np
from datetime import timezone
from zoneinfo import ZoneInfo
from hd_compute import *
ET=ZoneInfo('America/New_York')
G0={g:(START+ORDER.index(g)*GATE)%360 for g in (20,34,55,59)}
def ingate(lon,g): return ((lon-G0[g])%360)<GATE
def vec_lon(name,t):
    if name in BODY:
        a=earth.at(t).observe(eph[BODY[name]]).apparent(); return a.ecliptic_latlon(epoch='date')[1].degrees%360
    raise
def lon_at(name,t):
    if name=='N Node': return true_node(t)
    return float(lon_of(name,t))
def windows(name,g,y0,y1,step_h):
    n=int((y1-y0).days*24/step_h)
    t0=ts.utc(y0.year,y0.month,y0.day)
    jd=t0.tt+np.arange(n+1)*step_h/24.0
    t=ts.tt_jd(jd)
    if name=='N Node': lons=np.array([true_node(ts.tt_jd(j)) for j in jd[::4]]); lons=np.interp(jd,jd[::4],np.unwrap(np.radians(lons))*180/np.pi)%360
    else: lons=vec_lon(name,t)
    ins=np.array([ingate(l,g) for l in lons])
    out=[]; i=0
    def refine(ja,jb):  # ja not-in, jb in (or reverse) -> boundary
        fa=ingate(lon_at(name,ts.tt_jd(ja)),g)
        for _ in range(40):
            m=(ja+jb)/2
            if ingate(lon_at(name,ts.tt_jd(m)),g)==fa: ja=m
            else: jb=m
        return (ja+jb)/2
    start=None
    for k in range(len(ins)):
        if ins[k] and (k==0 or not ins[k-1]):
            start=jd[k] if k==0 else refine(jd[k-1],jd[k]); sflag=(k==0)
        if (not ins[k]) and k>0 and ins[k-1]:
            end=refine(jd[k-1],jd[k]); out.append((start,end)); start=None
    if start is not None: out.append((start,None))
    return out
def fmt(jd):
    if jd is None: return None
    t=ts.tt_jd(jd); d=t.utc_datetime().astimezone(ET); return d.strftime('%Y-%m-%d %H:%M %Z')
import datetime as dt
res={}
for g in (20,34,55,59):
    for name,step,(a,b) in [('Sun',6,(dt.date(2026,11,1),dt.date(2028,2,1))),('Mercury',3,(dt.date(2026,11,1),dt.date(2028,2,1))),('Venus',3,(dt.date(2026,11,1),dt.date(2028,2,1))),('Mars',3,(dt.date(2026,11,1),dt.date(2028,2,1))),
        ('Jupiter',12,(dt.date(2025,6,1),dt.date(2029,1,1))),('Saturn',24,(dt.date(2025,1,1),dt.date(2030,1,1))),('Uranus',24,(dt.date(2024,1,1),dt.date(2031,1,1))),('Neptune',24,(dt.date(2024,1,1),dt.date(2031,1,1))),('Pluto',48,(dt.date(2024,1,1),dt.date(2031,1,1))),('N Node',24,(dt.date(2025,1,1),dt.date(2030,1,1)))]:
        w=windows(name,g,a,b,step)
        # keep only windows overlapping 2027
        j0=ts.utc(2027,1,1).tt; j1=ts.utc(2028,1,1).tt
        keep=[(s,e) for s,e in w if (e is None or e>j0) and s<j1]
        res[f'{name}|{g}']=[{'in':fmt(s),'out':fmt(e),'in_jd':s,'out_jd':e} for s,e in keep]
        if keep: print(name,g,[(fmt(s),fmt(e)) for s,e in keep])
# Moon passes through gate 20 in 2027
w=windows('Moon',20,dt.date(2027,1,1),dt.date(2028,1,1),0.25)
res['Moon|20']=[{'in':fmt(s),'out':fmt(e),'in_jd':s,'out_jd':e} for s,e in w]
print('Moon in gate 20 passes 2027:',len(w),res['Moon|20'][0],res['Moon|20'][-1])
# sun in each gate: next-year windows
json.dump(res,open('hd_transits_2027.json','w'),indent=1)
# also exact Sun longitudes at gate 20 edges
print({g:(G0[g], G0[g]+GATE) for g in G0})
