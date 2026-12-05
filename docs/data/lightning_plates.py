import sys, json, math
sys.path.insert(0,'/workspace/book_of_astrologies/deep/hidden')
from plate_common import *
import numpy as np
from matplotlib.patches import Rectangle, Wedge, Circle, Polygon, FancyBboxPatch
from skyfield.api import load, wgs84
from skyfield.nutationlib import iau2000b_radians, mean_obliquity
OUT='/workspace/book_of_astrologies/deep/lightning/'
R=json.load(open(OUT+'lightning_verified.json'))
POS=R['positions']; HZ=R['horizon']
LATD,LOND=40.3267,-78.9220
ts=load.timescale(); eph=load('/workspace/de440s.bsp'); earth=eph['earth']; obs=earth+wgs84.latlon(LATD,LOND)
def ecl_altaz(lon,lat,t):
    dpsi,deps=iau2000b_radians(t); eps=math.radians(mean_obliquity(t.tdb)/3600.0)+deps
    l,b=math.radians(lon),math.radians(lat)
    x=math.cos(b)*math.cos(l); y=math.cos(b)*math.sin(l)*math.cos(eps)-math.sin(b)*math.sin(eps); z=math.cos(b)*math.sin(l)*math.sin(eps)+math.sin(b)*math.cos(eps)
    ra=math.atan2(y,x); dec=math.asin(z)
    lst=math.radians((t.gast*15+LOND)%360); H=lst-ra
    phi=math.radians(LATD)
    alt=math.asin(math.sin(dec)*math.sin(phi)+math.cos(dec)*math.cos(phi)*math.cos(H))
    az=math.atan2(-math.cos(dec)*math.sin(H), math.sin(dec)*math.cos(phi)-math.cos(dec)*math.sin(phi)*math.cos(H))
    return math.degrees(alt), math.degrees(az)%360
T=ts.utc(1998,10,13,21,25,0)
chk=ecl_altaz(POS['Jupiter']['lon'],POS['Jupiter']['lat'],T)
print('Jupiter altaz own formula',chk,'skyfield',HZ['Jupiter'])
def foot(fig,bg,txt):
    pass
GL={'Sun':'☉','Moon':'☽','Mercury':'☿','Venus':'♀','Mars':'♂','Jupiter':'♃','Saturn':'♄','Uranus':'♅','Neptune':'♆','Pluto':'♇'}
def pretty(s): return s

