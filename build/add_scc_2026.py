# -*- coding: utf-8 -*-
"""يضيف «أحكام المحكمة الدستورية العليا — دليل الدعاوى ٢٠٢٦» للمكتبة.

مفيش سعر معتمد: حالة pending (السعر يُعلن قريبًا + زرار الطلب معطّل).
المعاينة بتتعمل في build/mk_previews.py بالقاعدة الجديدة.
"""
import json, pathlib, subprocess

SITE = pathlib.Path(__file__).resolve().parent.parent
DL = pathlib.Path('/downloads')
J = SITE / 'build/ebooks.json'
D = json.loads(J.read_text('utf-8'))

BOOK = dict(
    slug='scc-cases-2026',
    pdf='أحكام المحكمة الدستورية العليا — دليل الدعاوى ٢٠٢٦-eb5a9889.pdf',
    title='أحكام المحكمة الدستورية العليا — دليل الدعاوى ٢٠٢٦',
    short='أحكام الدستورية العليا ٢٠٢٦',
    cat='dustour', pages=22,
    subtitle='٩٩ حكمًا — رقم الدعوى والسنة القضائية وتاريخ الجلسة والنص المطعون فيه',
    desc='دليل عملي لأحكام المحكمة الدستورية العليا الصادرة سنة ٢٠٢٦: ٩٩ حكمًا من فبراير إلى سبتمبر، مرتبة تاريخيًا، ولكل حكم رقم الدعوى وسنتها القضائية وتاريخ الجلسة والنص المطعون فيه — بلا منطوق. كل حكم قوبل فردًا على البوابة الرسمية للمحكمة (sccourt.gov.eg)، وما لم يكتمل التحقق منه مذكور صريحًا في صفحة «حدود التحقق» بدل أن يُستكمل بشيء من خارج المصادر. الكتاب يفتح من الفهرس على أي دعوى برقمها، ويفيد في تتبع اتجاه المحكمة في نص معين قبل الطعن عليه.',
    topics=[
        'الدعاوى الدستورية سنة ٢٠٢٦ مرتبة تاريخيًا: رقم الدعوى وسنتها القضائية وتاريخ الجلسة',
        'النص المطعون فيه لكل حكم، مادة بمادة كما ورد في الدعوى',
        'التحقق الفردي لكل حكم على البوابة الرسمية للمحكمة الدستورية العليا',
        'حدود التحقق: ما لم يكتمل التحقق منه مذكور صريحًا ولا يُستكمل من خارج المصادر',
        'الفهرس الموضوعي للدعاوى والوصول إلى أي حكم برقمه',
        'الاستخدام العملي: تتبع اتجاه المحكمة في نص معين قبل الطعن عليه',
    ])

slug = BOOK['slug']
D['books'] = [b for b in D['books'] if b['slug'] != slug]
pos = next(i for i, b in enumerate(D['books']) if b['slug'] == 'dustoor-2014') + 1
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

# mapping for check_pages.py + mk_previews.py
cp = SITE / 'build/check_pages.py'
s = cp.read_text('utf-8')
if slug not in s:
    anchor = "    'amlak-dawla-168': 'قانون التصرف في أملاك الدولة الخاصة — قانون ١٦٨ لسنة ٢٠٢٥-632c396b.pdf',\n"
    assert anchor in s
    s = s.replace(anchor, anchor + f"    '{slug}': '{BOOK['pdf']}',\n")
    cp.write_text(s, 'utf-8')
    print('mapping added')
