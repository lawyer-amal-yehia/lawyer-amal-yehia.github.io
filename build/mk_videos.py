# -*- coding: utf-8 -*-
"""يبني صفحة «فيديوهات المكتب» ويضيف لينكها في القائمة والفوتر وكل الصفحات.

الفيديو نفسه مش بيتخزن في كاش الـService Worker (assets/videos مستثنى هناك).
"""
import html, pathlib, json, re

SITE = pathlib.Path(__file__).resolve().parent.parent
BASE = 'https://lawyer-amal-yehia.github.io/'
VIDEO = 'assets/videos/khul-short.mp4'
POSTER = 'assets/videos/khul-short-poster.jpg'
TITLE = 'الخلع ولا الطلاق للضرر؟ اعرفي الفرق قبل ما توقّعي'

NAV_FROM = '<a href="minute.html">اعرف حقك</a>'
NAV_TO = NAV_FROM + '<a href="videos.html">فيديوهات</a>'
FOOT_FROM = '<li><a href="minute.html">اعرف حقك في دقيقة</a></li>'
FOOT_TO = FOOT_FROM + '<li><a href="videos.html">فيديوهات المكتب</a></li>'

src = (SITE / 'index.html').read_text('utf-8')
BODYTOP = src[src.index('<body>'):src.index('</header>') + len('</header>')].replace('<body>', '<body class="no-fab">', 1)
FOOTER = src[src.index('<footer'):]

PAGE_CSS = """
<style>
.vid-hero{background:#0b0b0c;padding:28px 0 40px}
.vid-hero .wrap{max-width:760px}
.vid-eyebrow{font:600 12px/1 var(--sans);letter-spacing:.14em;color:var(--gold);margin:0 0 10px;text-align:center}
.vid-h1{font-family:var(--serif);font-size:clamp(22px,5.2vw,34px);line-height:1.5;color:#f4ecd9;margin:0 auto 22px;text-align:center;max-width:620px}
.vid-frame{position:relative;width:min(100%,392px);margin:0 auto;aspect-ratio:9/16;background:#000;border:1px solid rgba(201,164,76,.35);border-radius:6px;overflow:hidden}
.vid-frame video{width:100%;height:100%;display:block;background:#000}
.vid-meta{display:flex;justify-content:center;gap:14px;flex-wrap:wrap;margin:14px auto 0;font:500 13px/1.6 var(--sans);color:#b9b1a3}
.vid-cta{display:flex;justify-content:center;gap:10px;flex-wrap:wrap;margin:22px auto 0}
.vid-note{max-width:560px;margin:18px auto 0;text-align:center;font:400 13px/1.9 var(--sans);color:#9d968a}
</style>
"""


def head(title, desc, url):
    ld = {"@context": "https://schema.org", "@type": "VideoObject",
          "name": TITLE, "description": desc,
          "thumbnailUrl": BASE + POSTER, "uploadDate": "2026-12-14",
          "duration": "PT2M29S", "contentUrl": BASE + VIDEO,
          "publisher": {"@id": BASE + "#legalservice"}}
    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="robots" content="index, follow">
<meta name="theme-color" content="#0b0b0c">
<link rel="canonical" href="{url}">
<meta property="og:type" content="video.other">
<meta property="og:locale" content="ar_EG">
<meta property="og:site_name" content="مكتب الأستاذة أمل يحيى للمحاماة والاستشارات القانونية">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}{POSTER}">
<meta property="og:image:alt" content="{html.escape(TITLE)}">
<meta property="og:video" content="{BASE}{VIDEO}">
<meta property="og:video:secure_url" content="{BASE}{VIDEO}">
<meta property="og:video:type" content="video/mp4">
<meta property="og:video:width" content="1080">
<meta property="og:video:height" content="1920">
<meta name="twitter:card" content="player">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(desc)}">
<meta name="twitter:image" content="{BASE}{POSTER}">
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
<link rel="icon" type="image/png" sizes="192x192" href="assets/img/icons/icon-192.png">
<link rel="shortcut icon" href="assets/img/favicon.svg">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="assets/img/icons/apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="أمل يحيى">
<link rel="stylesheet" href="assets/fonts/fonts.css">
<link rel="stylesheet" href="assets/site.css?v=20261211c">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False, separators=(',', ':'))}</script>
{PAGE_CSS}</head>
"""


DESC = 'فيديو من مكتب الأستاذة أمل يحيى للمحاماة: الفرق بين الخلع والطلاق للضرر، قبل الإقدام على أي إجراء.'

main = f"""<nav class="crumbs" aria-label="مسار الصفحة"><div class="wrap"><ol><li><a href="/">الرئيسية</a></li><li aria-current="page">فيديوهات المكتب</li></ol></div></nav>
<section class="vid-hero">
  <div class="wrap">
    <p class="vid-eyebrow">فيديوهات المكتب</p>
    <h1 class="vid-h1">{TITLE}</h1>
    <div class="vid-frame">
      <video controls playsinline preload="metadata" poster="{POSTER}" width="1080" height="1920">
        <source src="{VIDEO}" type="video/mp4">
        متصفحك مش بيدعم تشغيل الفيديو. تقدر تحمّل الملف من <a href="{VIDEO}">هنا</a>.
      </video>
    </div>
    <p class="vid-meta"><span>المدة: ٢ دقيقة و٢٩ ثانية</span><span>مكتب الأستاذة أمل يحيى</span></p>
    <div class="vid-cta">
      <a class="btn btn-gold" href="https://wa.me/201015748999" target="_blank" rel="noopener">اسألي على واتساب</a>
      <a class="btn btn-line" href="consultation.html">اطلبي استشارة</a>
    </div>
    <p class="vid-note">الفيديو شرح عام للفرق بين الطريقين، ومش بديل عن استشارة في واقعة بعينها.</p>
  </div>
</section>
"""

url = BASE + 'videos.html'
out = head('الخلع ولا الطلاق للضرر؟ | فيديوهات المكتب', DESC, url) + BODYTOP + '\n<main id="main">\n' + main + '\n</main>\n' + FOOTER
(SITE / 'videos.html').write_text(out, 'utf-8')
print('videos.html written')

# ---- nav + footer link in every page
changed = 0
for p in sorted(SITE.glob('*.html')):
    if p.name == 'videos.html':
        continue
    s = p.read_text('utf-8')
    o = s
    if 'href="videos.html"' not in s:
        s = s.replace(NAV_FROM, NAV_TO, 1)
        s = s.replace(FOOT_FROM, FOOT_TO, 1)
    if s != o:
        p.write_text(s, 'utf-8')
        changed += 1
print('pages patched:', changed)

# ---- sitemap
sm = SITE / 'sitemap.xml'
s = sm.read_text('utf-8')
if 'videos.html' not in s:
    s = s.replace('</urlset>', f'  <url><loc>{url}</loc><lastmod>2026-12-14</lastmod></url>\n</urlset>')
    sm.write_text(s, 'utf-8')
print('sitemap urls:', s.count('<loc>'))