# ---------------- Plate 1: eastern horizon ----------------
def plate1():
    fig,bg=canvas('The Eastern Horizon at Birth','Lightning · where Jupiter stood',1,seed=11)
    ax=fig.add_axes([0.06,0.20,0.58,0.60]); ax.set_facecolor('none')
    ax.set_xlim(45,150); ax.set_ylim(-26,44)
    ax.add_patch(Rectangle((45,-26),105,26,fc='#0a0c18',ec='none',zorder=0))
    ax.axhline(0,color=GOLD,lw=1.2,alpha=0.8); ax.axhline(-0.57,color=GOLD,lw=0.6,ls=(0,(3,3)),alpha=0.5)
    ax.text(147,1.0,'true horizon',color=MUTE,fontproperties=SANSL,fontsize=9,ha='right')
    # Pliny region boundaries (22.5 deg): 45,67.5,90,112.5,135
    for b,lab in ((45,'4'),(67.5,'5'),(90,'6'),(112.5,'7'),(135,'8')): pass
    regs=[(45,67.5,4),(67.5,90,4),(90,112.5,5),(112.5,135,6),(135,157.5,7)]
    for x0,x1,n in [(45,67.5,3),(67.5,90,4),(90,112.5,5),(112.5,135,6),(135,150,7)]:
        ax.axvline(x0,color=LINE,lw=0.8,zorder=1)
        ax.text((x0+min(x1,150))/2,41.2,f'region {n}',color=MUTE,fontproperties=SANSL,fontsize=9,ha='center')
    ax.add_patch(Rectangle((90,-26),22.5,70,fc=GOLD,alpha=0.05,ec='none',zorder=0))
    # ecliptic curve
    pts=[]
    for lon in np.arange(300,380,0.5):
        a,z=ecl_altaz(lon%360,0,T)
        if 45<=z<=150: pts.append((z,a))
    pts=np.array(pts); ax.plot(pts[:,0],pts[:,1],color=ROSE,lw=1.4,alpha=0.85,zorder=3)
    ax.text(118,15.5,'the ecliptic',color=ROSE,fontproperties=ITAL,fontsize=12,ha='right',rotation=22)
    # ASC point
    az_asc=None
    # find where ecliptic crosses horizon: lon = ASC
    a0,z0=ecl_altaz(POS['ASC']['lon'],0,T); az_asc=z0
    ax.plot([z0],[a0],marker='o',ms=9,mfc='none',mec=GOLD2,mew=1.4,zorder=6)
    ax.annotate('',xy=(z0,a0),xytext=(z0-9,-9),arrowprops=dict(arrowstyle='-',color=GOLD2,lw=0.7))
    ax.text(z0-9.4,-9.4,f"Ascendant 20°38′ Pisces\naz {z0:.1f}°",color=GOLD2,fontproperties=SANSM,fontsize=10,va='top',ha='right')
    # equinoctial east, sunrise az
    ax.axvline(90,color=TEAL,lw=0.8,ls=(0,(2,3)),alpha=0.8); ax.text(90.4,-24.5,'due east 90°',color=TEAL,fontproperties=SANSL,fontsize=9)
    ax.axvline(R['sunrise_az_deg'],color=GOLD,lw=0.6,ls=(0,(2,4)),alpha=0.6); ax.text(R['sunrise_az_deg']+0.4,-21.5,f"sunrise that morning {R['sunrise_az_deg']:.1f}°",color=GOLD,fontproperties=SANSL,fontsize=9)
    # bodies
    for n in ('Jupiter','Saturn','Uranus','Neptune'):
        a=HZ[n]['alt']; z=HZ[n]['az']
        if 45<=z<=150:
            big=(n=='Jupiter')
            ax.text(z,a,GL[n],fontproperties=GLY,fontsize=34 if big else 20,color=GOLD2 if big else IVORY,ha='center',va='center',zorder=8)
            if big:
                ax.annotate('',xy=(z,a+1.8),xytext=(z+9,10),arrowprops=dict(arrowstyle='-',color=GOLD2,lw=0.7))
                ax.text(z+9.4,10.2,f"Jupiter  alt {a:+.2f}°  az {z:.1f}°\n19°42′ Pisces ℞",color=GOLD2,fontproperties=SANSM,fontsize=10.5,ha='left',va='bottom')
            else:
                ax.text(z,a-3.0,f"{n}  alt {a:+.1f}°",color=MUTE,fontproperties=SANSL,fontsize=9,ha='center',va='top')
    ax.set_xticks([45,60,75,90,105,120,135,150]); ax.set_yticks([-20,-10,0,10,20,30,40])
    ax.tick_params(colors=MUTE,labelsize=9)
    for s in ax.spines.values(): s.set_color(LINE)
    ax.set_xlabel('azimuth (° from north, clockwise)',color=MUTE,fontproperties=SANSL,fontsize=10)
    ax.set_ylabel('altitude (°)',color=MUTE,fontproperties=SANSL,fontsize=10)
    # right panel text
    tx=0.675; y=0.76
    bg.text(tx,y,'What the computation says',fontproperties=SERIF_SB,fontsize=19,color='#f4efe3'); y-=0.045
    lines=[('Jupiter',f"{dm(POS['Jupiter']['lon'])} ℞  ·  ecliptic latitude {POS['Jupiter']['lat']:+.2f}°"),
           ('Ascendant',f"{dm(POS['ASC']['lon'])}"),
           ('Separation in longitude',f"{R['jupiter_asc_sep_deg']:.3f}°  (Jupiter is the 'last degree before the angle')"),
           ('Jupiter upper-limb rise',f"{R['jupiter_rise_set_utc'][0][0][11:19]} UT  —  about 2 min after 21:25:00 UT"),
           ('Sun at birth',f"alt {HZ['Sun']['alt']:+.1f}°, az {HZ['Sun']['az']:.0f}° — daylight; set 22:39 UT"),
           ('Etruscan region (Pliny NH 2.143)','Jupiter az 96.4° → region 5, the first of the E→S quarter')]
    for k,v in lines:
        bg.text(tx,y,k.upper(),fontproperties=SANSM,fontsize=8.6,color=GOLD); y-=0.024
        bg.text(tx,y,v,fontproperties=SANS,fontsize=10.2,color=IVORY,wrap=True); y-=0.047
    bg.text(tx,y-0.005,"Skyfield + DE440s, geometric altitude (no refraction);\nswetest agrees on longitudes to 0.1″.\nBirth time is a recorded minute, so 'about 2 min' is the\nhonest precision.",fontproperties=ITAL,fontsize=10.5,color=MUTE,va='top')
    fig.savefig(OUT+'plate1_horizon.png',dpi=DPI,facecolor=BG); plt.close(fig)

