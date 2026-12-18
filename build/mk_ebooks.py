# -*- coding: utf-8 -*-
"""يبني قسم «المكتبة القانونية الإلكترونية» على موقع المكتب."""
import json, pathlib, html
from urllib.parse import quote

SITE = pathlib.Path(__file__).resolve().parent.parent
D = json.loads((SITE / 'build/ebooks.json').read_text('utf-8'))
BASE = 'https://lawyer-amal-yehia.github.io/'
CATS = {c['id']: c for c in D['categories']}
CATS['guide'] = {'id': 'guide', 'name': 'دليل السلسلة', 'blurb': 'دليل تعريفي بكتب المكتبة.'}
BOOKS = [b for b in D['books'] if not b.get('hidden')]
HIDDEN = [b for b in D['books'] if b.get('hidden')]
BY_SLUG = {b['slug']: b for b in BOOKS}
PAID = [b for b in BOOKS if b['price']]
PAID_TOTAL = sum(b['price'] for b in PAID)
CATALOG = [b for b in BOOKS if b['cat'] != 'guide']
TOTAL_PAGES = sum(b['pages'] for b in CATALOG)
CATS_USED = [c for c in D['categories'] if any(b['cat'] == c['id'] for b in BOOKS)]
SERIES = {'codes': 'أكواد القوانين المصرية', 'library': 'المكتبة القانونية المصرية'}
UPDATED = D['updated']

src = (SITE / 'index.html').read_text('utf-8')
BODYTOP = src[src.index('<body>'):src.index('</header>') + len('</header>')].replace('<body>', '', 1)
FOOTER = src[src.index('<footer'):]


def patch_shell(s):
    if '<a href="ebooks.html">' in s:
        return s
    s = s.replace('<a href="library.html">المكتبة</a>',
                  '<a href="library.html">المكتبة</a><a href="ebooks.html">المكتبة الإلكترونية</a>')
    s = s.replace('<li><a href="library.html">المكتبة القانونية والمقالات</a></li>',
                  '<li><a href="library.html">المكتبة القانونية والمقالات</a></li>'
                  '<li><a href="ebooks.html">المكتبة القانونية الإلكترونية (كتب)</a></li>')
    return s


BODYTOP = patch_shell(BODYTOP)
FOOTER = patch_shell(FOOTER)


