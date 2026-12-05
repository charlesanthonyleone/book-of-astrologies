#!/usr/bin/env python3
"""Lightning audit: every number the page uses, from Skyfield + JPL DE440s, cross-checked in Swiss Ephemeris (swetest).
Birth: 13 Oct 1998 21:25 UT, Johnstown PA 40.3267N 78.9220W.  Output: lightning_verified.json"""
import json, math, subprocess, re, datetime as dt
from skyfield.api import load, wgs84, Star
from skyfield import almanac
from skyfield.framelib import ecliptic_frame
from skyfield.nutationlib import iau2000b_radians
import convertdate.hebrew as heb
import convertdate.julian as jul
import numpy as np

OUT='/workspace/book_of_astrologies/deep/lightning/lightning_verified.json'
SWE='/tmp/swisseph/bin/swetest'; EDIR='-edir/tmp/swisseph/ephe'
LAT,LON=40.3267,-78.9220
ts=load.timescale(); eph=load('/workspace/de440s.bsp')
T=ts.utc(1998,10,13,21,25,0)
earth=eph['earth']; obs=earth+wgs84.latlon(LAT,LON)
R={}
def norm(x): return x%360.0
BODY={'Sun':'sun','Moon':'moon','Mercury':'mercury barycenter','Venus':'venus barycenter','Mars':'mars barycenter',
 'Jupiter':'jupiter barycenter','Saturn':'saturn barycenter','Uranus':'uranus barycenter','Neptune':'neptune barycenter','Pluto':'pluto barycenter'}
pos={}
for n,k in BODY.items():
    a=earth.at(T).observe(eph[k]).apparent()
    lat,lon,d=a.frame_latlon(ecliptic_frame)  # ecliptic of J2000? -> use of-date below
    # of-date apparent ecliptic via true equator/ecliptic of date:
    from skyfield.framelib import true_equator_and_equinox_of_date
    x=a.frame_xyz(true_equator_and_equinox_of_date).au
    # obliquity true
    from skyfield.nutationlib import mean_obliquity
    jd=T.tdb
    dpsi,deps=iau2000b_radians(T)
    eps=math.radians(mean_obliquity(jd)/3600.0)+deps
    # rotate equatorial (true equator of date) to ecliptic of date
    y=x[1]*math.cos(eps)+x[2]*math.sin(eps); z=-x[1]*math.sin(eps)+x[2]*math.cos(eps)
    lon_=norm(math.degrees(math.atan2(y,x[0]))); lat_=math.degrees(math.asin(z/np.linalg.norm(x)))
    pos[n]={'lon':lon_,'lat':lat_}
# true node + Zeus/Vulkanus/Apollon etc via swetest
def swe(args):
    return subprocess.run([SWE,EDIR,'-b13.10.1998','-ut21:25:00']+args+['-head'],capture_output=True,text=True).stdout
def swe_lonlat(code,extra=()):
    o=swe(['-p'+code,'-fPlb','-g,']+list(extra)).strip().splitlines()[0].split(',')
    return float(o[1]),float(o[2]) if len(o)>2 else None
def swe1(args):
    o=swe(args+['-g,']).strip().splitlines()[0].split(',')
    return float(o[-2]),float(o[-1])
swe_l={}
for n,c in {'Sun':'0','Moon':'1','Mercury':'2','Venus':'3','Mars':'4','Jupiter':'5','Saturn':'6','Uranus':'7','Neptune':'8','Pluto':'9','TrueNode':'t'}.items():
    swe_l[n]=swe_lonlat(c)
pos['TrueNode']={'lon':swe_l['TrueNode'][0],'lat':0.0}
# Uranian TNPs: J=Cupido K=Hades L=Zeus M=Kronos N=Apollon O=Admetos P=Vulkanus Q=Poseidon
tnp={}
for nm,c in {'Cupido':'J','Hades':'K','Zeus':'L','Kronos':'M','Apollon':'N','Admetos':'O','Vulkanus':'P','Poseidon':'Q'}.items():
    tnp[nm]=swe_lonlat(c)[0]