# ---------------- Plate 3: Moon on the Aselli / Praesepe ----------------
def plate3():
    fig,bg=canvas('The Moon on the Manger','Lightning · Hellenistic storm stars',3,seed=33)
    ax=fig.add_axes([0.06,0.14,0.60,0.66]); ax.set_facecolor('#080a16')
    ax.set_xlim(124.2,131.6); ax.set_ylim(-5.6,5.4); ax.set_aspect('equal')
    ax.axhline(0,color=ROSE,lw=1.0,alpha=0.6); ax.text(131.5,0.15,'ecliptic',color=ROSE,fontproperties=ITAL,fontsize=11,ha='right')
    st=R['stars']
    # Moon track +-12h every hour
    tr=[]
    for h in range(-12,13):
        t=ts.utc(1998,10,13,21+h,25,0); a=earth.at(t).observe(eph['moon']).apparent()
        # use the same ecliptic-of-date conversion as compute.py
        from skyfield.framelib import true_equator_and_equinox_of_date
        x=a.frame_xyz(true_equator_and_equinox_of_date).au
        dpsi,deps=iau2000b_radians(t); eps=math.radians(mean_obliquity(t.tdb)/3600.0)+deps
        yy=x[1]*math.cos(eps)+x[2]*math.sin(eps); zz=-x[1]*math.sin(eps)+x[2]*math.cos(eps)
        tr.append((h,math.degrees(math.atan2(yy,x[0]))%360, math.degrees(math.asin(zz/np.linalg.norm(x)))))
    tr=np.array(tr); ax.plot(tr[:,1],tr[:,2],color=IVORY,lw=0.8,alpha=0.35,ls=(0,(2,3)))
    for h,l,b in tr:
        if int(h)%6==0 and 124.2<l<131.6: ax.text(l,b-0.45,f'{int(h):+d} h',color=MUTE,fontproperties=SANSL,fontsize=8.5,ha='center')
    # Praesepe
    ax.add_patch(Circle((st['Praesepe']['lon'],st['Praesepe']['lat']),0.8,fc='none',ec=TEAL,lw=0.9,ls=(0,(2,2)),alpha=0.8))
    rng=np.random.default_rng(5)
    for i in range(60):
        r=0.75*math.sqrt(rng.random()); th=rng.random()*2*math.pi
        ax.scatter(st['Praesepe']['lon']+r*math.cos(th),st['Praesepe']['lat']+r*math.sin(th),s=rng.random()*6+1,c=IVORY,alpha=0.6,lw=0)
    ax.text(st['Praesepe']['lon'],st['Praesepe']['lat']+1.0,'Praesepe (M44, the Manger)',color=TEAL,fontproperties=SANSM,fontsize=10,ha='center')
    for key,nm,mag in (('AsellusBorealis','Asellus Borealis (γ Cnc)',4.7),('AsellusAustralis','Asellus Australis (δ Cnc)',3.9)):
        ax.scatter(st[key]['lon'],st[key]['lat'],s=140-18*mag,c=GOLD2,alpha=0.95,lw=0,zorder=6)
        ax.text(st[key]['lon']+0.12,st[key]['lat']+0.28,nm+f"\nlon {st[key]['lon']:.3f}°  lat {st[key]['lat']:+.2f}°",color=GOLD2,fontproperties=SANSL,fontsize=9.2)
    # Moon disc
    ml,mb=POS['Moon']['lon'],POS['Moon']['lat']
    ax.add_patch(Circle((ml,mb),0.26,fc='#e9e4d8',ec=GOLD,lw=1.2,zorder=9))
    ax.text(ml+0.4,mb-0.1,f"Moon at birth\nlon {ml:.3f}°  lat {mb:+.2f}°",color='#f4efe3',fontproperties=SANSM,fontsize=10)
    # separations
    for key,col in (('AsellusBorealis',GOLD),):
        ax.plot([ml,st[key]['lon']],[mb,st[key]['lat']],color=col,lw=0.8,ls=(0,(1,2)))
    ax.set_xlabel('ecliptic longitude of date (°)  — 127.5° = 7°30′ Leo',color=MUTE,fontproperties=SANSL,fontsize=10); ax.set_ylabel('ecliptic latitude (°)',color=MUTE,fontproperties=SANSL,fontsize=10)
    ax.tick_params(colors=MUTE,labelsize=9)
    for s in ax.spines.values(): s.set_color(LINE)
    ms=R['moon_vs_stars']
    tx=0.70; y=0.76
    bg.text(tx,y,'Longitude: on it.\nLatitude: not.',fontproperties=SERIF_SB,fontsize=20,color='#f4efe3',va='top'); y-=0.10
    rows=[('Moon − Asellus Borealis',f"Δlon {ms['AsellusBorealis']['dlon']:+.3f}°  ·  true separation {ms['AsellusBorealis']['sep']:.1f}°"),
          ('Moon − Praesepe',f"Δlon {ms['Praesepe']['dlon']:+.3f}°  ·  true separation {ms['Praesepe']['sep']:.1f}°"),
          ('Moon − Asellus Australis',f"Δlon {ms['AsellusAustralis']['dlon']:+.3f}°  ·  true separation {ms['AsellusAustralis']['sep']:.1f}°"),
          ('Ptolemy, Tet. I.9','Manger: nature of Mars and Moon;\nthe two Asses: Mars and Sun'),
          ('Ptolemy II.13 / Aratus 892–908','a dimmed Manger = downpour; clear and\ntwinkling = heavy winds; a vanished Manger\nin fair weather = storm.'),
          ('At birth','Moon alt −20.5° — below the horizon.\nNo one watched this cluster that night.')]
    for k,v in rows:
        bg.text(tx,y,k.upper(),fontproperties=SANSM,fontsize=8.6,color=GOLD); y-=0.022
        n=v.count('\n')+1
        bg.text(tx,y,v,fontproperties=SANS,fontsize=10,color=IVORY,va='top'); y-=0.026*n+0.022
    fig.savefig(OUT+'plate3_moon_aselli.png',dpi=DPI,facecolor=BG); plt.close(fig)