def head(title, desc, url, image='assets/img/og-card.jpg', extra_ld=None):
    img = BASE + image
    ld = ''
    if extra_ld:
        for obj in extra_ld:
            ld += '<script type="application/ld+json">%s</script>\n' % json.dumps(
                obj, ensure_ascii=False, separators=(',', ':'))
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
<meta property="og:type" content="website">
<meta property="og:locale" content="ar_EG">
<meta property="og:site_name" content="مكتب الأستاذة أمل يحيى للمحاماة والاستشارات القانونية">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img}">
<meta property="og:image:alt" content="المكتبة القانونية الإلكترونية — مكتب الأستاذة أمل يحيى">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(desc)}">
<meta name="twitter:image" content="{img}">
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
<link rel="icon" type="image/png" sizes="192x192" href="assets/img/icons/icon-192.png">
<link rel="icon" type="image/png" sizes="512x512" href="assets/img/icons/icon-512.png">
<link rel="shortcut icon" href="assets/img/favicon.svg">
<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="assets/img/icons/apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="أمل يحيى">
<link rel="stylesheet" href="assets/fonts/fonts.css">
<link rel="stylesheet" href="assets/site.css?v=20261208e">
<link rel="stylesheet" href="assets/ebooks.css?v=20261214a">
{ld}</head>
<body>
"""


def page(title, desc, url, main, image='assets/img/og-card.jpg', ld=None):
    return head(title, desc, url, image, ld) + BODYTOP + '\n<main id="main">\n' + main + '\n</main>\n' + FOOTER


def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


def cover(b):
    return f"assets/ebooks/covers/{b['slug']}.jpg"


def preview(b):
    return f"assets/ebooks/preview/{b['slug']}.pdf"


def pageurl(b):
    return f"ebook-{b['slug']}.html"


# ---------------------------------------------------------------- card
def wa_buy(b):
    msg = (f"السلام عليكم، عايزة أطلب «{b['title']}» من المكتبة القانونية الإلكترونية — "
           f"{ar(b['price'])} جنيه. اسمي: … ومحافظتي: …")
    return 'https://wa.me/201015748999?text=' + quote(msg)


def wa_ask_book(b):
    msg = f"السلام عليكم، عايزة أسأل عن كتاب «{b['title']}» من المكتبة القانونية الإلكترونية."
    return 'https://wa.me/201015748999?text=' + quote(msg)


def notice_box(b):
    n = b.get('notice')
    if not n:
        return ''
    return f'<p class="book-notice"><b>تنبيه:</b> {html.escape(n)}</p>'


def notice_card(b):
    n = b.get('notice')
    if not n:
        return ''
    return f'<p class="book-notice-sm">{html.escape(n)}</p>'


def card(b):
    c = CATS[b['cat']]
    pending = b.get('pending')
    if pending:
        price = 'السعر يُعلن قريبًا'
    elif not b['price']:
        price = 'مجانًا'
    else:
        price = f"{ar(b['price'])} ج.م"
    preview_btn = f'<a class="btn btn-line btn-sm" href="{preview(b)}" target="_blank" rel="noopener">معاينة</a>'
    if pending:
        buy_btn = (f'<a class="btn btn-gold btn-sm" href="{wa_ask_book(b)}" target="_blank" '
                   f'rel="noopener">اسأل عن الكتاب على واتساب</a>')
    elif b['price']:
        buy_btn = f'<a class="btn btn-gold btn-sm" href="{wa_buy(b)}" target="_blank" rel="noopener">اطلب على واتساب</a>'
    else:
        buy_btn = f'<a class="btn btn-gold btn-sm" href="{preview(b)}" download>تحميل مجانًا</a>'
    return f"""<article class="book">
  <a class="book-cover" href="{pageurl(b)}" aria-label="{html.escape(b['title'])}"><img src="{cover(b)}" alt="غلاف كتاب {html.escape(b['title'])}" loading="lazy" width="520" height="735"></a>
  <div class="book-body">
    <p class="book-cat">{html.escape(c['name'])}</p>
    <h3><a href="{pageurl(b)}">{html.escape(b['short'])}</a></h3>
    <p class="book-sub">{html.escape(b['subtitle'])}</p>
    {notice_card(b)}
    <div class="book-foot">
      <p class="book-meta"><span class="pgs">{ar(b['pages'])} صفحة</span><span>PDF</span></p>
      <div class="book-act">{preview_btn}{buy_btn}</div>
      <p class="book-price{' pending' if pending else ''}">{price}</p>
    </div>
  </div>
</article>"""


# ---------------------------------------------------------------- landing
def build_landing():
    chips = []
    for c in D['categories']:
        n = len([b for b in BOOKS if b['cat'] == c['id']])
        if not n:
            continue
        chips.append(f'<a href="#cat-{c["id"]}">{html.escape(c["name"])} <b>{ar(n)}</b></a>')
    chips.append('<a href="#free">فهرس المكتبة <b>مجانًا</b></a>')

    cats_html = []
    for c in D['categories']:
        items = [b for b in BOOKS if b['cat'] == c['id']]
        if not items:
            continue
        cats_html.append(f"""<div class="lib-cat" id="cat-{c['id']}">
  <div class="lib-cat-head">
    <div><h2>{html.escape(c['name'])}</h2><p>{html.escape(c['blurb'])}</p></div>
    <span class="lib-cat-n">{ar(len(items))} {'كتاب' if len(items) == 1 else 'كتب'}</span>
  </div>
  <div class="lib-grid{' single' if len(items) == 1 else ''}">{''.join(card(b) for b in items)}</div>
</div>""")

    free = BY_SLUG['fihris-maktaba']
    wa_ask = ('https://wa.me/201015748999?text=' + quote(
        'السلام عليكم، عايزة أسأل عن المكتبة القانونية الإلكترونية.'))

    main = f"""<nav class="crumbs" aria-label="مسار الصفحة"><div class="wrap"><ol><li><a href="/">الرئيسية</a></li><li aria-current="page">المكتبة القانونية الإلكترونية</li></ol></div></nav>
