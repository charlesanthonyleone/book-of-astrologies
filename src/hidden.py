"""Hidden Architecture page: plates, prose, verified ledger."""
import os, re, json, shutil, html
import markdown
from PIL import Image
MEAN={'MC = Venus/Mars': 'Desire and beauty are wired straight into your public aim. Turn chemistry into a structure or product.', 'Moon – Asellus Borealis': 'A star of patronage and courage on your heart: people back you, and you lead from the front.', 'Moon – MC golden angle': 'Instinct steers career by the growth-without-crowding pattern: each new venture finds open space.', 'Draconic ASC – natal Sun': 'Soul intention and outer identity line up almost exactly. Who you mean to be is who you are.', 'Moon = Jupiter/MC': 'Following your feelings is where your luck and success show up.', 'ASC = Mercury/Uranus': 'You meet the world as a fast systems thinker who reorganises the room.', 'Neptune – ASC septile': 'A compulsion to imagine worlds and live inside the vision.', 'Jupiter = Saturn/Uranus': 'Your luck comes from bridging the old order and the new; breaks arrive through tension.', 'Sun – 64th-navamsha segment (short of)': 'By strict segments the Sun stands at the threshold of the Khara navamsha, not inside it.', 'Moon – Praesepe (M44 centre)': 'The Beehive: you thrive coordinating a swarm, so pick the hive well (gains and losses come through others).', '22 Aug 1998 eclipse – mean node': 'Your prenatal theme: leadership redefined, from Leo presence to Virgo usefulness.', 'Venus – ASC triseptile': 'Beauty and desire bound to your persona in the seventh harmonic: the world-builder.', 'Sun = Mars/Pluto': 'Total commitment once you decide. Pick fights worth the intensity, and plan recovery.', 'Moon – Jupiter golden angle': 'Your heart and your chart ruler are linked by the growth angle: generosity grows your circle.', 'Helio Mars – natal Moon': 'Seen from the Sun, drive stands on the heart: when you care, you move.', 'Sun – 64th-navamsha point': 'Identity mirrors the self across the 8th house: tested by shared money and crisis, renewed each time.', 'Moon = ASC/MC': 'You lead by feel; your reads on people steer both persona and career.', 'Venus parallel Jupiter': 'A hidden alliance between the two benefics: your private Venus world is backed by your public Jupiter self.', 'Mercury – ASC golden angle': 'A penetrating mind is spaced to feed your persona without crowding it.', 'Venus – Neptune biseptile': 'Aesthetics fused with an ideal: enchantment that needs Saturn to make it real.', 'Lot of Exaltation opp. Jupiter': 'Classical testimony to rising: your rank is conferred by partners, clients and audiences.', 'MC – Shaula': 'An armed public edge (Mercury and Mars): reputation through tackling hard subjects. Choose targets.', 'Draconic Neptune – mean node': 'An idealistic sense of mission around leadership; keep it grounded.', 'True node – Regulus': 'Growth toward leadership earned through service. Rise by refusing revenge.', 'Saturn contraparallel Pluto': 'Building to last against tearing down to rebuild: the stamina to rebuild a system from its foundations.', '26 Feb 1998 eclipse – draconic Moon': 'A Pisces gestation theme of faith and imagination; background, not a lock.', 'Draconic Neptune – Regulus': 'Mythic leadership ideals near the royal star, not on it.', 'Draconic Jupiter – natal Sun': 'Faith and expansion support your identity; secondary.', '22 Aug 1998 eclipse – Regulus': 'Near, not on, the royal star; the node contact carries the meaning.'}
PL='/workspace/book_of_astrologies/deep/hidden/'
PLATES=[('golden_angle_lock','I','The Golden-Angle Lock'),('draconic_soul_lock','II','The Draconic Soul-Lock'),('prenatal_eclipses_1998','III','The 1998 Eclipse Spine'),
 ('septile_triangle','IV','The Closed Septile Triangle'),('declination_3d_parallels','V','Hidden Contacts in Declination'),('inverted_gates_midpoints','VI','The Inverted Gates & the Midpoint Dial'),
 ('navamsha64_exaltation_mirror','VII','The 64th Navamsha & the Lot of Exaltation'),('heliocentric_stars','VIII','The Heliocentric Shift & the Royal Stars')]