# ---------------- Plate 4: Gate 51 and the Zhen map ----------------
LOWER={'Qian':[1,34,5,26,11,9,14,43],'Zhen':[25,51,3,27,24,42,21,17],'Kan':[6,40,29,4,7,59,64,47],'Gen':[33,62,39,52,15,53,56,31],'Kun':[12,16,8,23,2,20,35,45],'Xun':[44,32,48,18,46,57,50,28],'Li':[13,55,63,22,36,37,30,49],'Dui':[10,54,60,41,19,61,38,58]}
COLS=['Qian','Zhen','Kan','Gen','Kun','Xun','Li','Dui']
TRI={'Qian':'☰','Zhen':'☳','Kan':'☵','Gen':'☶','Kun':'☷','Xun':'☴','Li':'☲','Dui':'☱'}
def plate4():
    fig,bg=canvas('Gate 51 — Thunder Twice','Human Design · I Ching · the strongest tie',4,seed=44)
    # left: wheel arc strip
    ax=fig.add_axes([0.05,0.52,0.90,0.26]); ax.set_xlim(9.0,27.0); ax.set_ylim(0,3.2); ax.axis('off')
    gates=[(21,9.5,15.125),(51,15.125,20.75),(42,20.75,26.375)]
    for g,a0,a1 in gates:
        on=(g==51)
        ax.add_patch(Rectangle((a0,0.9),a1-a0,1.1,fc=(GOLD if on else INDIGO),alpha=0.22 if on else 0.9,ec=GOLD,lw=1.2 if on else 0.6))
        ax.text((a0+a1)/2,2.25,f'Gate {g}',color=GOLD2 if on else MUTE,fontproperties=SERIF_SB if on else SERIF,fontsize=22 if on else 16,ha='center')
    for i in range(7):
        x=15.125+i*0.9375
        ax.plot([x,x],[0.9,2.0 if i in(0,6) else 1.5],color=GOLD,lw=0.7,alpha=0.8)
    for i in range(6):
        ax.text(15.125+i*0.9375+0.469,1.2,f'L{i+1}',color=IVORY if i<5 else GOLD2,fontproperties=SANSM,fontsize=11,ha='center')
    ex=R['positions']['Sun']['lon']+180-360; ex=ex%360
    ax.plot([ex],[0.9],marker='v',ms=14,color=GOLD2,zorder=8); ax.text(ex,0.45,f"his Earth (opposite the Sun)\n20°20′02″ Aries  ·  {R['gate51_earth_into_gate']:.3f}° into the gate  ·  line 6",color=GOLD2,fontproperties=SANSM,fontsize=10.5,ha='center',va='top')
    for lab,x in (('15°',15),('20°',20),('25°',25)):
        ax.text(x,2.95,lab+' Aries',color=MUTE,fontproperties=SANSL,fontsize=8.5,ha='center')
    # hexagram 51 drawing
    hx=fig.add_axes([0.05,0.12,0.16,0.34]); hx.set_xlim(0,1); hx.set_ylim(0,1); hx.axis('off')
    for i in range(6):
        y=0.12+i*0.14
        if i in (0,1,2,3,4,5):
            pass
    # Zhen = yang at bottom, two yin above: lines bottom->top for each trigram: yang, yin, yin
    lines=[1,0,0,1,0,0]
    for i,v in enumerate(lines):
        y=0.12+i*0.14
        if v: hx.add_patch(Rectangle((0.1,y),0.8,0.07,fc=GOLD2,ec='none'))
        else:
            hx.add_patch(Rectangle((0.1,y),0.34,0.07,fc=GOLD2,ec='none')); hx.add_patch(Rectangle((0.56,y),0.34,0.07,fc=GOLD2,ec='none'))
    hx.add_patch(Rectangle((0.1,0.12+5*0.14),0.8,0.07,fc='none',ec=ROSE,lw=1.4))
    hx.text(0.5,0.98,'Hexagram 51 · Zhen (Thunder)',color='#f4efe3',fontproperties=SERIF,fontsize=17,ha='center')
    hx.text(0.5,0.02,'line 6 (outlined)',color=ROSE,fontproperties=SANSL,fontsize=9.5,ha='center')
    # grid
    gx=fig.add_axes([0.25,0.10,0.40,0.38]); gx.set_xlim(0,9); gx.set_ylim(0,9); gx.axis('off')
    mine=set(R['hd_gates']); zh=set(R['zhen_hexagrams_all'])
    for r_i,lw in enumerate(COLS):
        gx.text(-0.1,7.5-r_i,TRI[lw],fontproperties=GLY,fontsize=15,color=GOLD2 if lw=='Zhen' else MUTE,ha='right',va='center')
        for c_i,up in enumerate(COLS):
            hexn=LOWER[lw][c_i]; x=c_i+0.5; y=8-r_i-0.5
            z=hexn in zh; m=hexn in mine
            gx.add_patch(Rectangle((c_i+0.05,8-r_i-0.95),0.9,0.9,fc=(GOLD if z else INDIGO),alpha=0.28 if z else 0.7,ec=(GOLD2 if m else LINE),lw=1.8 if m else 0.5))
            gx.text(x,y,str(hexn),fontproperties=SANSM if m else SANSL,fontsize=11 if m else 10,color='#f4efe3' if m else MUTE,ha='center',va='center')
    for c_i,up in enumerate(COLS):
        gx.text(c_i+0.5,8.25,TRI[up],fontproperties=GLY,fontsize=15,color=GOLD2 if up=='Zhen' else MUTE,ha='center',va='center')
    gx.text(4.5,8.85,'upper trigram →',color=MUTE,fontproperties=SANSL,fontsize=9,ha='center'); gx.text(-0.9,4.0,'lower trigram ↓',color=MUTE,fontproperties=SANSL,fontsize=9,rotation=90,ha='center',va='center')
    # right text
    tx=0.70; y=0.46
    z_mine=R['hd_zhen_gates']
    bg.text(tx,y,'Seven of his 20 gates\ncontain Thunder',fontproperties=SERIF_SB,fontsize=17,color='#f4efe3',va='top'); y-=0.075
    txt=("Gold cells: the 15 hexagrams with Thunder as a trigram.\n"
         "Outlined: his 20 active gates.\n\n"
         "Gates holding Thunder:\n"
         "51 Earth (line 6) · 3 Saturn · 25 Design Moon\n"
         "27 Design Saturn · 34 Design Pluto\n"
         "55 both Nodes · 62 Design Sun\n\n"
         "15 of the 64 hexagrams contain Thunder, so most\n"
         "charts carry several; seven is on the high side\n"
         "of ordinary, not a rarity.\n\n"
         "Only 51 is Thunder doubled, and it is paired\n"
         "with 25 in the defined channel 25–51,\n"
         "the Channel of Initiation.")
    bg.text(tx,y,txt,fontproperties=SANS,fontsize=9.6,color=IVORY,va='top',linespacing=1.55)
    fig.savefig(OUT+'plate4_gate51.png',dpi=DPI,facecolor=BG); plt.close(fig)