pos['Chiron']={'lon':swe_lonlat('D')[0],'lat':0}
# houses (Placidus) and ASC/MC: swetest, and own check
h=swe(['-house'+str(LON)+','+str(LAT)+',P','-fPl','-p0','-g,']).strip().splitlines()
asc=mc=None
for ln in h:
    if ln.startswith('Ascendant'): asc=float(ln.split(',')[1])
    if ln.startswith('MC'): mc=float(ln.split(',')[1])
# own ASC/MC check from LST + true obliquity
gast=T.gast; lst=(gast*15+LON)%360   # degrees
dpsi,deps=iau2000b_radians(T)
from skyfield.nutationlib import mean_obliquity
eps=math.radians(mean_obliquity(T.tdb)/3600.0)+deps
ramc=math.radians(lst)
mc_own=norm(math.degrees(math.atan2(math.sin(ramc),math.cos(ramc)*math.cos(eps))))
if abs(mc_own-mc)>180: mc_own=norm(mc_own+180)
asc_own=norm(math.degrees(math.atan2(math.cos(ramc),-(math.sin(ramc)*math.cos(eps)+math.tan(math.radians(LAT))*math.sin(eps)))))
# ensure ASC is the eastern one
if abs(((asc_own-asc+180)%360)-180)>90: asc_own=norm(asc_own+180)
pos['ASC']={'lon':asc,'lat':0}; pos['MC']={'lon':mc,'lat':0}
R['positions']=pos; R['tnp']=tnp
R['asc_mc_check']={'asc_swe':asc,'asc_own':asc_own,'mc_swe':mc,'mc_own':mc_own}
R['skyfield_vs_swiss_arcsec']={n:round(abs(((pos[n]['lon']-swe_l[n][0]+180)%360)-180)*3600,3) for n in BODY}

# horizon coordinates at birth
alt={}
for n,k in BODY.items():
    a=obs.at(T).observe(eph[k]).apparent(); al,az,_=a.altaz()
    alt[n]={'alt':al.degrees,'az':az.degrees}
R['horizon']=alt
sun_alt=alt['Sun']['alt']
# sunrise/sunset local (EDT = UTC-4)
t0=ts.utc(1998,10,13,0,0); t1=ts.utc(1998,10,14,12,0)
f=almanac.sunrise_sunset(eph,wgs84.latlon(LAT,LON)); tt,ev=almanac.find_discrete(t0,t1,f)
R['sun_events_utc']=[(x.utc_iso(),int(e)) for x,e in zip(tt,ev)]
R['jupiter_asc_sep_deg']=abs(((pos['Jupiter']['lon']-asc+180)%360)-180)
# Jupiter's actual rise time that night (was it just rising?)
tr,er=almanac.find_discrete(ts.utc(1998,10,13,12),ts.utc(1998,10,14,12),almanac.risings_and_settings(eph,eph['jupiter barycenter'],wgs84.latlon(LAT,LON)))
R['jupiter_rise_set_utc']=[(x.utc_iso(),int(e)) for x,e in zip(tr,er)]

# lunation: moon age
tp,yp=almanac.find_discrete(ts.utc(1998,9,1),ts.utc(1998,11,15),almanac.moon_phases(eph))
R['moon_phases_utc']=[(x.utc_iso(),['New','FirstQ','Full','LastQ'][int(y)]) for x,y in zip(tp,yp)]
nm=[x for x,y in zip(tp,yp) if y==0 and x.tt<T.tt][-1]
R['moon_age_days']=T.tt-nm.tt; R['last_new_moon']=nm.utc_iso()
elong=norm(pos['Moon']['lon']-pos['Sun']['lon']); R['elongation']=elong
R['lunar_day_number']=int(R['moon_age_days'])+1

