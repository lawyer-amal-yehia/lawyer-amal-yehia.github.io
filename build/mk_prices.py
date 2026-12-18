# -*- coding: utf-8 -*-
"""يبني صفحة «أسعار الكتب وطريقة الشراء» من نفس بيانات المكتبة.

- كل كتاب بسعره المعتمد وزرار طلب على واتساب برسالة فيها اسم الكتاب وسعره.
- الكتب اللي لسه من غير سعر معتمد بتظهر «السعر يُعلن قريبًا» والزرار معطّل.
- مفيش أي رقم محفظة على الصفحة: طرق الدفع بالاسم بس، والأرقام بتتبعت على واتساب.
"""
import json, pathlib, html
from urllib.parse import quote

SITE = pathlib.Path(__file__).resolve().parent.parent
BASE = 'https://lawyer-amal-yehia.github.io/'
D = json.loads((SITE / 'build/ebooks.json').read_text('utf-8'))
CATS = {c['id']: c for c in D['categories']}
BOOKS = [b for b in D['books'] if not b.get('hidden') and b['cat'] != 'guide']


def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


def wa_buy(b):
    msg = (f"السلام عليكم، عايزة أشتري كتاب «{b['title']}» من المكتبة القانونية الإلكترونية — "
           f"{ar(b['price'])} جنيه. اسمي: … ومحافظتي: …")
    return 'https://wa.me/201015748999?text=' + quote(msg)


def wa_ask_book(b):
    msg = f"السلام عليكم، عايزة أسأل عن كتاب «{b['title']}» من المكتبة القانونية الإلكترونية."
    return 'https://wa.me/201015748999?text=' + quote(msg)


def row(b):
    c = CATS[b['cat']]
    if b.get('pending'):
        price = '<span class="pr-pending">السعر يُعلن قريبًا</span>'
        act = (f'<a class="btn btn-gold btn-sm" href="{wa_ask_book(b)}" target="_blank" rel="noopener">'
               f'اسأل عن الكتاب على واتساب</a>')
    elif not b['price']:
        price = '<span class="pr-free">مجانًا</span>'
        act = f'<a class="btn btn-line btn-sm" href="assets/ebooks/preview/{b["slug"]}.pdf" download>تحميل مجانًا</a>'
    else:
        price = f'<b>{ar(b["price"])}</b> ج.م'
        act = (f'<a class="btn btn-gold btn-sm" href="{wa_buy(b)}" target="_blank" rel="noopener">'
               f'اطلب على واتساب</a>')
    return f"""<div class="pr-row">
      <div class="pr-main"><a class="pr-title" href="ebook-{b['slug']}.html">{html.escape(b['short'])}</a>
        <span class="pr-cat">{html.escape(c['name'])} · {ar(b['pages'])} صفحة</span></div>
      <div class="pr-price">{price}</div>
      <div class="pr-act">{act}</div>
    </div>"""


groups = []
for c in D['categories']:
    items = [b for b in BOOKS if b['cat'] == c['id']]
    if not items:
        continue
    groups.append(f"""<h2 class="pr-h2">{html.escape(c['name'])}</h2>
    <div class="pr-group">{''.join(row(b) for b in items)}</div>""")

priced = [b for b in BOOKS if b['price']]
pending = [b for b in BOOKS if b.get('pending')]
total = sum(b['price'] for b in priced)

CSS = """
<style>
.pr-hero{background:#0b0b0c;padding:30px 0 34px;text-align:center}
.pr-hero h1{font-family:var(--serif);font-size:clamp(24px,6vw,38px);color:#f4ecd9;margin:0 0 12px}
.pr-hero p{max-width:620px;margin:0 auto;color:#bdb5a7;font:400 15px/1.9 var(--sans)}
.pr-steps{display:grid;gap:12px;grid-template-columns:1fr;max-width:760px;margin:26px auto 0}
.pr-step{display:flex;gap:12px;align-items:flex-start;background:#121213;border:1px solid rgba(201,164,76,.28);border-radius:6px;padding:14px 16px;text-align:right}
.pr-step b{color:var(--gold);font:700 16px/1.4 var(--sans);min-width:22px}
.pr-step span{color:#cfc7b8;font:400 14px/1.85 var(--sans)}
.pr-pay{max-width:760px;margin:18px auto 0;color:#a9a294;font:400 13px/1.9 var(--sans);text-align:center}
.pr-wrap{max-width:820px;margin:0 auto;padding:30px 18px 50px}
.pr-h2{font-family:var(--serif);font-size:20px;color:#1b1b1c;margin:26px 0 10px;border-bottom:1px solid rgba(0,0,0,.12);padding-bottom:8px}
.pr-group{border:1px solid rgba(0,0,0,.1);border-radius:6px;overflow:hidden;background:#fff}
.pr-row{display:grid;grid-template-columns:1fr auto;gap:10px;align-items:center;padding:12px 14px;border-bottom:1px solid rgba(0,0,0,.07)}
.pr-row:last-child{border-bottom:0}
.pr-main{display:flex;flex-direction:column;gap:4px;min-width:0}
.pr-title{color:#1b1b1c;font:700 14px/1.5 var(--sans);text-decoration:none}
.pr-cat{color:#7c7466;font:400 12px/1.5 var(--sans)}
.pr-price{font:600 14px/1.4 var(--sans);color:#7a5f1f;white-space:nowrap}
.pr-price b{font-size:17px}
.pr-pending{color:#8a8172;font-size:12px;font-weight:600}
.pr-free{color:#3d7a3d}
.pr-act{grid-column:1/-1}
.pr-act .btn{width:100%;justify-content:center}
.pr-note{max-width:760px;margin:22px auto 0;color:#6f6759;font:400 12.5px/1.9 var(--sans);text-align:center}
@media(min-width:560px){
  .pr-row{grid-template-columns:1fr auto auto}
  .pr-act{grid-column:auto}
  .pr-act .btn{width:auto}
  .pr-steps{grid-template-columns:repeat(3,1fr)}
}
</style>
"""

