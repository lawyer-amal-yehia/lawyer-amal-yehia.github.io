# -*- coding: utf-8 -*-
"""يضيف كتاب «التصرف في أملاك الدولة الخاصة — ١٦٨ لسنة ٢٠٢٥» للمكتبة (غلاف + معاينة + بيانات).

الكتاب معتمد من وكيل المكتبة. مفيش سعر معتمد، فبندخله بحالة pending
(السعر يُعلن قريبًا + زرار الطلب معطّل).
"""
import json, pathlib, subprocess

SITE = pathlib.Path(__file__).resolve().parent.parent
DL = pathlib.Path('/downloads')
J = SITE / 'build/ebooks.json'
D = json.loads(J.read_text('utf-8'))

BOOKS = [
    dict(
        slug='amlak-dawla-168',
        pdf='قانون التصرف في أملاك الدولة الخاصة — قانون ١٦٨ لسنة ٢٠٢٥-632c396b.pdf',
        title='التصرف في أملاك الدولة الخاصة — قانون رقم ١٦٨ لسنة ٢٠٢٥',
        short='التصرف في أملاك الدولة ١٦٨/٢٠٢٥',
        cat='idariya', pages=12,
        subtitle='النص الكامل، مادة بمادة، مع القانون المرافق',
        desc='النص الكامل للقانون رقم ١٦٨ لسنة ٢٠٢٥ بإصدار قانون بعض قواعد وإجراءات التصرف في أملاك الدولة الخاصة لواضعي اليد، ومعه القانون المرافق مادة بمادة: مواد الإصدار الأربع (النفاذ وإحالة طلبات التقنين والتظلمات المقدمة وفق القانون ١٤٤ لسنة ٢٠١٧، وإلغاؤه، واللائحة التنفيذية، والنشر)، ثم أربع عشرة مادة في قواعد التصرف وإجراءاته: الجهة الإدارية المختصة وإزالة التعديات، وطلبات التقنين ومددها ورسم فحصها، وتفويض المحافظ، ولجان الفحص والبت والتظلمات، والمقنن المائي، وشرط استخدام الأرض، وحظر التصرف قبل سداد الثمن، وحصيلة التصرف وتوزيعها، ومقابل الانتفاع، وانقضاء الدعوى الجنائية، والعقوبات وتقارير المتابعة. الكتاب يفتح من الفهرس على أي مادة برقمها، ويصلح للاستشهاد في المذكرات وللمراجعة السريعة في طلبات التقنين.',
        topics=[
            'مواد الإصدار: نفاذ القانون وإحالة طلبات التقنين والتظلمات المقدمة وفق القانون ١٤٤/٢٠١٧',
            'إلغاء القانون ١٤٤ لسنة ٢٠١٧ واللائحة التنفيذية والنشر',
            'الجهة الإدارية المختصة وإزالة التعديات والتصرف بالاتفاق المباشر',
            'طلبات التقنين: الميعاد ورسم الفحص وتفويض المحافظ',
            'لجان الفحص والبت والتظلمات والمقنن المائي',
            'شرط استخدام الأرض وحظر التصرف قبل سداد الثمن',
            'حصيلة التصرف ومقابل الانتفاع وانقضاء الدعوى الجنائية والعقوبات',
        ]),
]

# ---- books
slugs = {b['slug'] for b in BOOKS}
D['books'] = [b for b in D['books'] if b['slug'] not in slugs]
pos = next(i for i, b in enumerate(D['books']) if b['slug'] == 'tasaluh-17') + 1
entries = []
for b in BOOKS:
    e = {k: v for k, v in b.items() if k != 'pdf'}
    e['series'] = 'codes'
    e['price'] = None
    e['pending'] = True
    e['updated'] = '١٦ ديسمبر ٢٠٢٦'
    e['prepared'] = 'مكتب الأستاذة أمل يحيى للمحاماة والاستشارات القانونية — من إعداد المكتب'
    entries.append(e)
D['books'][pos:pos] = entries
J.write_text(json.dumps(D, ensure_ascii=False, indent=1) + '\n', 'utf-8')
print('books now', len(D['books']))

# ---- covers + previews
for b in BOOKS:
    src = DL / b['pdf']
    assert src.exists(), src
    cov = SITE / 'assets/ebooks/covers' / f"{b['slug']}.jpg"
    subprocess.run(['pdftoppm', '-f', '1', '-l', '1', '-r', '150', '-jpeg', '-singlefile', str(src), '/tmp/cov'], check=True)
    subprocess.run(['magick', '/tmp/cov.jpg', '-resize', '520x', '-strip', '-quality', '84', str(cov)], check=True)
    prev = SITE / 'assets/ebooks/preview' / f"{b['slug']}.pdf"
    subprocess.run(['qpdf', '--empty', '--pages', str(src), '1-8', '--', str(prev)], check=True)
    print(b['slug'], b['pages'], cov.stat().st_size // 1024, 'KB cover,', prev.stat().st_size // 1024, 'KB preview')
