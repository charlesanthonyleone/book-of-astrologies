"""Human Design chart for 13 Oct 1998 21:25 UT, Johnstown PA. Skyfield+DE440s, cross-checked with Swiss Ephemeris (swetest)."""
import json, math, subprocess, numpy as np
from skyfield.api import load, Loader
from skyfield.framelib import true_equator_and_equinox_of_date
from skyfield import nutationlib
ld=Loader('/workspace'); ts=ld.timescale(); eph=ld('de440s.bsp'); earth=eph['earth']
BODY={'Sun':'sun','Moon':'moon','Mercury':'mercury','Venus':'venus','Mars':'mars barycenter','Jupiter':'jupiter barycenter','Saturn':'saturn barycenter','Uranus':'uranus barycenter','Neptune':'neptune barycenter','Pluto':'pluto barycenter'}
ORDER=[41,19,13,49,30,55,37,63,22,36,25,17,21,51,42,3,27,24,2,23,8,20,16,35,45,12,15,52,39,53,62,56,31,33,7,4,29,59,40,64,47,6,46,18,48,57,32,50,28,44,1,43,14,34,9,5,26,11,10,58,38,54,61,60]
START=302.0; GATE=360/64; LINE=GATE/6; COLOR=LINE/6; TONE=COLOR/6; BASE=TONE/5
def lon_of(name,t):
    a=earth.at(t).observe(eph[BODY[name]]).apparent()
    return a.ecliptic_latlon(epoch='date')[1].degrees%360
def true_node(t):
    # osculating ascending node of the Moon's geocentric orbit, ecliptic of date (the Swiss Ephemeris TRUE_NODE definition)
    m=eph['moon']-earth; p=m.at(t)
    r=p.frame_xyz(true_equator_and_equinox_of_date).au; v=p.frame_xyz_and_velocity(true_equator_and_equinox_of_date)[1].au_per_d
    dpsi,deps=nutationlib.iau2000b_radians(t); eps=nutationlib.mean_obliquity(t.tdb)/3600*math.pi/180+deps
    ce,se=math.cos(eps),math.sin(eps)
    rot=lambda x:np.array([x[0],x[1]*ce+x[2]*se,-x[1]*se+x[2]*ce])
    h=np.cross(rot(r),rot(v))
    return math.degrees(math.atan2(h[0],-h[1]))%360
def mean_node(t):
    T=(t.tt-2451545.0)/36525
    return (125.04452-1934.136261*T+0.0020708*T*T+T**3/450000)%360
def gate_line(L):
    x=(L-START)%360; gi=int(x//GATE); r=x-gi*GATE
    ln=int(r//LINE); r2=r-ln*LINE; co=int(r2//COLOR); r3=r2-co*COLOR; to=int(r3//TONE); r4=r3-to*TONE; ba=int(r4//BASE)
    return ORDER[gi],ln+1,co+1,to+1,ba+1
def chart(t, nodemode):
    P={}
    for n in BODY: P[n]=lon_of(n,t)
    P['Earth']=(P['Sun']+180)%360
    nn=true_node(t) if nodemode=='true' else mean_node(t)
    P['N Node']=nn; P['S Node']=(nn+180)%360
    return P
def swiss(jd, name):
    flag={'Sun':'0','Moon':'1','Mercury':'2','Venus':'3','Mars':'4','Jupiter':'5','Saturn':'6','Uranus':'7','Neptune':'8','Pluto':'9','true':'t','mean':'m'}[name]
    o=subprocess.run(['/tmp/swisseph/bin/swetest','-edir/workspace/ephe',f'-bj{jd:.9f}','-ut','-p'+flag,'-fl','-head','-n1'],capture_output=True,text=True).stdout.split()
    return float(o[-1]) if o else None
def swiss_jd(jd,flag):
    o=subprocess.run(['/tmp/swisseph/bin/swetest','-edir/workspace/ephe','-bj%.9f'%jd,'-ut','-p'+flag,'-fPl','-head'],capture_output=True,text=True).stdout.split('\n')[0].split()
    return float(o[-1])
if __name__=='__main__':
    tb=ts.utc(1998,10,13,21,25,0); sun_b=lon_of('Sun',tb); tgt=(sun_b-88)%360
    # bisection for design moment
    lo,hi=tb.tt-100,tb.tt-80
    f=lambda tt:((lon_of('Sun',ts.tt_jd(tt))-tgt+180)%360)-180
    for _ in range(80):
        mid=(lo+hi)/2
        if f(mid)<0: lo=mid
        else: hi=mid
    td=ts.tt_jd((lo+hi)/2)
    print('birth sun',sun_b,'target',tgt,'design UTC',td.utc_strftime('%Y-%m-%d %H:%M:%S.%f'),'jd_ut',td.ut1,'days before',tb.tt-td.tt)
    out={'birth_utc':'1998-10-13 21:25:00','sun_birth':sun_b,'design_target':tgt,'design_utc':td.utc_strftime('%Y-%m-%d %H:%M:%S'),'design_jd_ut':td.ut1,'days_before':tb.tt-td.tt}
    # Swiss cross-check
    sd=swiss_jd(td.ut1,'0'); print('swiss design sun',sd,'vs',lon_of('Sun',td),'swiss birth sun',swiss_jd(tb.ut1,'0'),'target',tgt)
    out['swiss_design_sun']=sd; out['swiss_birth_sun']=swiss_jd(tb.ut1,'0')
    # bisect in swiss too
    lo,hi=tb.ut1-100,tb.ut1-80
    g=lambda j:((swiss_jd(j,'0')-(out['swiss_birth_sun']-88)+180)%360)-180
    for _ in range(45):
        mid=(lo+hi)/2
        if g(mid)<0: lo=mid
        else: hi=mid
    out['swiss_design_jd']=(lo+hi)/2; out['design_diff_seconds']=((lo+hi)/2-td.ut1)*86400
    print('swiss-own design jd',out['swiss_design_jd'],'diff s',out['design_diff_seconds'])
    res={}
    for mode in ('true','mean'):
        for side,t,jd in (('P',tb,tb.ut1),('D',td,td.ut1)):
            C=chart(t,mode)
            for n,L in C.items():
                g_=gate_line(L); sw=None
                key={'N Node':'t' if mode=='true' else 'm'}.get(n)
                if n in BODY: sw=swiss_jd(jd,{'Sun':'0','Moon':'1','Mercury':'2','Venus':'3','Mars':'4','Jupiter':'5','Saturn':'6','Uranus':'7','Neptune':'8','Pluto':'9'}[n])
                elif n=='Earth': sw=(swiss_jd(jd,'0')+180)%360
                elif n=='N Node': sw=swiss_jd(jd,key)
                elif n=='S Node': sw=(swiss_jd(jd,'t' if mode=='true' else 'm')+180)%360
                sg=gate_line(sw)
                res[f'{mode}:{side}:{n}']={'lon':L,'gate':g_[0],'line':g_[1],'color':g_[2],'tone':g_[3],'base':g_[4],'swiss_lon':sw,'swiss_gate':sg[:5],'diff_arcsec':((L-sw+180)%360-180)*3600,'agree':sg==g_}
    out['res']=res
    json.dump(out,open('hd_verified.json','w'),indent=1)
    for k,v in res.items(): print(k.ljust(16),f"{v['lon']:10.5f} {v['gate']}.{v['line']}.{v['color']}.{v['tone']}.{v['base']}  sw {v['swiss_lon']:10.5f} d={v['diff_arcsec']:+6.2f}\" {'OK' if v['agree'] else 'DIFF '+str(v['swiss_gate'])}")
