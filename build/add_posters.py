# Regenerates poster pages (poster-<slug>.html) and the gallery block in minute.html from build/posters.json.
# Add a poster: put assets/posters/<slug>.jpg (1000w), -thumb.jpg (480w), -og.jpg (1200x630, full poster uncropped), add entry to posters.json, run from site root.
import json,re,html,sys
B='https://lawyer-amal-yehia.github.io/'
P=json.load(open('build/posters.json',encoding='utf-8'))
P.sort(key=lambda p:p['date'],reverse=True)
E=html.escape
m=open('minute.html',encoding='utf-8').read()
G0,G1='<!--POSTERS-->','<!--/POSTERS-->'
cards=''.join(f'<a class="pcard" href="poster-{p["slug"]}.html"><img src="assets/posters/{p["slug"]}-thumb.jpg" alt="{E(p["alt"])}" width="480" height="520" loading="lazy"><span class="pcard-t">{E(p["title"])}</span></a>' for p in P)
gal=f'{G0}<section class="sec posters" id="posters"><div class="wrap"><h2>بوسترات اعرف حقك في دقيقة</h2><p class="posters-lead">بوسترات قصيرة من السلسلة، يمكنك قراءتها ومشاركتها.</p><div class="pgrid">{cards}</div></div></section>{G1}'
if G0 in m: m=re.sub(re.escape(G0)+'.*?'+re.escape(G1),lambda _:gal,m,flags=re.S)
else: m=m.replace('<section class="sec">',gal+'\n<section class="sec">',1)
open('minute.html','w',encoding='utf-8').write(m)
base=m.split(G0)[0]+'@@'+m.split(G1)[1]  # page skeleton without gallery
for p in P:
    t=f'{p["title"]} | اعرف حقك في دقيقة مع أمل يحيى'
    u=f'{B}poster-{p["slug"]}.html'; img=f'{B}assets/posters/{p["slug"]}-og.jpg'
    pg=base
    pg=re.sub(r'<title>.*?</title>',lambda _:f'<title>{E(t)}</title>',pg)
    pg=re.sub(r'(<meta name="description" content=")[^"]*',lambda x:x.group(1)+E(p['desc'],True),pg)
    for k in ('og:title','twitter:title'):
        pg=re.sub(rf'(<meta (?:property|name)="{k}" content=")[^"]*',lambda x:x.group(1)+E(t,True),pg)
    for k in ('og:description','twitter:description'):
        pg=re.sub(rf'(<meta (?:property|name)="{k}" content=")[^"]*',lambda x:x.group(1)+E(p['desc'],True),pg)
    pg=pg.replace('<link rel="canonical" href="'+B+'minute.html">','<link rel="canonical" href="'+u+'">')
    pg=pg.replace('content="'+B+'minute.html"','content="'+u+'"')
    pg=pg.replace(B+'assets/img/og-card.jpg',img)
    pg=pg.replace('content="مكتب الأستاذة أمل يحيى للمحاماة والاستشارات القانونية">\n<meta name="twitter:card"','content="'+E(p['alt'],True)+'">\n<meta name="twitter:card"')
    pg=re.sub(r'(og:image:alt" content=")[^"]*',lambda x:x.group(1)+E(p['alt'],True),pg)
    pg=re.sub(r'(twitter:image:alt" content=")[^"]*',lambda x:x.group(1)+E(p['alt'],True),pg)
    body=''.join((f'<h2>{E(x)}</h2>' if k=='h' else f'<p>{E(x)}</p>') for k,x in p['text'])
    main=f'''<nav class="crumbs" aria-label="مسار الصفحة"><div class="wrap"><ol><li><a href="index.html">الرئيسية</a></li><li><a href="minute.html">اعرف حقك في دقيقة</a></li><li aria-current="page">{E(p["title"])}</li></ol></div></nav>
<article class="sec poster-page"><div class="wrap narrow">
<p class="eyebrow">اعرف حقك في دقيقة</p>
<h1>{E(p["title"])}</h1>
<figure class="poster-fig"><a href="assets/posters/{p["slug"]}.jpg"><img src="assets/posters/{p["slug"]}.jpg" alt="{E(p["alt"])}" width="1000" height="1084"></a></figure>
<div class="poster-text" lang="ar"><h2 class="poster-text-h">نص البوستر</h2>{body}</div>
<div class="poster-act"><a class="btn btn-gold" href="minute.html#posters">كل البوسترات</a><a class="btn btn-line" href="https://wa.me/201015748999" target="_blank" rel="noopener">اسأل الأستاذة أمل على واتساب</a></div>
</div></article>
'''
    pg=re.sub(r'(<main id="main">).*?@@',lambda x:x.group(1)+'\n'+main,pg,flags=re.S)
    open(f'poster-{p["slug"]}.html','w',encoding='utf-8').write(pg)
# sitemap + sw
s=open('sitemap.xml',encoding='utf-8').read()
for p in P:
    loc=f'{B}poster-{p["slug"]}.html'
    if loc not in s: s=s.replace('</urlset>',f'  <url><loc>{loc}</loc><lastmod>{p["date"]}</lastmod></url>\n</urlset>')
open('sitemap.xml','w',encoding='utf-8').write(s)
w=open('sw.js',encoding='utf-8').read()
for p in P:
    f=f'"poster-{p["slug"]}.html",'
    if f not in w: w=w.replace('  "minute.html",','  "minute.html",\n  '+f,1)
w=re.sub(r"const VERSION = '[^']*'","const VERSION = '20261207-posters'",w)
open('sw.js','w',encoding='utf-8').write(w)