# ---------------- Plate 5: Etruscan sky ----------------
def plate5():
    fig,bg=canvas('The Sixteen Houses of the Sky','Etruscan · Pliny, Natural History 2.143',5,seed=55)
    ax=fig.add_axes([0.04,0.09,0.62,0.74],projection='polar'); ax.set_facecolor('none')
    ax.set_theta_zero_location('N'); ax.set_theta_direction(-1)
    ax.set_ylim(0,125); ax.set_yticks([]); ax.set_xticks([]); ax.spines['polar'].set_visible(False)
    # sectors: left-hand = the eight starting from the east (regions 5-12), observer facing south (Loeb note)
    for i in range(16):
        a0=math.radians(i*22.5); 
        ax.bar(a0+math.radians(11.25),125,width=math.radians(22.5),bottom=0,color=(GOLD if 4<=i<=11 else ('#7a2f3a' if i>=12 else INDIGO)),alpha=0.10 if 4<=i<=11 else (0.28 if i>=12 else 0.35),edgecolor=LINE,lw=0.8)
        ax.text(a0+math.radians(11.25),118,str(i+1),color=GOLD2 if 4<=i<=11 else MUTE,fontproperties=SANSM,fontsize=13,ha='center',va='center')
    th=np.linspace(0,2*np.pi,400); ax.plot(th,[90]*400,color=GOLD,lw=1.0,alpha=0.8)
    for lab,az in (('N',0),('E',90),('S',180),('W',270)):
        ax.text(math.radians(az),104,lab,color=GOLD,fontproperties=SERIF_SB,fontsize=20,ha='center',va='center')
    ax.text(math.radians(45),70,'region 2 holds the nine\nlightning gods (Martianus Capella)',color=MUTE,fontproperties=ITAL,fontsize=9,ha='center',rotation=-45) if False else None
    for n,v in HZ.items():
        az=v['az']; alt=v['alt']; r=90-alt
        big=n=='Jupiter'
        ax.text(math.radians(az),min(r,112),GL[n],fontproperties=GLY,fontsize=30 if big else 17,color=GOLD2 if big else IVORY,ha='center',va='center',zorder=9,alpha=1 if alt>0 or big else 0.65)
    # sunrise az marker
    ax.plot([math.radians(R['sunrise_az_deg'])]*2,[0,90],color=GOLD,lw=0.6,ls=(0,(2,4)),alpha=0.5)
    # right panel
    tx=0.69; y=0.80
    bg.text(tx,y,'Region by region',fontproperties=SERIF_SB,fontsize=19,color='#f4efe3'); y-=0.04
    rows=[]
    byreg={}
    for n,v in HZ.items(): byreg.setdefault(R['etruscan_regions'][n]['region'],[]).append((n,v['az'],v['alt']))
    for reg in sorted(byreg):
        for n,az,alt in byreg[reg]:
            rows.append((reg,n,az,alt))
    for reg,n,az,alt in rows:
        side='left (favourable)' if 5<=reg<=12 else ('right, W to N (most formidable)' if reg>=13 else 'right')
        col=GOLD2 if n=='Jupiter' else IVORY
        bg.text(tx,y,f"{n:<8}",fontproperties=SANSM,fontsize=10.5,color=col)
        bg.text(tx+0.075,y,f"az {az:5.1f}°  region {reg:>2}  {side}",fontproperties=SANS,fontsize=10,color=col)
        y-=0.03
    y-=0.01
    note=("Pliny: the eight regions starting from the east (5 to 12, the southern half, observer facing south)\n"
          "are the left-hand, favourable ones; the most formidable lie between west and north (13 to 16,\n"
          "shaded red). The sky is read for where lightning comes from and returns to — not for a birth\n"
          "chart, so this only shows where each body stood in the Etruscan frame. Outside the ring = below\n"
          "the horizon: Mars, the Moon, Saturn and, by 0.96°, Jupiter.")
    bg.text(tx,y,note,fontproperties=ITAL,fontsize=10,color=MUTE,va='top',linespacing=1.5)
    fig.savefig(OUT+'plate5_etruscan_sky.png',dpi=DPI,facecolor=BG); plt.close(fig)