<section class="phero lib-hero">
  <div class="wrap">
    <p class="eyebrow">منتجات المكتب</p>
    <h1>المكتبة القانونية الإلكترونية</h1>
    <p class="phero-lead">{ar(len(CATALOG))} كتابًا في القانون المصري، أعدّها المكتب لتكون مرجعًا يُفتح أثناء العمل: نصوص القوانين الرسمية كاملة مادة بمادة، ومجلدات شرح عملية تربط نص المادة بالتطبيق، وكل كتاب ملف PDF يفتح على الموبايل والكمبيوتر.</p>
    <div class="phero-act">
      <a class="btn btn-gold" href="#books">تصفّح الكتب</a>
      <a class="btn btn-line" href="#free">حمّل فهرس المكتبة مجانًا</a>
    </div>
    <p class="phero-note">{ar(len(CATALOG))} كتابًا · {ar(TOTAL_PAGES)} صفحة · معاينة مجانية لكل كتاب</p>
  </div>
</section>

<div class="lib-stats">
  <div class="lib-stat"><b>{ar(len(CATALOG))}</b><span>كتابًا في القانون المصري</span></div>
  <div class="lib-stat"><b>{ar(len(CATS_USED))}</b><span>مجموعات موضوعية</span></div>
  <div class="lib-stat"><b>{ar(TOTAL_PAGES)}</b><span>صفحة منسّقة ومراجَعة</span></div>
  <div class="lib-stat"><b>٨</b><span>صفحات معاينة مجانية لكل كتاب</span></div>
</div>

<section class="sec" id="books">
  <div class="wrap">
    <div class="sec-head">
      <p class="eyebrow">الكتب</p>
      <h2>المكتبة كاملة، مرتبة بالمجموعات</h2>
      <p class="sec-lead">كل كتاب له صفحة مستقلة فيها غلافه، ووصف محتواه، والموضوعات التي يتناولها، وعدد صفحاته، وسعره، ومعاينة مجانية تعرض الغلاف وأول صفحات من المواد والفهرس.</p>
      <p class="lib-paynote">الأسعار بالجنيه المصري، والطلب والدفع عبر واتساب المكتب. قيمة الكتب المعلنة أسعارها ({ar(len(PAID))} كتابًا): <b>{ar(PAID_TOTAL)} جنيهًا</b>. <a class="link-gold" href="prices.html">كل الأسعار وطريقة الشراء</a>.</p>
    </div>
    <div class="lib-chips">{''.join(chips)}</div>
    {''.join(cats_html)}
  </div>
</section>

<section class="sec sec-dark" id="series">
  <div class="wrap">
    <div class="sec-head">
      <p class="eyebrow">السلسلة</p>
      <h2>كيف أُعدّت هذه الكتب</h2>
      <p class="sec-lead">سلسلتان داخل المكتبة: «أكواد القوانين المصرية» للنصوص الرسمية كاملة، و«المكتبة القانونية المصرية» للشروح العملية التي يعدّها المكتب.</p>
    </div>
    <ul class="pillars pillars-4">
      <li><h3>النص الرسمي كما نُشر</h3><p>النصوص مأخوذة من الجريدة الرسمية والقوانين المعدِّلة، مع مواد الإصدار وجدول التعديلات في موضعه.</p></li>
      <li><h3>مادة بمادة، برقمها</h3><p>كل مادة في صفحتها وبرقمها، والفهرس يوصلك إلى المادة أو الباب مباشرة بلا تصفح.</p></li>
      <li><h3>فحص ومراجعة قبل النشر</h3><p>كل كتاب يُراجع قبل إتاحته: اكتمال المواد، وصحة الترقيم، وسلامة العرض على الموبايل والطباعة.</p></li>
      <li><h3>تحديث عند تغيّر التشريع</h3><p>الكتب تحمل تاريخ آخر تحديث ظاهرًا على صفحتها، وتُحدَّث عند صدور تعديل يؤثر على نصوصها.</p></li>
    </ul>
  </div>
</section>

