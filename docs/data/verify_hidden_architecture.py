"""Hidden Architecture verification - Book of Astrologies.
Birth: 13 Oct 1998 21:25 UT, Johnstown PA 40.3267N 78.9220W.
Skyfield + DE440s. Apparent geocentric positions, true ecliptic & equinox of date.
Run: python3 verify_hidden_architecture.py  -> writes hidden_architecture_verified.json
"""
import json, math
import numpy as np
from skyfield.api import load, wgs84, Star
from skyfield.framelib import ecliptic_frame
from skyfield import almanac
from skyfield.nutationlib import iau2000a_radians, mean_obliquity

ts = load.timescale()
eph = load('/workspace/de440s.bsp')
earth, sun, moon = eph['earth'], eph['sun'], eph['moon']
LAT, LON = 40.3267, -78.9220
t = ts.utc(1998, 10, 13, 21, 25)
SIGNS = ['Aries','Taurus','Gemini','Cancer','Leo','Virgo','Libra','Scorpio','Sagittarius','Capricorn','Aquarius','Pisces']
def norm(x): return x % 360.0
def fmt(x):
    x = norm(x); s = int(x//30); d = x - 30*s
    deg = int(d); m = (d-deg)*60; mi = int(m); sec = (m-mi)*60
    return f"{deg}°{mi:02d}′{int(round(sec)) if round(sec)<60 else 59:02d}″ {SIGNS[s]}"
def fmtm(x):
    x = norm(x); s = int(x//30); d = x - 30*s; deg=int(d); mi=int(round((d-deg)*60))
    if mi==60: deg+=1; mi=0
    return f"{deg}°{mi:02d}′ {SIGNS[s]}"
def sep(a,b):
    d = abs(norm(a-b)); return min(d, 360-d)

# obliquity / nutation
dpsi, deps = iau2000a_radians(t)
eps0 = mean_obliquity(t.tdb)/3600.0
eps = eps0 + math.degrees(deps)
obs = earth + wgs84.latlon(LAT, LON)
names = {'Sun':sun,'Moon':moon,'Mercury':eph['mercury'],'Venus':eph['venus'],'Mars':eph['mars barycenter'],
         'Jupiter':eph['jupiter barycenter'],'Saturn':eph['saturn barycenter'],'Uranus':eph['uranus barycenter'],
         'Neptune':eph['neptune barycenter'],'Pluto':eph['pluto barycenter']}
P = {}
for n,b in names.items():
    a = obs.at(t).observe(b).apparent()   # topocentric (matters only for Moon); geocentric also stored
    ag = earth.at(t).observe(b).apparent()
    lat_, lon_, _ = ag.frame_latlon(ecliptic_frame)
    ra, dec, _ = ag.radec(epoch='date')
    # speed
    ag2 = earth.at(ts.tt_jd(t.tt+1/24)).observe(b).apparent()
    lon2 = ag2.frame_latlon(ecliptic_frame)[1].degrees
    spd = ((lon2-lon_.degrees+180)%360-180)*24
    P[n] = {'lon':float(lon_.degrees),'lat':float(lat_.degrees),'dec':float(dec.degrees),'speed':float(spd),'retro':bool(spd<0)}

# ASC / MC from apparent sidereal time & true obliquity
gast = t.gast
ramc = norm(gast*15 + LON)
e = math.radians(eps); r = math.radians(ramc); ph = math.radians(LAT)
mc = norm(math.degrees(math.atan2(math.sin(r), math.cos(r)*math.cos(e))))
asc = norm(math.degrees(math.atan2(math.cos(r), -(math.sin(r)*math.cos(e)+math.tan(ph)*math.sin(e)))))
P['ASC'] = {'lon':asc}; P['MC'] = {'lon':mc}

# Nodes: mean (Meeus 47.7) and true = osculating node from Moon geocentric state, ecliptic of date
T = (t.tt-2451545.0)/36525
mean_node = norm(125.0445479 - 1934.1362891*T + 0.0020754*T**2 + T**3/467441 - T**4/60616000)
def osc_node(tt):
    tt_ = ts.tt_jd(tt)
    m = earth.at(tt_).observe(moon)  # astrometric
    pos = m.frame_xyz(ecliptic_frame).au
    vel = m.frame_xyz_and_velocity(ecliptic_frame)[1].au_per_d
    h = np.cross(pos, vel)
    return norm(math.degrees(math.atan2(h[0], -h[1])))
true_node = osc_node(t.tt)
# light-time/aberration negligible for node; nutation is included via ecliptic_frame (true equinox of date)
P['MeanNode'] = {'lon':mean_node}; P['TrueNode'] = {'lon':true_node}

# Heliocentric (Sun-centred, geometric, ecliptic of date)
H = {}
for n in ['Mercury','Venus','Mars','Jupiter','Saturn','Uranus','Neptune','Pluto']:
    v = (names[n]-sun).at(t)
    H[n] = v.frame_latlon(ecliptic_frame)[1].degrees
H['Earth'] = (earth-sun).at(t).frame_latlon(ecliptic_frame)[1].degrees

# Lahiri ayanamsa (Swiss-Ephemeris Lahiri: 23.245524743 deg at JD 2435553.5, + IAU2006 general precession pA)
def pA(jd):
    TT=(jd-2451545.0)/36525
    return (5028.796195*TT + 1.1054348*TT**2 + 0.00007964*TT**3 - 0.000023857*TT**4 - 0.0000000383*TT**5)/3600
ayan = 23.245524743 + pA(t.tt) - pA(2435553.5)
ayan_true = ayan + math.degrees(dpsi)

# Fixed stars: Hipparcos (ESA 1997 / van Leeuwen 2007) J2000/ICRS + proper motion, observed at date
STARS = {
 'Regulus (α Leo)': Star(ra_hours=(10,8,22.311), dec_degrees=(11,58,1.95), ra_mas_per_year=-248.73, dec_mas_per_year=5.59, parallax_mas=41.13, radial_km_per_s=5.9),
 'Asellus Borealis (γ Cnc)': Star(ra_hours=(8,43,17.146), dec_degrees=(21,28,6.60), ra_mas_per_year=-106.9, dec_mas_per_year=-39.7, parallax_mas=17.88),
 'Asellus Australis (δ Cnc)': Star(ra_hours=(8,44,41.100), dec_degrees=(18,9,15.51), ra_mas_per_year=-17.67, dec_mas_per_year=-229.26, parallax_mas=23.97),
 'Praesepe (M44 centre)': Star(ra_hours=(8,40,24.0), dec_degrees=(19,40,0.0), ra_mas_per_year=-36.0, dec_mas_per_year=-12.9),
 'Praesepe (Swiss sefstars entry, Dec +19°59′)': Star(ra_hours=(8,40,6.0), dec_degrees=(19,59,0.0)),
 'Shaula (λ Sco)': Star(ra_hours=(17,33,36.520), dec_degrees=(-37,6,13.76), ra_mas_per_year=-8.53, dec_mas_per_year=-30.80, parallax_mas=5.71),
}
S = {}
for n,st in STARS.items():
    a = earth.at(t).observe(st).apparent()
    S[n] = a.frame_latlon(ecliptic_frame)[1].degrees

# Eclipses: new moons of Feb & Aug 1998, conjunction in ecliptic longitude
def nm_near(y,m,d):
    t0, t1 = ts.utc(y,m,d-3), ts.utc(y,m,d+3)
    tt, ph = almanac.find_discrete(t0, t1, almanac.moon_phases(eph))
    for ti,p in zip(tt,ph):
        if p==0:
            l = earth.at(ti).observe(sun).apparent().frame_latlon(ecliptic_frame)[1].degrees
            ml = earth.at(ti).observe(moon).apparent().frame_latlon(ecliptic_frame)[0].degrees
            return ti, l, ml
E = {}
# Greatest-eclipse instants (Swiss Ephemeris swe_sol_eclipse_when_glob; NASA/Espenak: 17:28 UT and 02:07 UT)
GREATEST = {'1998-02-26 total':(1998,2,26,17,28,23.6),'1998-08-22 annular':(1998,8,22,2,6,7.2)}
for key,(y,m,d) in {'1998-02-26 total':(1998,2,26),'1998-08-22 annular':(1998,8,22)}.items():
    ti,l,mlat = nm_near(y,m,d)
    g = GREATEST[key]; tg = ts.utc(*g)
    lg = earth.at(tg).observe(sun).apparent().frame_latlon(ecliptic_frame)[1].degrees
    E[key] = {'greatest_eclipse_utc':'%04d-%02d-%02d %02d:%02d:%04.1f'%g,'sun_lon_at_greatest':lg,'sun_lon_at_greatest_fmt':fmt(lg),'conjunction_utc':ti.utc_strftime('%Y-%m-%d %H:%M'), 'lon':l, 'lon_fmt':fmt(l), 'moon_lat_deg':mlat}

# Conception-window check (standard obstetric estimate: birth - 266 days)
concep = ts.tt_jd(t.tt-266).utc_strftime('%Y-%m-%d')

L = {k:v['lon'] for k,v in P.items()}
def mid(a,b):
    m1 = norm((a+b)/2); 
    return m1 if sep(a,b)== abs(norm(a-b)) and norm(b-a)>180 or True else m1
def mid90_orb(a,b,c):
    m = norm((a+b)/2)
    return min(sep((m%90)*4,(c%90)*4)/4, 90)  # distance on 90° dial
def dial90(x): return x%90
def d90(m,c):
    d = abs(dial90(m)-dial90(c)); return min(d,90-d)

GA = 360/((1+5**0.5)/2)**2
SEPT = {'septile':360/7,'biseptile':720/7,'triseptile':1080/7}
out = {}
out['inputs'] = {'utc':'1998-10-13 21:25','lat':LAT,'lon':LON,'ephemeris':'DE440s','frame':'apparent geocentric, true ecliptic & equinox of date',
                 'true_obliquity':eps,'nutation_dpsi_arcsec':math.degrees(dpsi)*3600,'GAST_hours':gast,'RAMC':ramc}
out['positions'] = {k:{**{kk:(round(vv,5) if isinstance(vv,float) else vv) for kk,vv in v.items()},'fmt':fmt(v['lon'])} for k,v in P.items()}
out['heliocentric'] = {k:{'lon':round(v,5),'fmt':fmt(v)} for k,v in H.items()}
out['ayanamsa_lahiri'] = {'mean':ayan,'true':ayan_true,'mean_dms':f"{int(ayan)}°{int((ayan%1)*60):02d}′{((ayan*60)%1)*60:04.1f}″"}
sid = {k:norm(L[k]-ayan_true) for k in ['Sun','Moon','Mercury','Venus','Mars','Jupiter','Saturn','ASC']}
out['sidereal'] = {k:{'lon':round(v,5),'fmt':fmt(v)} for k,v in sid.items()}
out['fixed_stars_of_date'] = {k:{'lon':round(v,5),'fmt':fmt(v)} for k,v in S.items()}
out['eclipses'] = E
out['conception_estimate_birth_minus_266d'] = concep

C = {}
# Standout degrees
C['standout'] = {'Sun':fmt(L['Sun']),'Saturn':fmt(L['Saturn']),'TrueNode':fmt(true_node),'Neptune':fmt(L['Neptune']),'Sid_Venus':fmt(sid['Venus']),
                 'Sun_from_fall_19Lib':L['Sun']-199,'Sun_to_Saturn_exalt_21Lib':201-L['Sun'],'Uranus':fmt(L['Uranus']),'Mars':fmt(L['Mars']),'Sid_Moon':fmt(sid['Moon'])}
# Fixed cross aspects
def asp(a,b,ang): return round(abs(sep(L[a],L[b])-ang),3)
C['fixed_cross'] = {'Saturn sq Moon':asp('Saturn','Moon',90),'Saturn opp Mercury':asp('Saturn','Mercury',180),'Uranus opp Moon':asp('Uranus','Moon',180),
                    'Uranus sq Saturn':asp('Uranus','Saturn',90),'Uranus sq Mercury':asp('Uranus','Mercury',90),'Moon sq Mercury':asp('Moon','Mercury',90)}
C['antiscia'] = {'Sun':fmt(180-L['Sun']),'Venus':fmt(180-L['Venus'])}
# Midpoints (90° dial)
MP = {}
def addmp(name,a,b,c):
    m = norm((L[a]+L[b])/2); MP[name]={'midpoint':fmt(m),'midpoint_far':fmt(m+180),'point':fmt(L[c]),'orb_90dial':round(d90(m,L[c]),3)}
addmp('MC = Venus/Mars','Venus','Mars','MC')
addmp('Sun = Mars/Pluto','Mars','Pluto','Sun')
addmp('Moon = ASC/MC','ASC','MC','Moon')
addmp('Moon = Jupiter/MC','Jupiter','MC','Moon')
addmp('ASC = Mercury/Uranus','Mercury','Uranus','ASC')
addmp('Jupiter = Saturn/Uranus','Saturn','Uranus','Jupiter')
C['midpoints'] = MP
# Declination
D = {k:P[k]['dec'] for k in ['Sun','Moon','Mercury','Venus','Mars','Jupiter','Saturn','Uranus','Neptune','Pluto']}
C['declination'] = {'decs':{k:round(v,3) for k,v in D.items()},'Venus||Jupiter':round(abs(D['Venus']-D['Jupiter']),3),'Saturn contra Pluto':round(abs(D['Saturn']+D['Pluto']),3),
                    'Venus_Jupiter_longitude_sep':round(sep(L['Venus'],L['Jupiter']),2)}
# Stars
C['stars'] = {'TrueNode-Regulus':round(sep(true_node,S['Regulus (α Leo)']),3),'MeanNode-Regulus':round(sep(mean_node,S['Regulus (α Leo)']),3),'Moon-Praesepe(Swiss entry)':round(sep(L['Moon'],S['Praesepe (Swiss sefstars entry, Dec +19°59′)']),3),
              'Moon-AsellusBorealis':round(sep(L['Moon'],S['Asellus Borealis (γ Cnc)']),3),'Moon-Praesepe':round(sep(L['Moon'],S['Praesepe (M44 centre)']),3),
              'MC-Shaula':round(sep(L['MC'],S['Shaula (λ Sco)']),3)}
# Heliocentric
C['helio'] = {'HelioMars':fmt(H['Mars']),'HelioMars-Moon':round(sep(H['Mars'],L['Moon']),3),'HelioSaturn':fmt(H['Saturn']),'HelioSaturn_to_0Taurus':round(30-H['Saturn'],3)}
# Golden angle
C['golden_angle'] = {'GA':GA,'Moon-MC':{'sep':round(sep(L['Moon'],L['MC']),3),'orb':round(abs(sep(L['Moon'],L['MC'])-GA),3)},
                     'Moon-Jupiter':{'sep':round(sep(L['Moon'],L['Jupiter']),3),'orb':round(abs(sep(L['Moon'],L['Jupiter'])-GA),3)},
                     'Mercury-ASC':{'sep':round(sep(L['Mercury'],L['ASC']),3),'orb':round(abs(sep(L['Mercury'],L['ASC'])-GA),3)}}
# Draconic (True node = 0 Aries; mean-node variant also)
DR = {}
for nn,node in [('true',true_node),('mean',mean_node)]:
    dr = {k:norm(L[k]-node) for k in ['ASC','Jupiter','Neptune','Moon','Sun','MC']}
    DR[nn] = {'points':{k:fmt(v) for k,v in dr.items()},'DrASC-NatalSun':round(sep(dr['ASC'],L['Sun']),3),'DrJupiter-NatalSun':round(sep(dr['Jupiter'],L['Sun']),3),
              'DrNeptune-Regulus':round(sep(dr['Neptune'],S['Regulus (α Leo)']),3),'DrNeptune-MeanNode':round(sep(dr['Neptune'],mean_node),3),'DrNeptune-TrueNode':round(sep(dr['Neptune'],true_node),3),
              'DrMoon-FebEclipse':round(sep(dr['Moon'],E['1998-02-26 total']['sun_lon_at_greatest']),3)}
C['draconic'] = DR
AE=E['1998-08-22 annular']['sun_lon_at_greatest']; FE=E['1998-02-26 total']['sun_lon_at_greatest']
C['eclipse_hits'] = {'AugEcl-MeanNode':round(sep(AE,mean_node),3),'AugEcl-TrueNode':round(sep(AE,true_node),3),'AugEcl-Regulus':round(sep(AE,S['Regulus (α Leo)']),3),'FebEcl_days_after_conception_estimate':round(ts.utc(1998,2,26,17,28).tt-(t.tt-266),1),'days_AugEcl_to_birth':None}
# 64th navamsha
NAV = 360/108
lag = sid['ASC']; p64 = norm(lag+210)
lag_idx = int(lag//NAV); idx64 = (lag_idx+63)%108; sun_idx = int(sid['Sun']//NAV)
C['navamsha64'] = {'sid_lagna':fmt(lag),'point_lagna_plus_210':fmt(p64),'sid_sun':fmt(sid['Sun']),'orb_point':round(sep(p64,sid['Sun']),3),
   'lagna_navamsha_sign':SIGNS[lag_idx%12],'navamsha64_segment':f"{fmt(idx64*NAV)} – {fmt((idx64+1)*NAV)}",'navamsha64_sign':SIGNS[idx64%12],
   'sun_navamsha_segment':f"{fmt(sun_idx*NAV)} – {fmt((sun_idx+1)*NAV)}",'sun_navamsha_sign':SIGNS[sun_idx%12],'sun_short_of_64th_segment_deg':round(idx64*NAV - sid['Sun'],3)}
# Lot of exaltation (day): ASC + 19 Aries - Sun
lot = norm(L['ASC'] + 19 - L['Sun'])
C['lot_exaltation'] = {'lot':fmt(lot),'opp_Jupiter_orb':round(abs(sep(lot,L['Jupiter'])-180),3),'day_chart':True}
# Septile
def so(a,b,k): s=sep(L[a],L[b]); return {'sep':round(s,3),'orb':round(abs(s-SEPT[k]),3)}
C['septile'] = {'Neptune-ASC (septile)':so('Neptune','ASC','septile'),'Venus-ASC (triseptile)':so('Venus','ASC','triseptile'),'Venus-Neptune (biseptile)':so('Venus','Neptune','biseptile')}
C['eclipse_hits']['days_AugEcl_to_birth'] = round(t.tt - ts.utc(1998,8,22,2).tt,1)
C['standout']['Sid_Venus']=fmt(sid['Venus'])
out['checks'] = C
out['cross_check_swiss_ephemeris_2.10'] = {'note':'swetest built from github.com/aloistr/swisseph, SE ephemeris files; see swetest_crosscheck.txt',
  'Sun':200.3339106,'Moon':127.5099843,'Mercury':212.7876264,'Venus':196.1395925,'Mars':153.8857200,'Jupiter':349.7081075,'Saturn':30.9435511,
  'Uranus':308.8202154,'Neptune':299.3856371,'Pluto':246.2143653,'MeanNode':148.5854014,'TrueNode_osculating':150.3542494,'ASC':350.6488005,'MC':265.0062146,
  'Lahiri_sidereal_Sun':176.4965862,'Helio_Mars':127.8165676,'Regulus':149.8058993,'Shaula':264.5633080,'Asellus_Borealis':127.5171126,'Praesepe_M44_sefstars':127.1805840,
  'eclipse_1998_02_26_greatest':'17:28:23.6 UT total','eclipse_1998_08_22_greatest':'02:06:07.2 UT annular'}
out['corrections_vs_earlier_quick_check'] = [
  'True Node is 0°21′ Virgo (osculating; Skyfield and Swiss Ephemeris agree to 0.003°), not 0°09′ Virgo.',
  'True Node–Regulus orb is 0.55°, not 0.33°.',
  'Draconic chart (true node): Draconic ASC 20°17′ Libra, 0.04° from the natal Sun (tighter than the 0.17° first reported); Draconic Jupiter 19°21′ Libra, 0.98° (not 0.78°); Draconic Neptune 29°02′ Leo, 0.78° from Regulus and 0.44° from the mean node.',
  'Draconic Moon 7°09′ Pisces is 0.76° from the 26 Feb 1998 eclipse (not 0.33°).',
  'The 26 Feb 1998 eclipse was about 37 days after the standard conception estimate (20 Jan 1998), so it is a first-trimester eclipse, not the conception eclipse.',
  'The 22 Aug 1998 eclipse (28°48′ Leo) is 0.21° from the mean node but 1.0° from Regulus, not on it.',
  '64th navamsha: the point Lagna+210° (26°48′ Virgo) is 0.31° from the sidereal Sun, but by whole navamsha segments the Sun sits in the 63rd (23°20′–26°40′ Virgo, D9 Leo), 10′ short of the 64th (26°40′ Virgo–0° Libra, D9 Virgo).',
  'Venus–Jupiter parallel is 0.35°, not 0.33°. Heliocentric Mars is 7°49′ Leo, not 7°48′.',
  'Fixed cross: the oppositions are tight (Uranus–Moon 1.3°, Saturn–Mercury 1.8°), the squares are wide (4.7°–7.9°), so it is a sign-based cross.']
json.dump(out, open('hidden_architecture_verified.json','w'), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