# ---------------- Plate 2: tiers ----------------
def plate2():
    fig,bg=canvas('Lightning Across the Schools','Ranked by what each school’s own texts say',2,seed=22)
    tiers=[
     ('I','The placement itself is thunder',GOLD2,[('Human Design · I Ching','Earth in Gate 51, Zhen (Thunder over Thunder), line 6; channel 25–51 defined')]),
     ('II','A storm or lightning figure holds a chart point — traditions argue',GOLD,[('Vedic','Ascendant & Jupiter in Purva Bhadrapada (Aja Ekapad, read by some as lightning); Sun in Chitra (Tvashtar, maker of the vajra)'),('Hebrew','Baraqiel (angel of lightning) over Jupiter in one source; Barchiel over Scorpio and, in one printing, Pisces; Psalm 29 this year'),('Theosophical','Uranus on a degree pictured as “a great rock split by lightning” (La Volasfera, one book)')]),
     ('III','Linked by name or by date — the doctrine does not say thunder',TEAL,[('Hellenistic · Roman','Jupiter is Zeus/Tonans by name; Ptolemy’s thunder signs fall on Mars (Virgo) and Mercury (Scorpio)'),('Etruscan','Jupiter in the left-hand sky, region 5; readings only apply when thunder is heard'),('Mesoamerican','8 Ollin: Tlaloc is lord of the day; the 819-count is K’awiil’s, read only as a quarter')]),
     ('IV','Generic, or one method among several',ROSE,[('Tarot · Golden Dawn · Thelema','Mars (in Virgo) is the Tower’s planet'),('Tibetan','Thunder parkha in 1 of 3 counting methods'),('Uranian','Zeus and Vulkanus carry thunder only in name'),('Psychological','Uranus opposite the Moon; lightning is a modern image of Uranus')]),
     ('V','Checked — no tie found',MUTE,[('Chinese','Ming-gua is Kun; no “thunderbolt-fire” pillar; Heluo hexagram not reproducible'),('Sabian (Jones)','No storm symbol on any body; Saturn sits 3′ short of one'),('Ifá','Day-alignment depends on convention; not claimed')]),
    ]
    y=0.815; h=[0.092,0.150,0.150,0.180,0.150]
    for (num,title,col,items),hh in zip(tiers,h):
        top=y; 
        bg.add_patch(FancyBboxPatch((0.05,top-hh+0.012),0.90,hh-0.012,boxstyle='round,pad=0.002,rounding_size=0.006',fc=INDIGO,ec=col,lw=0.9,alpha=0.55))
        bg.text(0.07,top-0.032,num,fontproperties=SERIF_SB,fontsize=30,color=col,va='center')
        bg.text(0.11,top-0.030,title,fontproperties=SERIF,fontsize=16.5,color='#f4efe3',va='center')
        yy=top-0.060
        for nm,desc in items:
            bg.text(0.115,yy,nm,fontproperties=SANSM,fontsize=10.5,color=col,va='center')
            bg.text(0.27,yy,desc,fontproperties=SANS,fontsize=10,color=IVORY,va='center')
            yy-=0.029
        y-=hh
    bg.text(0.05,0.072,"One fact, many windows: the Vedic, Hebrew, Etruscan and Hellenistic ties all lean on one geometry — Jupiter within a degree of the Ascendant — so they are not independent confirmations.",fontproperties=ITAL,fontsize=10.5,color=MUTE)
    fig.savefig(OUT+'plate2_ranking.png',dpi=DPI,facecolor=BG); plt.close(fig)