# fixed stars (swetest, with latitude, true equinox of date)
stars={}
for key,name in {'Praesepe':'Praesepe','AsellusBorealis':'Asellus Borealis','AsellusAustralis':'Asellus Australis','Regulus':'Regulus','Antares':'Antares','Aldebaran':'Aldebaran','Shaula':'Shaula','Castor':'Castor'}.items():
    l,b=swe1(['-pf','-xf'+name,'-fPlb']); stars[key]={'lon':l,'lat':b}
R['stars']=stars
def angsep(l1,b1,l2,b2):
    l1,b1,l2,b2=map(math.radians,(l1,b1,l2,b2))
    c=math.sin(b1)*math.sin(b2)+math.cos(b1)*math.cos(b2)*math.cos(l1-l2)
    return math.degrees(math.acos(max(-1,min(1,c))))
ml,mb=pos['Moon']['lon'],pos['Moon']['lat']
R['moon_vs_stars']={k:{'dlon':ml-v['lon'],'dlat':mb-v['lat'],'sep':angsep(ml,mb,v['lon'],v['lat'])} for k,v in stars.items() if k in('Praesepe','AsellusBorealis','AsellusAustralis')}
# is the star pair 'Asses' in longitude order: Borealis 127.52 Australis 128.70; Moon between Praesepe and Aselli
# Ayanamsa & nakshatras (Lahiri via swetest)
ay=float(swe(['-sid1','-p0','-fPlbs','-g,','-n1']).strip().splitlines()[0].split(',')[1]) if False else None
sid={}
o=swe(['-sid1','-p0','-fl','-g,']).strip().splitlines()[0]
sun_sid=float(o.split(',')[0]) if ',' in o else float(o)
ayan=pos['Sun']['lon']-sun_sid; ayan=ayan if ayan>0 else ayan+360
R['lahiri_ayanamsa_deg']=ayan
NAK=['Ashvini','Bharani','Krittika','Rohini','Mrigashira','Ardra','Punarvasu','Pushya','Ashlesha','Magha','Purva Phalguni','Uttara Phalguni','Hasta','Chitra','Swati','Vishakha','Anuradha','Jyeshtha','Mula','Purva Ashadha','Uttara Ashadha','Shravana','Dhanishta','Shatabhisha','Purva Bhadrapada','Uttara Bhadrapada','Revati']
def nak(lon):
    s=norm(lon-ayan); i=int(s//(360/27)); p=int((s%(360/27))//(360/108))+1
    return {'sid':s,'nak':NAK[i],'idx':i+1,'pada':p,'into_pada_deg':(s%(360/108)),'sign_deg':s%30,'sign':int(s//30)}
nk={n:nak(pos[n]['lon']) for n in list(BODY)+['TrueNode','ASC','MC']}
nk['Ketu']=nak(pos['TrueNode']['lon']+180)
R['nakshatra']=nk
# who occupies Ardra, Vishakha, Jyeshtha, Chitra, PBh?
occ={}
for target in ['Ardra','Vishakha','Jyeshtha','Chitra','Purva Bhadrapada','Mula','Swati','Pushya']:
    occ[target]=[n for n,v in nk.items() if v['nak']==target]
R['nak_occupants']=occ
# birth-time sensitivity of lagna pada: minutes until ASC crosses pada 3 start (326.6667 sid) backwards
def asc_at(minutes):
    t=ts.utc(1998,10,13,21,25+minutes,0)
    gast=t.gast; lst=(gast*15+LON)%360
    ramc=math.radians(lst)
    a=norm(math.degrees(math.atan2(math.cos(ramc),-(math.sin(ramc)*math.cos(eps)+math.tan(math.radians(LAT))*math.sin(eps)))))
    if abs(((a-asc+180)%360)-180)>90: a=norm(a+180)
    return a
# find minutes where sidereal ASC = 326.6667 (pada boundary)
lo,hi=-10,0
tgt=norm(326.666667+ayan)
for _ in range(60):
    mid=(lo+hi)/2
    if ((asc_at(mid)-tgt+180)%360)-180>0: hi=mid
    else: lo=mid
R['lagna_pada3_starts_minutes_before_birth']=-(lo+hi)/2
# lagna nakshatra robustness: minutes earlier/later until sidereal ASC leaves PBh (320.0 - 333.3333)
def cross(tgt_sid, lo, hi):
    tgt=norm(tgt_sid+ayan)
    for _ in range(60):
        mid=(lo+hi)/2
        v=((asc_at(mid)-tgt+180)%360)-180
        if (v>0)==(((asc_at(lo)-tgt+180)%360)-180>0): lo=mid
        else: hi=mid
    return (lo+hi)/2
R['lagna_PBh_entered_min']=cross(320.0,-60,0)
R['lagna_PBh_left_min']=cross(333.333333,0,60)
R['lagna_pada2_to_3_min']=cross(326.666667,-5,0)
# Jupiter dig bala (Brihat Parashara Hora Shastra 27): strength in virupas = 60*(angular distance from the powerless house cusp)/180.
# Jupiter/Mercury weakest in the 7th house (cusp = ASC+180).
d7=abs(((pos['Jupiter']['lon']-(asc+180)+180)%360)-180)
R['jupiter_dig_bala_virupa']=60*d7/180
# Kala-purusha etc not used.

# Etruscan sky regions (Pliny NH 2.143): N=0 clockwise 22.5 deg each; region 1 = N to NNE
def region(az): return int((az%360)//22.5)+1
RG={n:{'az':alt[n]['az'],'alt':alt[n]['alt'],'region':region(alt[n]['az'])} for n in alt}
R['etruscan_regions']=RG
# Equinoctial east is 90 deg true. At Johnstown on the day, Sun rises at azimuth:
sunr=[x for x,e in zip(tt,ev) if e==1][0]
a=obs.at(sunr).observe(eph['sun']).apparent().altaz(); R['sunrise_az_deg']=a[1].degrees
# Hebrew date
y,m,d=heb.from_gregorian(1998,10,13); R['hebrew_date']=(y,m,d)
R['hebrew_month_name']=['Nisan','Iyar','Sivan','Tammuz','Av','Elul','Tishri','Heshvan','Kislev','Tevet','Shevat','Adar','Adar II'][m-1] if m<=13 else None
R['hebrew_birthday_2026']=heb.to_gregorian(5787,7,23)
R['hebrew_rosh_hashana_5759']=heb.to_gregorian(5759,7,1)
# Age in 2026
R['age_on_2026_12_04']=(dt.date(2026,12,4)-dt.date(1998,10,13)).days/365.2425
# Maya / Aztec
jdn=int(math.floor(T.utc.tt if False else 0)) 
import convertdate.gregorian as greg
jd0=greg.to_jd(1998,10,13)+0.5   # JDN at 12h
jdn=int(jd0)
lc=jdn-584283
R['long_count_days']=lc
b=lc//144000; k=(lc%144000)//7200; t_=(lc%7200)//360; u=(lc%360)//20; kin=lc%20
R['long_count']=f"{b}.{k}.{t_}.{u}.{kin}"
tz_num=(lc+3)%13+1   # 0.0.0.0.0 = 4 Ahau: number 4 -> (0+3)%13+1=4
tz_name=(lc+19)%20   # Ahau idx 19 (0-based) at lc=0
TZN=['Imix','Ik','Akbal','Kan','Chikchan','Kimi','Manik','Lamat','Muluk','Ok','Chuen','Eb','Ben','Ix','Men','Cib','Caban','Etznab','Cauac','Ahau']
AZN=['Cipactli','Ehecatl','Calli','Cuetzpalin','Coatl','Miquiztli','Mazatl','Tochtli','Atl','Itzcuintli','Ozomatli','Malinalli','Acatl','Ocelotl','Cuauhtli','Cozcacuauhtli','Ollin','Tecpatl','Quiahuitl','Xochitl']
R['tzolkin']=(int(tz_num),TZN[tz_name]); R['tonalpohualli']=(int(tz_num),AZN[tz_name])
# position in 260 count (1..260): n with n%13==num%13 and n%20==idx+1
pos260=[n for n in range(1,261) if (n-1)%13+1==tz_num and (n-1)%20==tz_name][0]
R['tonalpohualli_day_number']=pos260
LD=['Xiuhtecuhtli','Tlaltecuhtli','Chalchiuhtlicue','Tonatiuh','Tlazolteotl','Mictlantecuhtli','Centeotl','Tlaloc','Ehecatl','Tezcatlipoca','Mictecacihuatl','Tlahuizcalpantecuhtli','Citlalicue']
LN=['Xiuhtecuhtli','Tezcatlipoca','Piltzintecuhtli','Centeotl','Mictlantecuhtli','Chalchiuhtlicue','Tlazolteotl','Tepeyollotl','Tlaloc']
R['lord_of_day']=LD[(int(tz_num)-1)%13]; R['lord_of_night']=LN[(pos260-1)%9]
# check continuity of count with Caso's Aztec anchor: 1 Coatl on 13 Aug 1521 (Julian)
jdC=jul.to_jd(1521,8,13)+0.5; lcC=int(jdC)-584283
nC=(lcC+3)%13+1; iC=(lcC+19)%20
R['caso_check_13Aug1521_julian']=(int(nC),AZN[iC])
# 819-count
R['k_awiil_819']={'mod819':lc%819,'station_mod':(-3)%819}
# next/prev station day (stations at lc = -3 mod 819 => 'station' of the count start 4 Ahau 13 Ahau? use convention Thompson: day 0 base at 9.0.0.0.0? keep generic)
R['k_awiil_819']['days_since_last_station']=(lc+3)%819; R['k_awiil_819']['days_to_next']=819-((lc+3)%819)
# Chinese pillars (clock EDT 17:25 and local mean time)
STEM='Jia Yi Bing Ding Wu Ji Geng Xin Ren Gui'.split(); BR='Zi Chou Yin Mao Chen Si Wu Wei Shen You Xu Hai'.split()
di=(jdn-2451545+54)%60
R['bazi_day']=STEM[di%10]+'-'+BR[di%12]
R['bazi_year']='Wu-Yin'  # 1998 after Lichun (4 Feb)
R['bazi_month']='Ren-Xu'  # after Han Lu (8 Oct 1998), Xu month, Wu-year -> Jia-Yin start
NAYIN={('Wu','Zi'):'Pi Li Huo (thunderbolt fire)',('Ji','Chou'):'Pi Li Huo (thunderbolt fire)'}
pillars=[R['bazi_year'],R['bazi_month'],R['bazi_day']]
for hr,nm_ in (('Xin-You','clock 17:25 EDT'),('Geng-Shen','local mean time 16:09')): pass
R['bazi_hour_options']={'clock_EDT_You':'Xin-You' if STEM[di%10] in('Ji','Gui') or True else '', 'LMT_Shen':'Geng-Shen'}
R['thunderbolt_fire_nayin_in_pillars']=any(tuple(p.split('-')) in NAYIN for p in pillars)
# ming gua (Eight Mansions), male 1998
yy=98; mg=(100-yy)%9 or 9
R['ming_gua_male_1998']=mg  # 2 -> Kun
# Tibetan parkha (tibastro.be): count = mother_age - own_age + 1 ; mother 37 at birth, own age 0 => counted as 1? use 37-... -> see page text
R['parkha']={'note':'count 38 (mother 37, own age 0, +1): linear->Zon, single-zigzag->Kham, full-zigzag->Tsin(thunder)'}
# Zhen hexagram membership
LOWER_ROWS={'Qian':[1,34,5,26,11,9,14,43],'Zhen':[25,51,3,27,24,42,21,17],'Kan':[6,40,29,4,7,59,64,47],'Gen':[33,62,39,52,15,53,56,31],
            'Kun':[12,16,8,23,2,20,35,45],'Xun':[44,32,48,18,46,57,50,28],'Li':[13,55,63,22,36,37,30,49],'Dui':[10,54,60,41,19,61,38,58]}
COLS=['Qian','Zhen','Kan','Gen','Kun','Xun','Li','Dui']
hexa={}
for lw,row in LOWER_ROWS.items():
    for up,hx in zip(COLS,row): hexa[hx]=(up,lw)
assert sorted(hexa)==list(range(1,65))
zhen=sorted(h for h,(u,l) in hexa.items() if 'Zhen' in (u,l))
R['zhen_hexagrams_all']=zhen
HD=json.load(open('/workspace/book_of_astrologies/deep/humandesign/hd_chart.json'))['true']
mygates=sorted({a['gate'] for a in HD['acts'].values()})
R['hd_gates']=mygates
R['hd_zhen_gates']=[g for g in mygates if g in zhen]
R['hd_zhen_gate_acts']={g:[(k,HD['acts'][k]['line'],hexa[g]) for k in HD['acts'] if HD['acts'][k]['gate']==g] for g in R['hd_zhen_gates']}
R['hd_gate51_acts']=[(k,v['lon'],v['line']) for k,v in HD['acts'].items() if v['gate']==51]
R['hd_channels']=HD['channels']
# HD gate 51 span
ORDER=[41,19,13,49,30,55,37,63,22,36,25,17,21,51,42,3,27,24,2,23,8,20,16,35,45,12,15,52,39,53,62,56,31,33,7,4,29,59,40,64,47,6,46,18,48,57,32,50,28,44,1,43,14,34,9,5,26,11,10,58,38,54,61,60]
gs=(302+ORDER.index(51)*5.625)%360
R['gate51_span']=(gs,gs+5.625); R['gate51_earth_into_gate']=norm(pos['Sun']['lon']+180)-gs
# Hellenistic: Ptolemy sign thunder
R['ptolemy_thunder_signs']={'Aries':'thunder or hail','Taurus (following part near Hyades)':'thunder and lightning','Virgo':'moist and marked by thunder-storms','Scorpio':'thunder and fire'}
SIGNS=['Aries','Taurus','Gemini','Cancer','Leo','Virgo','Libra','Scorpio','Sagittarius','Capricorn','Aquarius','Pisces']
R['signs']={n:SIGNS[int(pos[n]['lon']//30)] for n in pos}
# Sabian degrees for the whole chart (Jones/Wheeler 1925 numbering: degree = floor(deg-in-sign)+1)
R['sabian_degree']={n:[SIGNS[int(pos[n]['lon']//30)],int((pos[n]['lon']%30))+1] for n in pos}
# Planetary hour and weekday
R['weekday']=dt.date(1998,10,13).strftime('%A')
# Zeus TNP aspects
def asp(a,b):
    d=abs(((a-b+180)%360)-180)
    out=[]
    for nm,ang in (('conjunction',0),('sextile',60),('square',90),('trine',120),('opposition',180)):
        if abs(d-ang)<=3: out.append((nm,round(abs(d-ang),3)))
    return d,out
TL={k:v['lon'] for k,v in pos.items()}; TL.update({'Zeus':tnp['Zeus'],'Vulkanus':tnp['Vulkanus'],'Apollon':tnp['Apollon']})
R['zeus_vulkanus_aspects']={}
for t in ('Zeus','Vulkanus'):
    R['zeus_vulkanus_aspects'][t]={k:asp(TL[t],v)[1] for k,v in TL.items() if k!=t and asp(TL[t],v)[1]}
R['zeus_midpoint']={'mars_mercury_mid':((TL['Mars']+TL['Mercury'])/2)%360,'zeus':TL['Zeus'],'orb':abs(((((TL['Mars']+TL['Mercury'])/2)%360)-TL['Zeus']+180)%360-180)}
json.dump(R,open(OUT,'w'),indent=1,default=str)
print('wrote',OUT)
