# -*- coding: utf-8 -*-
"""يضيف «مبادئ محكمة النقض — دليل المبادئ وأرقام الطعون» للمكتبة.

مفيش سعر معتمد: حالة pending (السعر يُعلن قريبًا + زرار الطلب معطّل).
المعاينة بتتعمل في build/mk_previews.py بالقاعدة الجديدة.
"""
import json, pathlib, subprocess

SITE = pathlib.Path(__file__).resolve().parent.parent
DL = pathlib.Path('/downloads')
J = SITE / 'build/ebooks.json'
D = json.loads(J.read_text('utf-8'))

BOOK = dict(
    slug='naqd-mabadi',
    pdf='مبادئ محكمة النقض — دليل المبادئ وأرقام الطعون-25aa11b8.pdf',
    title='مبادئ محكمة النقض — دليل المبادئ وأرقام الطعون',
    short='مبادئ النقض — دليل الوصول',
    cat='murafaat', pages=102,
    subtitle='٦٩٤ مبدأً — العنوان ورقم الطعن وتاريخ الجلسة والدائرة ورقم القاعدة',
    desc='دليل وصول إلى مبادئ محكمة النقض: ٦٩٤ مبدأً، ولكل مبدأ عنوانه ورقم الطعن وسنته القضائية وتاريخ الجلسة والدائرة ورقم القاعدة وسنة المكتب الفني، مرتبة بالدوائر (المدنية والجنائية وغيرها) مع فهرس. الكتاب دليل وصول لا مجموعة نصوص: نص المبدأ الكامل غير منشور فيه لأن الموقع الرسمي لمحكمة النقض يحتاج اشتراكًا، وهذا مذكور صريحًا في «حدود التحقق» مع كل ما لم يكتمل التحقق منه. يفيد في الوصول السريع إلى رقم الطعن والقاعدة قبل الرجوع إلى النص على موقع المحكمة أو في الطعون الأصلية.',
    topics=[
        'المبادئ المدنية: التأمين والعقود والمسؤولية والأسباب الجديدة للطعن',
        'المبادئ الجنائية والدوائر الأخرى كما وردت في الدليل',
        'لكل مبدأ: العنوان ورقم الطعن وسنته القضائية وتاريخ الجلسة والدائرة',
        'رقم القاعدة وسنة المكتب الفني للوصول إلى النص على موقع المحكمة',
        'الترتيب بالدوائر مع فهرس للوصول إلى أي مبدأ',
        'حدود التحقق: ما لم يكتمل التحقق منه مذكور صريحًا ولا يُستكمل من خارج المصادر',
    ])

slug = BOOK['slug']
D['books'] = [b for b in D['books'] if b['slug'] != slug]
pos = next(i for i, b in enumerate(D['books']) if b['slug'] == 'murafaat-13') + 1
e = {k: v for k, v in BOOK.items() if k != 'pdf'}
e['series'] = 'library'
e['price'] = None
e['pending'] = True
e['updated'] = '١٦ ديسمبر ٢٠٢٦'
e['prepared'] = 'مكتب الأستاذة أمل يحيى للمحاماة والاستشارات القانونية — من إعداد المكتب'
D['books'].insert(pos, e)
J.write_text(json.dumps(D, ensure_ascii=False, indent=1) + '\n', 'utf-8')
print('books now', len(D['books']))

src = DL / BOOK['pdf']
assert src.exists(), src
cov = SITE / 'assets/ebooks/covers' / f"{slug}.jpg"
subprocess.run(['pdftoppm', '-f', '1', '-l', '1', '-r', '150', '-jpeg', '-singlefile', str(src), '/tmp/cov'], check=True)
subprocess.run(['magick', '/tmp/cov.jpg', '-resize', '520x', '-strip', '-quality', '84', str(cov)], check=True)
print('cover', cov.stat().st_size // 1024, 'KB')

cp = SITE / 'build/check_pages.py'
s = cp.read_text('utf-8')
if slug not in s:
    anchor = "    'scc-cases-2026': 'أحكام المحكمة الدستورية العليا — دليل الدعاوى ٢٠٢٦-eb5a9889.pdf',\n"
    assert anchor in s
    cp.write_text(s.replace(anchor, anchor + f"    '{slug}': '{BOOK['pdf']}',\n"), 'utf-8')
    print('mapping added')
