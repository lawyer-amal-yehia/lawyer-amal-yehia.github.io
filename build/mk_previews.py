# -*- coding: utf-8 -*-
"""يعيد بناء معاينات كل كتب المكتبة بقاعدة المعاينة الجديدة.

القاعدة (من وكيل المكتبة):
- المعاينة = الغلاف + أول صفحات من المواد + الفهرس آخر صفحة.
- بحد أقصى ٣٠٪ من صفحات الكتاب (وبسقف عملي ١٢ صفحة عشان الكتب الكبيرة
  ما تديش عشرات الصفحات ببلاش)، وبحد أدنى ٣ صفحات.
- الكتب القصيرة (أقل من ١٥ صفحة): ٣ صفحات بس (غلاف + صفحة مواد + الفهرس).
- آخر صفحة في المعاينة عليها سطر: «النسخة الكاملة — N صفحة — تُسلَّم على واتساب بعد الدفع».
"""
import json, pathlib, re, subprocess, tempfile

SITE = pathlib.Path(__file__).resolve().parent.parent
DL = pathlib.Path('/downloads')
J = SITE / 'build/ebooks.json'
PREV = SITE / 'assets/ebooks/preview'
D = json.loads(J.read_text('utf-8'))
M = dict(re.findall(r"'([a-z0-9\-]+)': '([^']+\.pdf)'", (SITE / 'build/check_pages.py').read_text('utf-8')))

STAMP_HTML = """<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<style>
@page {{ size: 594.96pt 841.92pt; margin: 0; }}
html,body {{ margin:0; padding:0; }}
.band {{ position:absolute; left:0; right:0; bottom:0; height:34pt;
        background:#0e0e0e; border-top:1.6pt solid #c8a34a;
        display:flex; align-items:center; justify-content:center; }}
.band span {{ font-family:'Noto Naskh Arabic', serif; font-size:9.5pt; color:#f3efe6; letter-spacing:0; }}
.band b {{ color:#d9b45c; font-weight:700; }}
</style></head><body>
<div class="band"><span>النسخة الكاملة — <b>{n} صفحة</b> — تُسلَّم على واتساب بعد الدفع</span></div>
</body></html>"""


def text_pages(pdf):
    out = subprocess.run(['pdftotext', '-layout', str(pdf), '-'], capture_output=True, text=True).stdout
    return out.split('\f')


def ar_digits(x):
    return str(x).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


def stamp_pdf(n, out):
    html = pathlib.Path(tempfile.mkdtemp()) / 'stamp.html'
    html.write_text(STAMP_HTML.format(n=ar_digits(n)), 'utf-8')
    subprocess.run(['google-chrome', '--headless=new', '--disable-gpu', '--no-sandbox',
                    '--no-pdf-header-footer', f'--print-to-pdf={out}', html.as_uri()],
                   check=True, capture_output=True)
    return pathlib.Path(out)


rows = []
for b in D['books']:
    slug = b['slug']
    if b.get('hidden'):
        continue
    src = DL / M[slug]
    N = b['pages']
    old_p = PREV / f'{slug}.pdf'
    old_n = '-'
    if old_p.exists():
        o = subprocess.run(['pdfinfo', str(old_p)], capture_output=True, text=True).stdout
        old_n = [l for l in o.splitlines() if l.startswith('Pages')][0].split()[-1]

    if b.get('price') == 0 or b.get('cat') == 'guide':
        # فهرس المكتبة مجاني أصلاً: المعاينة هي الكتاب كله
        subprocess.run(['qpdf', '--empty', '--pages', str(src), f'1-{N}', '--', str(old_p)], check=True)
        b['preview_pages'] = N
        rows.append((b['title'], N, old_n, str(N), 'مجاني — المعاينة الكتاب كله'))
        continue

    K = 3 if N < 15 else max(3, min(12, int(N * 0.30 + 0.5)))
    tp = text_pages(src)[:N]

    BIDI_ALL = dict.fromkeys(map(ord, '\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069'), None)
    FRONT = ('التحقق', 'ما لم يكتمل', 'دليل سريع', 'التعديلات والفروق', 'المصادر',
             'كيف تستخدم', 'جداول مرجعية', 'حالة القانون', 'حالة القانونين')

    def first_line(i):
        ls = [l.strip().translate(BIDI_ALL) for l in tp[i - 1].splitlines() if l.strip()]
        return ls[0] if ls else ''

    def art(i):
        return sum(1 for l in tp[i - 1].splitlines() if 'مادة' in l)

    def head_fehers(i):
        ls = [l.strip() for l in tp[i - 1].splitlines() if l.strip()][:3]
        return any('الفهرس' in l for l in ls)

    toc_like = {i for i in range(2, N + 1) if art(i) >= 10 or head_fehers(i)}
    has = [i for i in range(1, N + 1) if 'فهرس' in tp[i - 1]]
    back = [h for h in has if h > N * 0.6]
    if back:
        index_page = min(back)
    elif has:
        index_page = next((h for h in has if h > 1), has[0])
    else:
        index_page = N

    if N < 15:
        m = next((i for i in range(2, N + 1)
                  if i != index_page and i not in toc_like
                  and not first_line(i).startswith(FRONT)), None)
        if m is None:
            m = next(i for i in range(2, N + 1) if i != index_page)
        front = [1, m]
    else:
        start = next((i for i in range(2, N + 1) if i not in toc_like), 2)
        front = [1]
        i = start
        while len(front) < K - 1 and i <= N:
            if (i != index_page and i not in toc_like
                    and not first_line(i).startswith(FRONT)):
                front.append(i)
            i += 1

    pages = front + [index_page]
    tmp = pathlib.Path(tempfile.mkdtemp()) / 'p.pdf'
    spec = ','.join(str(p) for p in pages)
    subprocess.run(['qpdf', '--empty', '--pages', str(src), spec, '--', str(tmp)], check=True)

    import pikepdf
    st = stamp_pdf(N, tmp.parent / 'stamp.pdf')
    with pikepdf.open(tmp) as pdf, pikepdf.open(st) as sp:
        pdf.pages[-1].add_overlay(sp.pages[0])
        pdf.save(str(old_p))
    b['preview_pages'] = len(pages)
    rows.append((b['title'], N, old_n, str(len(pages)), ' / '.join(map(str, pages))))

J.write_text(json.dumps(D, ensure_ascii=False, indent=1) + '\n', 'utf-8')
for r in rows:
    print(f"{r[0][:52]:54} book={r[1]:4} old={r[2]:>3} new={r[3]:>3}  pages[{r[4]}]")
