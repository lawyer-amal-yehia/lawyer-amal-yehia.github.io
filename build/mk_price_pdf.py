# -*- coding: utf-8 -*-
import json, html, pathlib
def ar(n):
    return str(n).translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩'))
D = json.loads(pathlib.Path(__file__).with_name('ebooks.json').read_text('utf-8'))
cats = {c['id']: c['name'] for c in D['categories']}
books = D['books']
paid = [b for b in books if b['price']]
total = sum(b['price'] for b in paid)
pages = sum(b['pages'] for b in paid)

rows = []
for i, b in enumerate(paid, 1):
    rows.append(f"""<tr>
  <td class="n">{i}</td>
  <td class="bk"><strong>{html.escape(b['title'])}</strong><span class="why">{html.escape(b['why'])}</span></td>
  <td class="pg">{ar(b['pages'])}</td>
  <td class="cat">{html.escape(cats[b['cat']])}</td>
  <td class="pr">{ar(b['price'])}</td>
</tr>""")

doc = f"""<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<title>قائمة أسعار المكتبة القانونية الإلكترونية</title>
<link rel="stylesheet" href="assets/fonts/fonts.css">
<style>
@page {{ size: A4; margin: 11mm 11mm 12mm; }}
* {{ box-sizing: border-box; }}
body {{ margin:0; font:400 10.5pt/1.6 'Cairo',sans-serif; color:#211d18; background:#faf6ee; -webkit-print-color-adjust:exact; print-color-adjust:exact; }}
.head {{ background:#0a0a0b; color:#efe9dd; padding:16mm 12mm 12mm; border-bottom:3px solid #c9a44c; }}
.head .of {{ font:700 10pt/1.4 'Cairo',sans-serif; letter-spacing:.02em; color:#c9a44c; }}
.head .of small {{ display:block; font-weight:400; color:#ab9f8b; letter-spacing:.08em; font-size:8.4pt; margin-top:2mm; }}
.head h1 {{ font:700 24pt/1.25 'Amiri',serif; margin:7mm 0 3mm; color:#fff; }}
.head h1 em {{ font-style:normal; color:#e8d39a; }}
.head .sub {{ color:#d7cfc0; font-size:10pt; margin:0; }}
.meta {{ display:flex; gap:6mm; justify-content:space-between; padding:6mm 2mm 0; font-size:9pt; color:#6c6357; }}
.meta b {{ color:#211d18; }}
table {{ width:100%; border-collapse:collapse; margin-top:4mm; }}
thead th {{ background:#f1e7d4; color:#816320; font:700 8.6pt/1.2 'Cairo',sans-serif; text-align:right; padding:3mm 2.5mm; border-bottom:1.5px solid #c9a44c; }}
thead th.c {{ text-align:center; }}
tbody td {{ padding:2.3mm 2.5mm; border-bottom:1px solid #e3d9c6; vertical-align:top; }}
tbody tr:nth-child(even) td {{ background:#fdfaf3; }}
td.n {{ width:7mm; color:#a89a80; font-size:9pt; text-align:center; padding-top:2.8mm; }}
td.bk strong {{ display:block; font:700 10.4pt/1.45 'Cairo',sans-serif; color:#211d18; }}
td.bk .why {{ display:block; color:#6c6357; font-size:8.6pt; line-height:1.55; margin-top:1.2mm; }}
td.pg {{ width:15mm; text-align:center; font-weight:600; white-space:nowrap; }}
td.cat {{ width:34mm; font-size:8.8pt; color:#6c6357; }}
td.pr {{ width:20mm; text-align:center; font:700 13pt/1.2 'Amiri',serif; color:#816320; white-space:nowrap; }}
td.pr small {{ display:block; font:400 7.4pt/1 'Cairo',sans-serif; color:#a89a80; }}
.free td {{ background:#f1e7d4 !important; }}
.free td.pr {{ color:#6c6357; font-size:10pt; }}
.total {{ margin-top:5mm; background:#0a0a0b; color:#efe9dd; padding:7mm 8mm; display:flex; justify-content:space-between; align-items:center; gap:6mm; }}
.total .lbl {{ font-size:9.4pt; line-height:1.6; color:#ab9f8b; }}
.total .lbl b {{ display:block; color:#fff; font:700 12pt/1.4 'Amiri',serif; }}
.total .amt {{ font:700 22pt/1 'Amiri',serif; color:#e8d39a; white-space:nowrap; }}
.total .amt small {{ font:400 8.6pt/1 'Cairo',sans-serif; color:#ab9f8b; display:block; text-align:center; margin-top:1.5mm; }}
.note {{ margin-top:4mm; font-size:8.6pt; line-height:1.75; color:#6c6357; border-inline-start:2px solid #c9a44c; padding-inline-start:4mm; }}
.foot {{ margin-top:4mm; padding-top:3mm; border-top:1px solid #e3d9c6; display:flex; justify-content:space-between; font-size:8pt; color:#a89a80; }}
</style></head><body>
<div class="head">
  <div class="of">مكتب الأستاذة أمل يحيى للمحاماة والاستشارات القانونية
    <small>المحامية بالاستئناف العالي ومجلس الدولة — المكتبة القانونية المصرية</small></div>
  <h1>قائمة الأسعار المقترحة<br><em>المكتبة القانونية الإلكترونية</em></h1>
  <p class="sub">ثمانية عشر كتابًا في القانون المصري، نصوصًا رسمية منسّقة ومُوثّقة وشروحًا عملية من إعداد المكتب.</p>
</div>
<div class="meta">
  <span><b>التاريخ:</b> {D['updated']}</span>
  <span><b>الكتب:</b> ١٨ كتابًا — {ar(pages)} صفحة</span>
  <span><b>العملة:</b> الجنيه المصري</span>
  <span><b>الحالة:</b> مقترح للموافقة — غير منشور على الموقع</span>
</div>
<table>
  <thead><tr>
    <th style="width:7mm"></th>
    <th>الكتاب والمبرر</th>
    <th class="c" style="width:15mm">الصفحات</th>
    <th style="width:34mm">المجموعة</th>
    <th class="c" style="width:20mm">السعر</th>
  </tr></thead>
  <tbody>
  {''.join(rows)}
  <tr class="free">
    <td class="n">—</td>
    <td class="bk"><strong>فهرس المكتبة — دليل القارئ إلى السلسلة</strong><span class="why">دليل تعريفي بالسلسلة، مش كتاب للبيع: يُتاح للتحميل مجانًا على صفحة المكتبة.</span></td>
    <td class="pg">٧</td>
    <td class="cat">دليل السلسلة</td>
    <td class="pr">مجانًا</td>
  </tr>
  </tbody>
</table>
<div class="total">
  <div class="lbl"><b>إجمالي الإيراد لو اتباعت نسخة واحدة من كل كتاب</b>١٨ كتابًا × نسخة واحدة، بسعر القائمة أعلاه، والفهرس مجانًا.</div>
  <div class="amt">{ar(total)}<small>جنيهًا مصريًا</small></div>
</div>
<div class="note">الأسعار مقترحة للموافقة، ولم تُنشر على الموقع. صفحة كل كتاب تعرض الآن «السعر يُعلن قريبًا» وزر الشراء معطّل حتى اعتماد القائمة. سلّم التسعير مبني على عدد الصفحات، وشمول المحتوى، والقيمة العملية للمحامي، وتميّز الكتاب عن المتاح مجانًا، وجودة الإعداد والتوثيق، وحداثة التشريعات.</div>
<div class="foot"><span>مكتب الأستاذة أمل يحيى للمحاماة والاستشارات القانونية</span><span>lawyer-amal-yehia.github.io</span></div>
</body></html>"""
out = pathlib.Path(__file__).with_name('price.html')
out.write_text(doc, 'utf-8')
print(out)