<section class="sec sec-draft" id="free">
  <div class="wrap">
    <div class="sec-head">
      <p class="eyebrow">مجانًا</p>
      <h2>فهرس المكتبة</h2>
      <p class="sec-lead">قبل ما تشتري: نزّل فهرس المكتبة، وفيه كل كتب السلسلة بمرجعها وعدد صفحاتها والمواد التي يغطيها كل كتاب.</p>
    </div>
    <div class="freecard">
      <a href="{preview(free)}" download><img src="{cover(free)}" alt="غلاف فهرس المكتبة" loading="lazy" width="190" height="269"></a>
      <div>
        <h3>فهرس المكتبة — دليل القارئ إلى السلسلة</h3>
        <p>سبع صفحات تعرّفك بالسلسلة كاملة: ترتيب الكتب، والمرجع القانوني لكل كتاب، وعدد صفحاته، والمواد التي يغطيها. تحميل مباشر بلا تسجيل ولا دفع.</p>
        <div class="book-cta">
          <a class="btn btn-gold" href="{preview(free)}" download>تحميل الفهرس (PDF)</a>
          <a class="btn btn-line" href="{pageurl(free)}">تفاصيل الفهرس</a>
        </div>
      </div>
    </div>
  </div>
</section>

<section class="sec sec-dark" id="how">
  <div class="wrap">
    <div class="sec-head">
      <p class="eyebrow">الشراء</p>
      <h2>الشراء والتحميل</h2>
      <p class="sec-lead">الأسعار معلنة بالجنيه المصري، والطلب والدفع عبر واتساب المكتب. الكتاب يوصلك ملف PDF كامل على واتساب خلال ٥ إلى ١٠ دقائق من تأكيد التحويل.</p>
    </div>
    <div class="steps">
      <div class="step"><span class="step-n">١</span><h3>اختَر الكتاب</h3><p>شوف المعاينة المجانية والموضوعات، واتأكد إن الكتاب هو اللي تحتاجه.</p></div>
      <div class="step"><span class="step-n">٢</span><h3>اطلب على واتساب</h3><p>زرار «اطلب على واتساب» بيفتح رسالة جاهزة فيها اسم الكتاب وسعره. كمّل اسمك ومحافظتك، والمكتب يبعتلك بيانات الدفع على نفس المحادثة.</p></div>
      <div class="step"><span class="step-n">٣</span><h3>استلم الكتاب</h3><p>ملف PDF كامل على واتساب خلال ٥ إلى ١٠ دقائق من تأكيد التحويل، تفتحه على الموبايل أو تطبعه.</p></div>
    </div>
  </div>
</section>

<section class="sec">
  <div class="wrap">
    <div class="sec-head"><p class="eyebrow">أسئلة</p><h2>أسئلة بتتكرر</h2></div>
    <div class="faq">
      <details class="faq-item"><summary>أقدر أشوف الكتاب قبل ما أشتريه؟</summary><div class="faq-a"><p>أيوه. كل كتاب له معاينة مجانية تعرض الغلاف وأول صفحات من المواد والفهرس في الآخر، تفتحها من صفحة الكتاب أو من كارت الكتاب في المكتبة، وتشوف شكل الصفحات وطريقة التنسيق قبل أي دفع.</p></div></details>
      <details class="faq-item"><summary>إيه الفرق بين الكتب دي والنصوص المتاحة مجانًا على النت؟</summary><div class="faq-a"><p>النص نفسه نص قانون رسمي ومنشور. اللي بتدفع مقابله هو الإعداد: تجميع القوانين المرتبطة في كتاب واحد، وترتيب المواد بأرقامها، وفهرس يوصلك للمادة، ومراجعة الاكتمال والترقيم، وتنسيق يفتح على الموبايل ويُطبع. وفي مجلدات الشرح، الشرح نفسه من إعداد المكتب.</p></div></details>
      <details class="faq-item"><summary>السعر إيه وإزاي أشتري؟</summary><div class="faq-a"><p>سعر كل كتاب مكتوب في صفحته وفي كارت الكتاب، كله بالجنيه المصري. الطلب والدفع عبر واتساب المكتب: زرار «اطلب على واتساب» بيفتح رسالة جاهزة فيها اسم الكتاب وسعره، وتكمّلي اسمك ومحافظتك. مفيش دفع على الموقع.</p></div></details>
      <details class="faq-item"><summary>الكتاب بيوصل إزاي؟</summary><div class="faq-a"><p>ملف PDF كامل على بريدك أو على واتساب المكتب بعد تأكيد الطلب. مفيش نسخة ورقية.</p></div></details>
      <details class="faq-item"><summary>الكتب دي تغني عن استشارة محامٍ؟</summary><div class="faq-a"><p>لأ. الكتب مراجع قانونية للنصوص والشرح، ومش بديل عن استشارة في واقعة بعينها. لو حالتك فيها نزاع أو مستندات ناقصة، <a class="link-gold" href="consultation.html">اطلب استشارة</a>.</p></div></details>
      <details class="faq-item"><summary>فيه تحديث للكتب عند تغيّر القانون؟</summary><div class="faq-a"><p>كل كتاب عليه تاريخ آخر تحديث في صفحته. الكتب تُحدَّث عند صدور تعديل يؤثر على نصوصها، والنسخة المحدَّثة توصل لمن اشترى الكتاب.</p></div></details>
    </div>
  </div>
