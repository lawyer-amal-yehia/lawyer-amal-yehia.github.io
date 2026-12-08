# -*- coding: utf-8 -*-
"""Covers + 8-page previews for the e-library."""
import json, pathlib, subprocess, re
SITE = pathlib.Path(__file__).resolve().parent.parent
D = json.loads((SITE/'build/ebooks.json').read_text('utf-8'))
DL = pathlib.Path('/downloads')
pdfs = {p.name: p for p in DL.glob('*.pdf')}
KEY = [("الجمارك","jamarik-askari-ijar"),("المجلد الثاني","madani-mujallad-2-1"),("نسخة مصححة","madani-mujallad-1"),
       ("المواريث","mawarith"),("دستور","dustoor-2014"),("فهرس المكتبة","fihris-maktaba"),("الأحوال الشخصية","ahwal-shakhsiya"),
       ("الإثبات","ithbat-25"),("الإجراءات الجنائية","ijraat-jinaiya-150"),("التجارة","tijara-17"),("التحكيم","tahkim-27"),
       ("التصالح","tasaluh-17"),("الشركات","sharikat-159"),("العقوبات","uqubat-58"),("العمل","amal-taaminat"),
       ("قانون المدني","madani-131"),("المرافعات","murafaat-13"),("تقنية المعلومات","jaraim-tiqniyat-175"),("محاكم الأسرة","mahakim-osra-10")]
mapping = {}
for name, path in pdfs.items():
    if name.startswith('قائمة أسعار'): continue
    for k, slug in KEY:
        if k in name:
            mapping[slug] = path
            break
missing = [b['slug'] for b in D['books'] if b['slug'] not in mapping]
print('missing:', missing, 'mapped:', len(mapping))
for b in D['books']:
    src = mapping[b['slug']]
    cov = SITE/'assets/ebooks/covers'/f"{b['slug']}.jpg"
    subprocess.run(['pdftoppm','-f','1','-l','1','-r','150','-jpeg','-singlefile',str(src),'/tmp/cov'],check=True)
    subprocess.run(['magick','/tmp/cov.jpg','-resize','520x','-strip','-quality','84',str(cov)],check=True)
    # preview: first 8 pages (whole book if shorter)
    pages = min(8, b['pages'])
    prev = SITE/'assets/ebooks/preview'/f"{b['slug']}.pdf"
    subprocess.run(['qpdf','--empty','--pages',str(src),f'1-{pages}','--',str(prev)],check=True)
    print(b['slug'], b['pages'], pages, cov.stat().st_size//1024, 'KB', prev.stat().st_size//1024,'KB')
