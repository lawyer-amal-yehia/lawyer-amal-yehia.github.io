# -*- coding: utf-8 -*-
import json, pathlib, subprocess, html
SITE = pathlib.Path(__file__).resolve().parent.parent
D = json.loads((SITE/'build/ebooks.json').read_text('utf-8'))
AR = str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩')
def ar(n): return str(n).translate(AR)
paid = [b for b in D['books'] if b['price']]
pages = []
for b in paid:
    pages.append(f"""<section class="p"><div class="in">
  <p class="of">مكتب الأستاذة أمل يحيى للمحاماة والاستشارات القانونية</p>
  <h1>نسخة معاينة</h1>
  <p class="t">{html.escape(b['title'])}</p>
  <p class="d">هذه أول ٨ صفحات من الكتاب. النسخة الكاملة <b>{ar(b['pages'])} صفحة</b>، وتُطلب من صفحة الكتاب على موقع المكتب.</p>
  <p class="u">lawyer-amal-yehia.github.io</p>
</div></section>""")
doc = """<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<link rel="stylesheet" href="assets/fonts/fonts.css"><style>
@page{size:A4;margin:0}
*{box-sizing:border-box}
body{margin:0;font-family:'Cairo',sans-serif;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.p{page-break-after:always;height:297mm;display:flex;align-items:center;justify-content:center;background:#faf6ee}
.p:last-child{page-break-after:auto}
.in{width:150mm;text-align:center;border:1px solid rgba(201,164,76,.55);padding:26mm 18mm;background:#fff}
.of{font:700 9pt/1.5 'Cairo',sans-serif;color:#816320;margin:0 0 14mm;letter-spacing:.02em}
h1{font:700 26pt/1.2 'Amiri',serif;color:#0a0a0b;margin:0 0 8mm}
h1::after{content:"";display:block;width:22mm;height:2px;background:#c9a44c;margin:6mm auto 0}
.t{font:700 14pt/1.6 'Amiri',serif;color:#211d18;margin:0 0 10mm}
.d{font:400 10.5pt/1.9 'Cairo',sans-serif;color:#6c6357;margin:0 0 14mm}
.d b{color:#211d18}
.u{font:400 8.5pt/1 'Cairo',sans-serif;color:#a89a80;letter-spacing:.06em;margin:0}
</style></head><body>""" + ''.join(pages) + "</body></html>"
out = SITE/'build/preview-note.html'; out.write_text(doc,'utf-8')
print(len(paid), out)
