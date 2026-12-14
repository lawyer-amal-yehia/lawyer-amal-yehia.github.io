# -*- coding: utf-8 -*-
"""يضيف لينك المكتبة الإلكترونية لكل صفحات الموقع + يحدّث الخريطة والـSW."""
import json, pathlib, re

SITE = pathlib.Path(__file__).resolve().parent.parent
D = json.loads((SITE / 'build/ebooks.json').read_text('utf-8'))
NEW_NAV = '<a href="library.html">المكتبة</a><a href="ebooks.html">المكتبة الإلكترونية</a>'
NEW_NAV_CUR = '<a href="library.html" aria-current="page">المكتبة</a><a href="ebooks.html">المكتبة الإلكترونية</a>'
ADDED = '<a href="ebooks.html">المكتبة الإلكترونية</a>'
FOOT_OLD = '<li><a href="library.html">المكتبة القانونية والمقالات</a></li>'
FOOT_NEW = FOOT_OLD + '<li><a href="ebooks.html">المكتبة القانونية الإلكترونية (كتب)</a></li>'

new_pages = {'ebooks.html'} | {f"ebook-{b['slug']}.html" for b in D['books']}
changed, skipped = [], []
for p in sorted(SITE.glob('*.html')):
    if p.name in new_pages:
        continue
    s = p.read_text('utf-8')
    o = s
    if ADDED not in s:
        s = s.replace('<a href="library.html" aria-current="page">المكتبة</a>', NEW_NAV_CUR, 1)
        s = s.replace('<a href="library.html">المكتبة</a>', NEW_NAV, 1)
        s = s.replace(FOOT_OLD, FOOT_NEW, 1)
    if s != o:
        p.write_text(s, 'utf-8')
        changed.append(p.name)
    else:
        skipped.append(p.name)
print('changed', len(changed), changed)
print('unchanged', len(skipped), skipped)

sm = SITE / 'sitemap.xml'
s = sm.read_text('utf-8')
urls = ['ebooks.html'] + [f"ebook-{b['slug']}.html" for b in D['books'] if not b.get('hidden')]
import re as _re
locs = _re.findall(r'<loc>([^<]+)</loc>', s)
locs = [u for u in locs if not u.endswith('.html') or (SITE / u.rsplit('/', 1)[-1]).exists()]
order, seen = [], set()
for u in locs:
    if u not in seen:
        seen.add(u); order.append(u)
for u in urls:
    full = 'https://lawyer-amal-yehia.github.io/' + u
    if full not in seen:
        seen.add(full); order.append(full)
head = s.split('<urlset', 1)[0]
open_tag = '<urlset' + s.split('<urlset', 1)[1].split('>', 1)[0] + '>'
import subprocess as _sp


def _lastmod(u):
    """تاريخ آخر تعديل حقيقي للصفحة من git (بدل تاريخ ثابت للكل)."""
    fname = u.rstrip('/').rsplit('/', 1)[-1] or 'index.html'
    if not fname.endswith('.html'):
        return '2026-12-14'
    try:
        out = _sp.run(['git', '-C', str(SITE), 'log', '-1', '--format=%cs', '--', fname],
                      capture_output=True, text=True).stdout.strip()
    except Exception:
        out = ''
    return out or '2026-12-14'


body = ''.join(f'  <url><loc>{u}</loc><lastmod>{_lastmod(u)}</lastmod></url>\n' for u in order)
sm.write_text(head + open_tag + '\n' + body + '</urlset>\n', 'utf-8')
print('sitemap urls', len(order))

sw = SITE / 'sw.js'
s = sw.read_text('utf-8')
s = s.replace("const VERSION = '20261208-seo7';", "const VERSION = '20261208-ebooks1';")
if '"ebooks.html"' not in s:
    s = s.replace('  "library.html",', '  "library.html",\n  "ebooks.html",')
sw.write_text(s, 'utf-8')
print('sw version', re.search(r"VERSION = '([^']+)'", s).group(1))