</section>

<section class="ctaband">
  <div class="wrap ctaband-in">
    <div><h2>محتاج كتاب معيّن مش موجود في المكتبة؟</h2><p>اكتب اسم القانون أو الموضوع على واتساب المكتب، ونقولك إن كان متاح أو هيُضاف للسلسلة.</p></div>
    <div class="ctaband-act">
      <a class="btn btn-gold" href="{wa_ask}" target="_blank" rel="noopener"><span>اسأل على واتساب</span></a>
      <a class="btn btn-line" href="library.html">مقالات المكتبة</a>
    </div>
  </div>
</section>"""

    ld = [{
        "@context": "https://schema.org", "@type": "CollectionPage",
        "@id": BASE + "ebooks.html#page", "url": BASE + "ebooks.html",
        "name": "المكتبة القانونية الإلكترونية | مكتب الأستاذة أمل يحيى",
        "inLanguage": "ar",
        "isPartOf": {"@id": BASE + "#website"},
        "about": {"@id": BASE + "#legalservice"},
        "mainEntity": {
            "@type": "ItemList",
            "numberOfItems": len(BOOKS),
            "itemListElement": [
                {"@type": "ListItem", "position": i, "url": BASE + pageurl(b), "name": b['title']}
                for i, b in enumerate(BOOKS, 1)]
        }
    }]
    out = page("المكتبة القانونية الإلكترونية | مكتب الأستاذة أمل يحيى للمحاماة",
               f"{ar(len(CATALOG))} كتابًا في القانون المصري: نصوص القوانين الرسمية كاملة مادة بمادة، وشروح ونماذج عملية من إعداد المكتب. معاينة مجانية لكل كتاب، وملفات PDF تفتح على الموبايل.",
               BASE + "ebooks.html", main, ld=ld)
    (SITE / 'ebooks.html').write_text(out, 'utf-8')
    return 'ebooks.html'


# ---------------------------------------------------------------- book page
def build_book(b):
    c = CATS[b['cat']]
    series = SERIES[b['series']]
    pending = b.get('pending')
    ask_line = '' if pending else (
        f'<a class="btn btn-line btn-block" href="{wa_ask_book(b)}" target="_blank" '
        f'rel="noopener">اسأل عن الكتاب على واتساب</a>')
    upd = b.get('updated', UPDATED)
    prep = b.get('prepared',
                  'مكتب الأستاذة أمل يحيى للمحاماة والاستشارات القانونية — النصوص الرسمية للقوانين المصرية')
    topics = ''.join(f'<li>{html.escape(t)}</li>' for t in b['topics'])
    related = [x for x in BOOKS if x['cat'] == b['cat'] and x['slug'] != b['slug']][:4]
    if len(related) < 3:
        for x in BOOKS:
            if x['slug'] != b['slug'] and x not in related:
                related.append(x)
            if len(related) >= 3:
                break
    rel = ''.join(
        f'<a class="rel" href="{pageurl(x)}"><img src="{cover(x)}" alt="غلاف {html.escape(x["short"])}" '
        f'loading="lazy" width="62" height="88"><span><b>{html.escape(x["short"])}</b>{ar(x["pages"])} صفحة</span></a>'
        for x in related)

    if pending:
        price_block = f"""<div class="buy-row"><span>السعر</span><span class="buy-price">يُعلن قريبًا</span></div>
      <a class="btn btn-gold btn-block" href="{wa_ask_book(b)}" target="_blank" rel="noopener">اسأل عن الكتاب على واتساب</a>
      <p class="buy-soon">الطلب يتاح بعد إعلان السعر</p>"""
        price_line = '<p class="book-priceline"><b>السعر يُعلن قريبًا</b> — الكتاب متاح للمعاينة الآن، وتقدر تسأل عنه على واتساب المكتب، والطلب يتاح بعد إعلان السعر.'
        note = 'الطلب والدفع عبر واتساب المكتب بعد إعلان السعر.'
        cta_buy = f'<a class="btn btn-line" href="{wa_ask_book(b)}" target="_blank" rel="noopener">اسأل عن الكتاب على واتساب</a>'
    elif b['price']:
        price_block = f"""<div class="buy-row"><span>السعر</span><span class="buy-price">{ar(b['price'])} ج.م</span></div>
      <a class="btn btn-gold btn-block" href="{wa_buy(b)}" target="_blank" rel="noopener">اطلب على واتساب</a>
      <p class="buy-soon">الطلب والدفع عبر واتساب المكتب</p>"""
        price_line = f'<p class="book-priceline"><b>{ar(b["price"])} جنيهًا مصريًا</b> — الطلب والدفع عبر واتساب المكتب، والملف يوصلك بعد تأكيد الطلب.</p>'
        note = 'الأسعار بالجنيه المصري. الطلب والدفع عبر واتساب، والملف يوصلك بعد تأكيد الطلب.'
        cta_buy = f'<a class="btn btn-line" href="{wa_buy(b)}" target="_blank" rel="noopener">اطلب على واتساب</a>'
    else:
        price_block = f"""<div class="buy-row"><span>السعر</span><span class="buy-price">مجانًا</span></div>
      <a class="btn btn-gold btn-block" href="{preview(b)}" download>تحميل الفهرس (PDF)</a>"""
        price_line = '<p class="book-priceline"><b>مجانًا</b> — الفهرس متاح للتحميل بلا تسجيل ولا دفع.</p>'
        note = 'تحميل مباشر بلا تسجيل.'
        cta_buy = f'<a class="btn btn-line" href="{preview(b)}" download>تحميل مجاني</a>'

    wa = 'https://wa.me/201015748999?text=' + quote(
        f"السلام عليكم، عايزة أسأل عن كتاب «{b['title']}» من المكتبة القانونية الإلكترونية.")

    main = f"""<nav class="crumbs" aria-label="مسار الصفحة"><div class="wrap"><ol><li><a href="/">الرئيسية</a></li><li><a href="ebooks.html">المكتبة القانونية الإلكترونية</a></li><li><a href="ebooks.html#cat-{c['id']}">{html.escape(c['name'])}</a></li><li aria-current="page">{html.escape(b['short'])}</li></ol></div></nav>
