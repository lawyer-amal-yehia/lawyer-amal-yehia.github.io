# -*- coding: utf-8 -*-
"""Insert templates from data/*.json into templates.html (idempotent) and copy built files.
Usage: python3 add_to_site.py <site_root> <out_dir> data/x.json ...
Rows go at the end of the group «المدني والتجاري» of their category; counts are recomputed."""
import json, re, sys, shutil, os
root, out, *files = sys.argv[1:]
h = open(os.path.join(root, 'templates.html'), encoding='utf-8').read()
items = []
for f in files:
    items += json.load(open(f, encoding='utf-8'))
ROW = '''<li class="tpl-row">
          <span class="tpl-name">{name}</span>
          <span class="tpl-dl"><a class="tpl-btn" href="assets/templates/{dir}/{slug}.docx" download="{name}.docx">{svg}<span>وورد</span></a><a class="tpl-btn tpl-btn-line" href="assets/templates/{dir}/{slug}.pdf" download="{name}.pdf">{svg}<span>PDF</span></a></span>
        </li>'''
svg = re.search(r'<a class="tpl-btn" href="[^"]*"[^>]*>(<svg.*?</svg>)', h, re.S).group(1)
GROUP = {'claims': 'صحف الدعاوى', 'memos': 'المذكرات القانونية', 'execution': 'طلبات التنفيذ والإشكالات والاعتراضات', 'orders': 'الأوامر على العرائض'}
ids = {'claims': 'cat-claims', 'memos': 'cat-memos', 'notices': 'cat-notices', 'execution': 'cat-execution', 'orders': 'cat-orders'}
added = 0
for t in items:
    if 'assets/templates/%s/%s.docx' % (t['dir'], t['slug']) in h:
        continue
    cid = ids[t['cat']]
    a = h.index('id="%s"' % cid)
    nxt = [h.index('id="%s"' % i) for i in ids.values() if h.index('id="%s"' % i) > a]
    b = min(nxt) if nxt else h.index('</section>', a)
    seg = h[a:b]
    g = seg.index('<h2 class="tpl-h">المدني والتجاري</h2>')
    end = seg.index('</ul>', g)
    row = ROW.format(name=t['name'], dir=t['dir'], slug=t['slug'], svg=svg)
    seg = seg[:end] + '</li>' if False else seg
    # last </li> before </ul>
    li_end = seg.rindex('</li>', g, end) + len('</li>')
    seg = seg[:li_end] + row.replace('<li class="tpl-row">', '<li class="tpl-row">', 1).join(['', '']) if False else seg
    seg = seg[:li_end] + '<li class="tpl-row">' + row[len('<li class="tpl-row">'):] + seg[li_end:]
    h = h[:a] + seg + h[b:]
    for ext in ('docx', 'pdf'):
        d = os.path.join(root, 'assets/templates', t['dir']); os.makedirs(d, exist_ok=True)
        shutil.copy(os.path.join(out, t['dir'], t['slug'] + '.' + ext), d)
    added += 1
# recount
for cid in ids.values():
    a = h.index('id="%s"' % cid)
    nxt = [h.index('id="%s"' % i) for i in ids.values() if h.index('id="%s"' % i) > a]
    b = min(nxt) if nxt else h.index('</section>', a)
    n = h[a:b].count('<li class="tpl-row">')
    h = h[:a] + re.sub(r'(<span class="tpl-cat-n">)\d+(</span>)', r'\g<1>%d\g<2>' % n, h[a:b], count=1) + h[b:]
open(os.path.join(root, 'templates.html'), 'w', encoding='utf-8').write(h)
print('added', added, 'total rows', h.count('<li class="tpl-row">'))