src = (SITE / 'index.html').read_text('utf-8')
BODYTOP = src[src.index('<body>'):src.index('</header>') + len('</header>')].replace('<body>', '', 1)
FOOTER = src[src.index('<footer'):]

main = f"""<nav class="crumbs" aria-label="مسار الصفحة"><div class="wrap"><ol><li><a href="/">الرئيسية</a></li><li><a href="ebooks.html">المكتبة القانونية الإلكترونية</a></li><li aria-current="page">الأسعار والشراء</li></ol></div></nav>
<section class="pr-hero">
  <div class="wrap">
    <h1>أسعار الكتب وطريقة الشراء</h1>
    <p>سعر كل كتاب مكتوب جنبه. الطلب والدفع عبر واتساب المكتب، ومفيش دفع على الموقع.</p>
    <div class="pr-steps">
      <div class="pr-step"><b>١</b><span>اختاري الكتاب واضغطي «اطلب على واتساب» — الرسالة بتوصل جاهزة باسم الكتاب وسعره.</span></div>
      <div class="pr-step"><b>٢</b><span>المكتب يبعتلك بيانات الدفع على نفس المحادثة، وتدفعي بفودافون كاش أو أورانج كاش أو إنستاباي.</span></div>
      <div class="pr-step"><b>٣</b><span>بعد تأكيد التحويل يوصلك الكتاب PDF كامل على واتساب خلال ٥ إلى ١٠ دقائق.</span></div>
    </div>
    <p class="pr-pay">طرق الدفع: فودافون كاش · أورانج كاش · إنستاباي — بيانات الدفع بتتبعت على واتساب المكتب، ومش منشورة على الموقع.</p>
  </div>
</section>

<div class="pr-wrap">
  {''.join(groups)}
  <p class="pr-note">الأسعار بالجنيه المصري لكل كتاب على حدة. مفيش باقات ومفيش خصومات. الكتب ملفات PDF تفتح على الموبايل والكمبيوتر وتُطبع، ومفيش نسخة ورقية. ولو الملف مش وصل أو فيه مشكلة، المكتب بيبعته تاني مجانًا.</p>
</div>
"""

title = 'أسعار الكتب وطريقة الشراء | المكتبة القانونية الإلكترونية'
desc = (f'أسعار {ar(len(priced))} كتابًا من مكتبة المكتب القانونية الإلكترونية، بالجنيه المصري، '
        'وطريقة الشراء في ثلاث خطوات عبر واتساب المكتب.')
ld = {"@context": "https://schema.org", "@type": "CollectionPage",
      "@id": BASE + "prices.html#page", "url": BASE + "prices.html",
      "name": title, "description": desc, "inLanguage": "ar",
      "isPartOf": {"@id": BASE + "#website"},
      "mainEntity": {"@type": "ItemList", "numberOfItems": len(BOOKS),
                     "itemListElement": [
                         {"@type": "ListItem", "position": i,
                          "url": BASE + f"ebook-{b['slug']}.html",
                          "name": b['title']}
                         for i, b in enumerate(BOOKS, 1)]}}

head = f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="robots" content="index, follow">
<meta name="theme-color" content="#0b0b0c">
<link rel="canonical" href="{BASE}prices.html">
<meta property="og:type" content="website">
<meta property="og:locale" content="ar_EG">
<meta property="og:site_name" content="مكتب الأستاذة أمل يحيى للمحاماة والاستشارات القانونية">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{BASE}prices.html">
<meta property="og:image" content="{BASE}assets/img/og-card.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(desc)}">
<meta name="twitter:image" content="{BASE}assets/img/og-card.jpg">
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
{CSS}</head>
<body>
"""

(SITE / 'prices.html').write_text(head + BODYTOP + '\n<main id="main">\n' + main + '\n</main>\n' + FOOTER, 'utf-8')
print('prices.html written; books', len(BOOKS), 'priced', len(priced), 'pending', len(pending), 'total', total)