<section class="phero book-hero">
  <div class="wrap book-top">
    <div class="book-shot"><img src="{cover(b)}" alt="غلاف كتاب {html.escape(b['title'])}" width="520" height="735"></div>
    <div class="book-info">
      <p class="eyebrow">{html.escape(c['name'])}</p>
      <h1>{html.escape(b['title'])}</h1>
      <p class="book-sub">{html.escape(b['subtitle'])}</p>
      {notice_box(b)}
      <dl class="book-specs">
        <div><dt>عدد الصفحات</dt><dd>{ar(b['pages'])} صفحة</dd></div>
        <div><dt>السلسلة</dt><dd>{series}</dd></div>
        <div><dt>الجهة المُعدة</dt><dd>{prep}</dd></div>
        <div><dt>تاريخ آخر تحديث</dt><dd>{upd}</dd></div>
        <div><dt>صيغة الملف</dt><dd>PDF — مقاس A4</dd></div>
        <div><dt>اللغة</dt><dd>العربية</dd></div>
      </dl>
      <div class="book-cta">
        <a class="btn btn-gold" href="{preview(b)}" target="_blank" rel="noopener">معاينة الكتاب</a>
        {cta_buy}
      </div>
      {price_line}
    </div>
  </div>
</section>

<section class="sec">
  <div class="wrap book-cols">
    <div class="book-main">
      <h2>عن الكتاب</h2>
      <p>{html.escape(b['desc'])}</p>
      <h2 class="topics-h">الموضوعات التي يتناولها</h2>
      <ul class="topics">{topics}</ul>
      <h2 class="topics-h">المعاينة</h2>
      <p>تقدر تفتح {ar(b.get('preview_pages', 8))} صفحات من الكتاب (الغلاف وأول صفحات من المواد والفهرس في الآخر) من غير تحميل النسخة الكاملة، وتشوف شكل الصفحات وطريقة عرض المواد. <a class="link-gold" href="{preview(b)}" target="_blank" rel="noopener">افتح المعاينة</a></p>
    </div>
    <aside class="buybox" id="buy" data-sku="ebook-{b['slug']}" data-title="{html.escape(b['title'])}" data-pages="{b['pages']}" data-price-egp="{b['price'] or ''}">
      <h3>طلب الكتاب</h3>
      {price_block}
      {ask_line}
      <ul class="buy-feats">
        <li>ملف PDF كامل — {ar(b['pages'])} صفحة</li>
        <li>يفتح على الموبايل والكمبيوتر ويُطبع</li>
        <li>تاريخ آخر تحديث: {upd}</li>
      </ul>
      <p class="buy-note">{note}</p>
    </aside>
  </div>