# ---------------- Plate 6: labelled symbolic body ----------------
def plate6():
    fig,bg=canvas('The Foot of Thunder','Three schools, one symbolic limb',6,seed=66)
    ax=fig.add_axes([0.30,0.09,0.40,0.74]); ax.set_xlim(-1,1); ax.set_ylim(-0.4,2.4); ax.axis('off'); ax.set_aspect('equal')
    G=GOLD; 
    def limb(x0,y0,x1,y1,w): ax.plot([x0,x1],[y0,y1],color=IVORY,lw=w,alpha=0.30,solid_capstyle='round')
    ax.add_patch(Circle((0,2.15),0.13,fc='none',ec=IVORY,lw=1.2,alpha=0.7))        # head, faceless
    limb(0,2.0,0,1.25,34); limb(-0.1,1.95,-0.5,1.45,16); limb(0.1,1.95,0.5,1.45,16); limb(-0.5,1.45,-0.62,0.95,12); limb(0.5,1.45,0.62,0.95,12)
    limb(-0.12,1.2,-0.16,0.35,26); limb(0.12,1.2,0.16,0.35,26)
    # feet
    for sx in (-1,1):
        ax.add_patch(Polygon([[sx*0.16-0.1,0.32],[sx*0.16+0.1,0.32],[sx*0.16+sx*0.26,0.10],[sx*0.16-0.1,0.10]],fc=GOLD,alpha=0.55,ec=GOLD2,lw=1.2))
    # bolt on feet
    ax.plot([0.02,-0.07,0.05,-0.04],[0.78,0.52,0.46,0.14],color=GOLD2,lw=2.6)
    def lab(x,y,tx,ty,head,body,col=IVORY,ha='left'):
        ax.annotate('',xy=(x,y),xytext=(tx,ty),arrowprops=dict(arrowstyle='-',color=GOLD,lw=0.7,alpha=0.7))
        ax.text(tx+(0.04 if ha=='left' else -0.04),ty+0.03,head,fontproperties=SANSM,fontsize=10.5,color=GOLD2,ha=ha,va='bottom')
        ax.text(tx+(0.04 if ha=='left' else -0.04),ty+0.0,body,fontproperties=SANS,fontsize=9.3,color=col,ha=ha,va='top',linespacing=1.4)
    lab(0.0,2.15,0.55,2.30,'HEAD','Aries (Manilius) · Qian (Shuo Gua IX)')
    lab(0.0,1.7,0.80,1.85,'BELLY','Virgo (Manilius) · Kun (Shuo Gua IX)\nhis Mars, 3°53′ Virgo')
    lab(0.30,0.18,0.72,0.02,'FEET — WESTERN','Pisces claims the feet (Manilius 2.465);\nMeena = feet (Vedic Kalapurusha).\nhis Ascendant 20°38′ and Jupiter 19°42′\nboth sit in Pisces')
    lab(-0.30,0.18,-0.72,0.02,'FEET — I CHING','Zhen, Thunder, “suggests the idea\nof the feet” (Shuo Gua ch. IX, Legge).\nhis Earth is in Gate 51, Zhen doubled',ha='right')
    lab(-0.26,1.2,-0.85,1.55,'ONE FOOT — VEDIC','Aja Ekapad, “the one-footed goat”,\nPurva Bhadrapada’s deity; Macdonell\nconjectures lightning, Roth a storm genius.\nhis Ascendant and Jupiter are there',ha='right')
    bg.text(0.05,0.085,"A symbolic map, not an anatomy: it shows where three unrelated symbol systems happen to put thunder, and where his chart's Jupiter and Ascendant fall. No health meaning is drawn.",fontproperties=ITAL,fontsize=10.5,color=MUTE)
    fig.savefig(OUT+'plate6_foot_of_thunder.png',dpi=DPI,facecolor=BG); plt.close(fig)

for f in (plate1,plate2,plate3,plate4,plate5,plate6):
    f(); print('done',f.__name__)