def convert(OUT):
    os.makedirs(OUT+'img/hidden',exist_ok=True)
    for n,_,_ in PLATES:
        src=PL+n+'.png'; im=Image.open(src).convert('RGB')
        im.save(OUT+f'img/full/hidden__{n}.webp','WEBP',quality=88,method=6)          # 2400 for the lightbox
        a=im.copy(); a.thumbnail((1400,1400),Image.LANCZOS); a.save(OUT+f'img/hidden/{n}-1400.webp','WEBP',quality=86,method=6)
        t=im.copy(); t.thumbnail((640,640),Image.LANCZOS); t.save(OUT+f'img/hidden/{n}-640.webp','WEBP',quality=80,method=6)
    for f in ['hidden_architecture_verified.json','verify_hidden_architecture.py','swetest_crosscheck.txt']:
        shutil.copy(PL+f,OUT+'data/'+f)
def ledger(OUT):
    d=json.load(open(PL+'hidden_architecture_verified.json')); c=d['checks']
    def am(o): m=o*60; return f"{m:.1f}′" if m<10 else (f"{round(m)}′" if m<60 else f"{o:.2f}°")
    R=[('Midpoint','MC = Venus/Mars',c['midpoints']['MC = Venus/Mars']['orb_90dial'],'holds'),
       ('Stars','Moon – Asellus Borealis',c['stars']['Moon-AsellusBorealis'],'holds'),
       ('Harmonic','Moon – MC golden angle',c['golden_angle']['Moon-MC']['orb'],'holds'),
       ('Draconic','Draconic ASC – natal Sun',c['draconic']['true']['DrASC-NatalSun'],'corrected'),
       ('Midpoint','Moon = Jupiter/MC',c['midpoints']['Moon = Jupiter/MC']['orb_90dial'],'holds'),
       ('Midpoint','ASC = Mercury/Uranus',c['midpoints']['ASC = Mercury/Uranus']['orb_90dial'],'holds'),
       ('Harmonic','Neptune – ASC septile',c['septile']['Neptune-ASC (septile)']['orb'],'holds'),
       ('Midpoint','Jupiter = Saturn/Uranus',c['midpoints']['Jupiter = Saturn/Uranus']['orb_90dial'],'holds'),
       ('Navamsha','Sun – 64th-navamsha segment (short of)',c['navamsha64']['sun_short_of_64th_segment_deg'],'nuanced'),
       ('Stars','Moon – Praesepe (M44 centre)',c['stars']['Moon-Praesepe'],'holds'),
       ('Eclipse','22 Aug 1998 eclipse – mean node',c['eclipse_hits']['AugEcl-MeanNode'],'holds'),
       ('Harmonic','Venus – ASC triseptile',c['septile']['Venus-ASC (triseptile)']['orb'],'holds'),
       ('Midpoint','Sun = Mars/Pluto',c['midpoints']['Sun = Mars/Pluto']['orb_90dial'],'holds'),
       ('Harmonic','Moon – Jupiter golden angle',c['golden_angle']['Moon-Jupiter']['orb'],'holds'),
       ('Heliocentric','Helio Mars – natal Moon',c['helio']['HelioMars-Moon'],'holds'),
       ('Navamsha','Sun – 64th-navamsha point',c['navamsha64']['orb_point'],'holds'),
       ('Midpoint','Moon = ASC/MC',c['midpoints']['Moon = ASC/MC']['orb_90dial'],'holds'),
       ('Declination','Venus parallel Jupiter',c['declination']['Venus||Jupiter'],'corrected'),
       ('Harmonic','Mercury – ASC golden angle',c['golden_angle']['Mercury-ASC']['orb'],'holds'),
       ('Harmonic','Venus – Neptune biseptile',c['septile']['Venus-Neptune (biseptile)']['orb'],'holds'),
       ('Lot','Lot of Exaltation opp. Jupiter',c['lot_exaltation']['opp_Jupiter_orb'],'holds'),
       ('Stars','MC – Shaula',c['stars']['MC-Shaula'],'holds'),
       ('Draconic','Draconic Neptune – mean node',c['draconic']['true']['DrNeptune-MeanNode'],'nuanced'),
       ('Stars','True node – Regulus',c['stars']['TrueNode-Regulus'],'corrected'),
       ('Declination','Saturn contraparallel Pluto',c['declination']['Saturn contra Pluto'],'holds'),
       ('Eclipse','26 Feb 1998 eclipse – draconic Moon',c['draconic']['true']['DrMoon-FebEclipse'],'corrected'),
       ('Draconic','Draconic Neptune – Regulus',c['draconic']['true']['DrNeptune-Regulus'],'corrected'),
       ('Draconic','Draconic Jupiter – natal Sun',c['draconic']['true']['DrJupiter-NatalSun'],'corrected'),
       ('Eclipse','22 Aug 1998 eclipse – Regulus',c['eclipse_hits']['AugEcl-Regulus'],'corrected')]
    R.sort(key=lambda r:r[2])
    rows=''.join(f'<tr data-s="{s}"><td>{html.escape(k)}</td><td>{html.escape(n)}</td><td data-v="{o:.5f}" class="num">{am(o)}</td><td><span class="st st-{s}">{s}</span></td><td class="mean">{html.escape(MEAN[n])}</td></tr>' for k,n,o,s in R)
    return f'''<section class="sec ha-ledger" aria-labelledby="ledger"><h2 id="ledger">The verified ledger</h2>
<p>Every contact on this page, ranked by orb, with its meaning. Click a column to sort; filter by status.</p>
<div class="chips" role="group" aria-label="Filter by status"><button class="chip on" data-f="all">All <b>{len(R)}</b></button><button class="chip" data-f="holds">Holds <b>{sum(r[3]=="holds" for r in R)}</b></button><button class="chip" data-f="corrected">Corrected <b>{sum(r[3]=="corrected" for r in R)}</b></button><button class="chip" data-f="nuanced">Nuanced <b>{sum(r[3]=="nuanced" for r in R)}</b></button></div>
<div class="table-wrap"><table class="sortable" id="ledger-t"><thead><tr><th data-k="0">Kind</th><th data-k="1">Contact</th><th data-k="2" class="sorted">Orb</th><th data-k="3">Status</th><th data-k="4">What it means</th></tr></thead><tbody>{rows}</tbody></table></div></section>'''
JS='''<script>
(()=>{const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const L=JSON.parse($('#plates').textContent);
document.addEventListener('click',e=>{const b=e.target.closest('[data-plate]');if(b&&window.BOA_open){e.preventDefault();BOA_open(L,+b.dataset.plate)}});
const t=$('#ledger-t');if(t){let dir=1,k=2;const tb=$('tbody',t);
$$('th',t).forEach(th=>th.addEventListener('click',()=>{const n=+th.dataset.k;dir=n===k?-dir:1;k=n;$$('th',t).forEach(x=>x.classList.toggle('sorted',x===th));
const rs=$$('tr',tb);rs.sort((a,b)=>{const A=a.children[n],B=b.children[n];const va=A.dataset.v!==undefined?+A.dataset.v:A.textContent,vb=B.dataset.v!==undefined?+B.dataset.v:B.textContent;return (va>vb?1:va<vb?-1:0)*dir});rs.forEach(r=>tb.appendChild(r))}));
$$('.chip').forEach(c=>c.addEventListener('click',()=>{$$('.chip').forEach(x=>x.classList.toggle('on',x===c));const f=c.dataset.f;$$('tr',tb).forEach(r=>r.hidden=!(f==='all'||r.dataset.s===f))}))}
const hs=$$('.prose h2[id]'),as=$$('.ha-nav a');let cur=null;const spy=()=>{let h=null;for(const x of hs){if(x.getBoundingClientRect().top<innerHeight*.4)h=x;else break}if(h===cur)return;cur=h;as.forEach(a=>{const on=h&&a.getAttribute('href')==='#'+h.id;a.classList.toggle('act',on);if(on)a.scrollIntoView({block:'nearest',inline:'center',behavior:'smooth'})})};
addEventListener('scroll',()=>requestAnimationFrame(spy),{passive:true});spy();})();
</script>'''
def build(page,labelize,calloutize,OUT):
    convert(OUT)
    md=open('src/hidden_architecture.md').read()
    md=re.sub(r'^# .*\n','',md,count=1)
    intro_m=re.match(r'\s*\*(.+?)\*\s*\n',md); intro=intro_m.group(1); md=md[intro_m.end():]
    idx={n:i for i,(n,_,_) in enumerate(PLATES)}
    def fig(m):
        cap,p=m.group(1),m.group(2); n=os.path.splitext(os.path.basename(p))[0]; i=idx[n]; num=PLATES[i][1]
        return (f'\n<figure class="plate reveal"><button data-plate="{i}" aria-label="Enlarge plate {num}: {html.escape(cap)}">'
                f'<img src="img/hidden/{n}-1400.webp" srcset="img/hidden/{n}-640.webp 640w, img/hidden/{n}-1400.webp 1400w, img/full/hidden__{n}.webp 2400w" sizes="(max-width: 900px) 100vw, 1000px" width="2400" height="1650" alt="Plate {num}: {html.escape(cap)}" loading="lazy" decoding="async"></button>'
                f'<figcaption><span>Plate {num}</span>{html.escape(cap)}</figcaption></figure>\n')
    md=re.sub(r'!\[([^\]]*)\]\((deep/hidden/[^)]+\.png)\)',fig,md)
    body=markdown.markdown(md,extensions=['tables','sane_lists'])
    body=re.sub(r'<p>\s*(<figure.*?</figure>)\s*</p>',r'\1',body,flags=re.S)
    body=body.replace('<table>','<div class="table-wrap"><table>').replace('</table>','</table></div>')
    body=calloutize(labelize(body))
    def slug(t): return re.sub(r'[^a-z0-9]+','-',re.sub('<[^>]+>','',t).lower()).strip('-')[:48]
    heads=[]
    def h2(m):
        t=m.group(1); s=slug(t); heads.append((s,re.sub('<[^>]+>','',t))); return f'<h2 id="{s}" class="reveal">{t}</h2>'
    body=re.sub(r'<h2>(.*?)</h2>',h2,body)
    body=re.sub(r'<h3>(.*?)</h3>',lambda m:f'<h3 id="{slug(m.group(1))}">{m.group(1)}</h3>',body)
    led=ledger(OUT)
    body=body.replace('<h2 id="reproduce"',led+'<h2 id="reproduce"')
    heads.insert(len(heads)-1,('ledger','The verified ledger'))
    nav=''.join(f'<a href="#{s}">{html.escape(re.sub(r"^[IV]+\. ","",t))}</a>' for s,t in heads)
    strip=''.join(f'<li><button data-plate="{i}" aria-label="Open plate {num}"><img src="img/hidden/{n}-640.webp" alt="" loading="lazy" decoding="async"><span>{num}</span></button></li>' for i,(n,num,t) in enumerate(PLATES))
    data=json.dumps([{'f':f'hidden__{n}.webp','cap':f'Plate {num} · {t}'} for n,num,t in PLATES],ensure_ascii=False)
    hero=(f'<header class="ch-hero ha-hero"><div class="ch-hero-bg" style="background-image:url(img/full/hidden__golden_angle_lock.webp)"></div>'
          f'<div class="ch-hero-in wrap"><p class="eyebrow">Book of Astrologies · Supplement</p><h1>Hidden Architecture</h1><p class="ch-title">{html.escape(intro)}</p>'
          f'<p class="ch-meta"><span>8 plates</span><span>·</span><span>Math, doctrine &amp; meaning</span><span>·</span><span>29 contacts verified</span><span>·</span><span>Skyfield + Swiss Ephemeris</span></p></div></header>')
    out=(hero+f'<nav class="ha-nav" aria-label="On this page"><div class="wrap">{nav}</div></nav>'
         f'<section class="wrap ha-strip" aria-label="Plates"><ol>{strip}</ol></section>'
         f'<div class="wrap ha-body"><article class="prose">{body}</article></div>'
         f'<script type="application/json" id="plates">{data}</script>'+JS)
    open(OUT+'hidden-architecture.html','w').write(page('Hidden Architecture · Book of Astrologies',out,0,'hidden','Eight verified plates of the hidden structure in the nativity of Charles Leone: golden-angle lock, draconic overlay, the 1998 eclipses, septile triangle, declination, midpoints, the 64th navamsha and the royal stars.'))