</section>

<section class="sec sec-draft">
  <div class="wrap">
    <div class="sec-head"><p class="eyebrow">من نفس المجموعة</p><h2>كتب قريبة من {html.escape(b['short'])}</h2></div>
    <div class="rel-grid">{rel}</div>
  </div>
</section>

<section class="ctaband">
  <div class="wrap ctaband-in">
    <div><h2>محتاج مساعدة في اختيار الكتاب؟</h2><p>اكتب موضوعك في سطرين على واتساب المكتب، ونقولك أنهي كتاب يغطيه.</p></div>
    <div class="ctaband-act">
      <a class="btn btn-gold" href="https://wa.me/201015748999" target="_blank" rel="noopener"><span>واتساب المكتب</span></a>
      <a class="btn btn-line" href="ebooks.html">كل الكتب</a>
    </div>
  </div>
</section>"""

    ld = [{
        "@context": "https://schema.org", "@type": "Book",
        "@id": BASE + pageurl(b) + "#book",
        "name": b['title'], "inLanguage": "ar",
        "numberOfPages": b['pages'], "bookFormat": "https://schema.org/EBook",
        "description": b['desc'],
        "image": BASE + cover(b),
        "author": {"@type": "Organization",
                   "name": "مكتب الأستاذة أمل يحيى للمحاماة والاستشارات القانونية", "url": BASE},
        "publisher": {"@id": BASE + "#legalservice"},
        "offers": {"@type": "Offer", "availability": "https://schema.org/PreOrder",
                   "priceCurrency": "EGP", "url": BASE + pageurl(b),
                   **({"price": b['price']} if b['price'] else {})}
    }]
    title = f"{b['short']} — {ar(b['pages'])} صفحة | المكتبة القانونية"
    raw = b['subtitle'] + ' — ' + b['desc']
    if len(raw) > 155:
        cut = raw[:155]
        cut = cut[:cut.rfind(' ')] if ' ' in cut else cut
        raw = cut.rstrip('،,. —') + '…'
    desc = raw
    out = page(title, desc, BASE + pageurl(b), main, image=cover(b), ld=ld)
    (SITE / pageurl(b)).write_text(out, 'utf-8')
    return pageurl(b)


if __name__ == '__main__':
    print(build_landing())
    for b in HIDDEN:
        f = SITE / pageurl(b)
        if f.exists():
            f.unlink()
            print('removed page', f.name)
    for b in BOOKS:
        print(build_book(b))
