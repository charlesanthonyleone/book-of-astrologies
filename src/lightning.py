"""Lightning supplement page: chapter 30 as a page with six data plates and three restrained artworks."""
import os, re, json, shutil, html
import markdown
from PIL import Image
import hidden
PL='/workspace/book_of_astrologies/deep/lightning/'
# (file stem, extension, label, short title, kind)
ITEMS=[('plate1_horizon','png','Plate I','The Eastern Horizon','plate'),
       ('plate2_ranking','png','Plate II','Lightning Across the Schools','plate'),
       ('plate3_moon_aselli','png','Plate III','The Moon on the Manger','plate'),
       ('plate4_gate51','png','Plate IV','Gate 51, Thunder Twice','plate'),
       ('plate5_etruscan_sky','png','Plate V','The Sixteen Houses of the Sky','plate'),
       ('plate6_foot_of_thunder','png','Plate VI','The Foot of Thunder','plate'),
       ('art1_zhen_woodblock','jpg','Artwork I','Zhen, the Arousing (woodblock)','art'),
       ('art2_aja_ekapad_pahari','jpg','Artwork II','Aja Ekapad (Pahari)','art'),
       ('art3_baraqiel_manuscript','jpg','Artwork III','Baraqiel (manuscript)','art')]
DATA=['compute.py','plates.py','lightning_verified.json']
def convert(OUT):
    os.makedirs(OUT+'img/lightning',exist_ok=True); os.makedirs(OUT+'img/full',exist_ok=True)
    for n,ext,_,_,_ in ITEMS:
        im=Image.open(PL+n+'.'+ext).convert('RGB')
        im.save(OUT+f'img/full/lightning__{n}.webp','WEBP',quality=88,method=6)
        a=im.copy(); a.thumbnail((1400,1400),Image.LANCZOS); a.save(OUT+f'img/lightning/{n}-1400.webp','WEBP',quality=86,method=6)
        t=im.copy(); t.thumbnail((640,640),Image.LANCZOS); t.save(OUT+f'img/lightning/{n}-640.webp','WEBP',quality=80,method=6)
    os.makedirs(OUT+'data',exist_ok=True)
    for f in DATA: shutil.copy(PL+f,OUT+'data/lightning_'+f if f!='lightning_verified.json' else OUT+'data/'+f)
def build(page,labelize,calloutize,OUT):
    convert(OUT)
    md=open('/workspace/book_of_astrologies/ch/30.md').read()
    md=re.sub(r'^# .*\n','',md,count=1)
    idx={n:i for i,(n,_,_,_,_) in enumerate(ITEMS)}
    dims={n:Image.open(PL+n+'.'+e).size for n,e,_,_,_ in ITEMS}
    def fig(m):
        cap,p=m.group(1),m.group(2); n=os.path.splitext(os.path.basename(p))[0]; i=idx[n]; _,_,num,short,kind=ITEMS[i]; w,h=dims[n]
        return (f'\n<figure class="plate reveal"><button data-plate="{i}" aria-label="Enlarge {num}: {html.escape(short)}">'
                f'<img src="img/lightning/{n}-1400.webp" srcset="img/lightning/{n}-640.webp 640w, img/lightning/{n}-1400.webp 1400w, img/full/lightning__{n}.webp {w}w" sizes="(max-width: 900px) 100vw, 1000px" width="{w}" height="{h}" alt="{num}: {html.escape(cap)}" loading="lazy" decoding="async"></button>'
                f'<figcaption><span>{num}</span>{html.escape(short)}</figcaption></figure>\n')
    md=re.sub(r'!\[([^\]]*)\]\(((?:/workspace/book_of_astrologies/)?deep/lightning/[^)]+\.(?:png|jpg))\)',fig,md)
    body=markdown.markdown(md,extensions=['tables','sane_lists'])
    body=re.sub(r'<p>\s*(<figure.*?</figure>)\s*</p>',r'\1',body,flags=re.S)
    body=body.replace('<table>','<div class="table-wrap"><table>').replace('</table>','</table></div>')
    body=calloutize(labelize(body))
    def slug(t): return re.sub(r'[^a-z0-9]+','-',re.sub('<[^>]+>','',t).lower()).strip('-')[:48]
    heads=[]
    def h2(m):
        t=m.group(1); s=slug(t); heads.append((s,re.sub('<[^>]+>','',t))); return f'<h2 id="{s}" class="reveal">{t}</h2>'
    body=re.sub(r'<h2>(.*?)</h2>',h2,body)
    def short(t):
        t=re.sub(r"^\d+\. ","",t); t=re.sub(r"^Tier (I|II|III|IV|V)\. ","",t); return t.split(':')[0]
    nav=''.join(f'<a href="#{s}">{html.escape(short(t))}</a>' for s,t in heads)
    strip=''.join(f'<li><button data-plate="{i}" aria-label="Open {num}"><img src="img/lightning/{n}-640.webp" alt="" loading="lazy" decoding="async"><span>{num.replace("Plate ","").replace("Artwork ","A")}</span></button></li>' for i,(n,e,num,t,k) in enumerate(ITEMS))
    data=json.dumps([{'f':f'lightning__{n}.webp','cap':f'{num} · {t}'} for n,e,num,t,k in ITEMS],ensure_ascii=False)
    intro="Lightning in one chart, school by school: what each tradition's own texts say, the calculation behind it, and how much it weighs. Strongest tie first; the lightest, and what was cut, in plain view."
    hero=(f'<header class="ch-hero ha-hero"><div class="ch-hero-bg" style="background-image:url(img/full/lightning__plate1_horizon.webp)"></div>'
          f'<div class="ch-hero-in wrap"><p class="eyebrow">Book of Astrologies · Chapter 30 · Supplement</p><h1>Lightning in the Chart</h1><p class="ch-title">{html.escape(intro)}</p>'
          f'<p class="ch-meta"><span>6 plates</span><span>·</span><span>3 artworks</span><span>·</span><span>5 tiers</span><span>·</span><span>Skyfield + Swiss Ephemeris</span></p></div></header>')
    out=(hero+f'<nav class="ha-nav" aria-label="On this page"><div class="wrap">{nav}</div></nav>'
         f'<section class="wrap ha-strip hd-strip" aria-label="Plates and artworks"><ol>{strip}</ol></section>'
         f'<div class="wrap ha-body"><article class="prose">{body}</article></div>'
         f'<script type="application/json" id="plates">{data}</script>'+hidden.JS)
    open(OUT+'lightning.html','w').write(page('Lightning in the Chart · Book of Astrologies',out,0,'lightning','Lightning in the chart of Charles Leone across the schools: Human Design Gate 51, the Vedic Aja Ekapad nakshatra, Hebrew angelology, Theosophical degree symbols, Etruscan sky regions and more, each with its source, its calculation, its weight, and what was cut.'))
