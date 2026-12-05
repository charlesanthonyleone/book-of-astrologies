"""Human Design supplement page: the chapter (ch/29) as a page with four plates."""
import os, re, json, shutil, html
import markdown
from PIL import Image
import hidden
PL='/workspace/book_of_astrologies/deep/humandesign/'
PLATES=[('bodygraph_plate','I','The Bodygraph'),('gatewheel_plate','II','The Gate Wheel'),('phoenix_planning_plate','III','Planning to Sleeping Phoenix'),('gate20_2027_plate','IV','Gate 20 in 2027')]
DATA=['hd_compute.py','hd_analyze.py','hd_transits.py','hd_verified.json','hd_chart.json','hd_transits_2027.json','hd_transits_extra.json','hd_hanging.json']
def convert(OUT):
    os.makedirs(OUT+'img/humandesign',exist_ok=True)
    for n,_,_ in PLATES:
        im=Image.open(PL+n+'.png').convert('RGB')
        im.save(OUT+f'img/full/humandesign__{n}.webp','WEBP',quality=88,method=6)
        a=im.copy(); a.thumbnail((1400,1400),Image.LANCZOS); a.save(OUT+f'img/humandesign/{n}-1400.webp','WEBP',quality=86,method=6)
        t=im.copy(); t.thumbnail((640,640),Image.LANCZOS); t.save(OUT+f'img/humandesign/{n}-640.webp','WEBP',quality=80,method=6)
    for f in DATA: shutil.copy(PL+f,OUT+'data/'+f)
def build(page,labelize,calloutize,OUT):
    convert(OUT)
    md=open('/workspace/book_of_astrologies/ch/29.md').read()
    md=re.sub(r'^# .*\n','',md,count=1)
    idx={n:i for i,(n,_,_) in enumerate(PLATES)}
    def fig(m):
        cap,p=m.group(1),m.group(2); n=os.path.splitext(os.path.basename(p))[0]; i=idx[n]; num=PLATES[i][1]
        short=PLATES[i][2]
        return (f'\n<figure class="plate reveal"><button data-plate="{i}" aria-label="Enlarge plate {num}: {html.escape(short)}">'
                f'<img src="img/humandesign/{n}-1400.webp" srcset="img/humandesign/{n}-640.webp 640w, img/humandesign/{n}-1400.webp 1400w, img/full/humandesign__{n}.webp 2400w" sizes="(max-width: 900px) 100vw, 1000px" width="2400" height="1650" alt="Plate {num}: {html.escape(cap)}" loading="lazy" decoding="async"></button>'
                f'<figcaption><span>Plate {num}</span>{html.escape(short)}</figcaption></figure>\n')
    md=re.sub(r'!\[([^\]]*)\]\((deep/humandesign/[^)]+\.png)\)',fig,md)
    body=markdown.markdown(md,extensions=['tables','sane_lists'])
    body=re.sub(r'<p>\s*(<figure.*?</figure>)\s*</p>',r'\1',body,flags=re.S)
    body=body.replace('<table>','<div class="table-wrap"><table>').replace('</table>','</table></div>')
    body=calloutize(labelize(body))
    def slug(t): return re.sub(r'[^a-z0-9]+','-',re.sub('<[^>]+>','',t).lower()).strip('-')[:48]
    heads=[]
    def h2(m):
        t=m.group(1); s=slug(t); heads.append((s,re.sub('<[^>]+>','',t))); return f'<h2 id="{s}" class="reveal">{t}</h2>'
    body=re.sub(r'<h2>(.*?)</h2>',h2,body)
    nav=''.join(f'<a href="#{s}">{html.escape(re.sub(r"^\d+\. ","",t))}</a>' for s,t in heads)
    strip=''.join(f'<li><button data-plate="{i}" aria-label="Open plate {num}"><img src="img/humandesign/{n}-640.webp" alt="" loading="lazy" decoding="async"><span>{num}</span></button></li>' for i,(n,num,t) in enumerate(PLATES))
    data=json.dumps([{'f':f'humandesign__{n}.webp','cap':f'Plate {num} · {t}'} for n,num,t in PLATES],ensure_ascii=False)
    intro="The Rave chart of one nativity: Manifesting Generator, Emotional authority, Triple Split, Left Angle Cross of the Clarion, and the 2027 change from the Cross of Planning to the Cross of the Sleeping Phoenix."
    hero=(f'<header class="ch-hero ha-hero"><div class="ch-hero-bg" style="background-image:url(img/full/humandesign__gatewheel_plate.webp)"></div>'
          f'<div class="ch-hero-in wrap"><p class="eyebrow">Book of Astrologies · Chapter 29 · Modern synthesis (1987)</p><h1>Human Design</h1><p class="ch-title">{html.escape(intro)}</p>'
          f'<p class="ch-meta"><span>4 plates</span><span>·</span><span>26 activations verified</span><span>·</span><span>2027 transit dates</span><span>·</span><span>Skyfield + Swiss Ephemeris</span></p></div></header>')
    out=(hero+f'<nav class="ha-nav" aria-label="On this page"><div class="wrap">{nav}</div></nav>'
         f'<section class="wrap ha-strip hd-strip" aria-label="Plates"><ol>{strip}</ol></section>'
         f'<div class="wrap ha-body"><article class="prose">{body}</article></div>'
         f'<script type="application/json" id="plates">{data}</script>'+hidden.JS)
    open(OUT+'human-design.html','w').write(page('Human Design · Book of Astrologies',out,0,'humandesign','Human Design chart of Charles Leone: verified gates, channels, Type, Authority, Profile and Incarnation Cross, the 2027 change from the Cross of Planning to the Cross of the Sleeping Phoenix, and exact 2027 Gate 20 transit dates.'))
