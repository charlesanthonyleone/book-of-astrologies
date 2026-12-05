import json, math, numpy as np
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from hd_compute import *
V=json.load(open('hd_verified.json'))['res']
CENTER={}
for c,gs in {'Head':[64,61,63],'Ajna':[47,24,4,17,43,11],'Throat':[62,23,56,35,12,45,33,8,31,20,16],'G':[1,13,25,46,2,15,10,7],'Heart':[21,26,51,40],'Spleen':[48,57,44,50,32,28,18],'Solar Plexus':[36,22,37,6,49,55,30],'Sacral':[5,14,29,59,9,3,42,27,34],'Root':[53,60,52,19,39,41,58,38,54]}.items():
    for g in gs: CENTER[g]=c
assert sorted(CENTER)==list(range(1,65))
CH=[(1,8),(2,14),(3,60),(4,63),(5,15),(6,59),(7,31),(9,52),(10,20),(10,34),(10,57),(11,56),(12,22),(13,33),(16,48),(17,62),(18,58),(19,49),(20,34),(20,57),(21,45),(23,43),(24,61),(25,51),(26,44),(27,50),(28,38),(29,46),(30,41),(32,54),(35,36),(37,40),(39,55),(42,53),(47,64),(34,57)]
assert len(CH)==36 and len(set(CH))==36
CHNAME={(3,60):'Mutation',(9,52):'Concentration',(12,22):'Openness',(25,51):'Initiation',(34,57):'Power',(20,34):'Charisma',(20,57):'The Brainwave',(10,20):'Awakening',(10,34):'Exploration',(10,57):'Perfected Form'}
def analyse(mode):
    acts={}
    for side in 'PD':
        for n in ['Sun','Earth','Moon','N Node','S Node','Mercury','Venus','Mars','Jupiter','Saturn','Uranus','Neptune','Pluto']:
            v=V[f'{mode}:{side}:{n}']; acts[(side,n)]=v
    gates={}
    for (s,n),v in acts.items(): gates.setdefault(v['gate'],[]).append(f"{s}:{n}")
    ch=[c for c in CH if c[0] in gates and c[1] in gates]
    dc=sorted({CENTER[g] for c in ch for g in c})
    # connectivity of defined centers
    adj={c:set() for c in dc}
    for a,b in ch: adj[CENTER[a]].add(CENTER[b]); adj[CENTER[b]].add(CENTER[a])
    seen=set(); comps=[]
    for c in dc:
        if c in seen: continue
        st=[c]; comp=set()
        while st:
            x=st.pop()
            if x in comp: continue
            comp.add(x); st+=list(adj[x])
        seen|=comp; comps.append(sorted(comp))
    motors={'Sacral','Solar Plexus','Heart','Root'}
    # throat connected to motor?
    def reach(start):
        st=[start]; comp=set()
        while st:
            x=st.pop()
            if x in comp: continue
            comp.add(x); st+=list(adj.get(x,[]))
        return comp
    throat_motor = 'Throat' in dc and bool(reach('Throat')&motors)
    if not dc: typ='Reflector'
    elif 'Sacral' in dc: typ='Manifesting Generator' if throat_motor else 'Generator'
    elif throat_motor: typ='Manifestor'
    else: typ='Projector'
    auth='Emotional (Solar Plexus)' if 'Solar Plexus' in dc else ('Sacral' if 'Sacral' in dc else ('Splenic' if 'Spleen' in dc else 'other'))
    defn={0:'None',1:'Single',2:'Split',3:'Triple Split',4:'Quadruple Split'}[len(comps)]
    sl=acts[('P','Sun')]['line']; dl=acts[('D','Sun')]['line']
    return dict(acts={f'{s}:{n}':{k:v[k] for k in ('lon','gate','line','color','tone','base')} for (s,n),v in acts.items()},gates={str(k):v for k,v in gates.items()},channels=ch,centers=dc,open_centers=[c for c in set(CENTER.values()) if c not in dc],components=comps,type=typ,authority=auth,definition=defn,profile=f'{sl}/{dl}',throat_motor=throat_motor)
R={m:analyse(m) for m in ('true','mean')}
for m,r in R.items():
    print(m,r['type'],'|',r['authority'],'|',r['definition'],'|',r['profile']); print(' centers',r['centers'],'open',r['open_centers']); print(' channels',[f"{a}-{b}" for a,b in r['channels']]); print(' comps',r['components'])
# margins to line boundary for true-node chart
M=[]
for k,v in V.items():
    if not k.startswith('true:'): continue
    x=(v['lon']-START)%360; r=x%LINE; marg=min(r,LINE-r)*3600
    M.append((marg,k,v['gate'],v['line'],v['lon']))
M.sort(); print('tightest line margins (arcsec):'); 
for m in M[:6]: print(' ',round(m[0]),m[1:4])
# gate-edge margin for nodes
for k in ('true:P:N Node','mean:P:N Node','true:D:N Node','mean:D:N Node'):
    v=V[k]; x=(v['lon']-START)%360; r=x%GATE; print(k,'dist to gate edge arcmin',round(min(r,GATE-r)*60,1))
json.dump(R,open('hd_chart.json','w'),indent=1)
