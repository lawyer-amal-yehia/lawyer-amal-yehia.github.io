# -*- coding: utf-8 -*-
"""يقارن عدد الصفحات المكتوب في بيانات المكتبة بعدد صفحات ملف الـPDF الفعلي."""
import json, subprocess, pathlib

D = json.load(open('build/ebooks.json', encoding='utf-8'))
M = {
    'dustoor-2014': 'دستور ٢٠١٤ المعدل ٢٠١٩-a28cd501.pdf',
    'madani-131': 'قانون المدني ١٣١ لسنة ١٩٤٨-8e1a103b.pdf',
    'tijara-17': 'قانون التجارة ١٧ لسنة ١٩٩٩-b6627fe6.pdf',
    'sharikat-159': 'قانون الشركات ١٥٩ لسنة ١٩٨١ ولائحته-f863497b.pdf',
    'tahkim-27': 'قانون التحكيم ٢٧ لسنة ١٩٩٤-8d0d72e0.pdf',
    'jamarik-askari-ijar': 'الجمارك والقضاء العسكري وإيجار الأماكن-bedb1018.pdf',
    'amal-taaminat': 'قانون العمل والتأمينات-fae2db7e.pdf',
    'ahwal-shakhsiya': 'قانون الأحوال الشخصية-93510443.pdf',
    'mahakim-osra-10': 'قانون محاكم الأسرة ١٠ لسنة ٢٠٠٤-f4ff0861.pdf',
    'murafaat-13': 'قانون المرافعات ١٣ لسنة ١٩٦٨-9154b623.pdf',
    'ithbat-25': 'قانون الإثبات ٢٥ لسنة ١٩٦٨-92e959e3.pdf',
    'uqubat-58': 'قانون العقوبات ٥٨ لسنة ١٩٣٧-99ebbd94.pdf',
    'ijraat-jinaiya-150': 'قانون الإجراءات الجنائية ١٥٠ لسنة ١٩٥٠-f4d76e2e.pdf',
    'jaraim-tiqniyat-175': 'قانون جرائم تقنية المعلومات ١٧٥ لسنة ٢٠١٨-4efe9925.pdf',
    'tasaluh-17': 'قانون التصالح ١٧ لسنة ٢٠١٩-69e76639.pdf',
    'madani-mujallad-1': 'القانون المدني · نسخة مصححة ٨ ديسمبر ٢٠٢٦ - المكتبة القانونية المصرية-32a16997.pdf',
    'madani-mujallad-2-1': 'القانون المدني · المجلد الثاني · الجزء الأول - المكتبة القانونية المصرية-6e806ce2.pdf',
    'madani-mujallad-2-2': 'القانون المدني · المجلد الثاني · الجزء الثاني - نسخة ٨ ديسمبر ٢٠٢٦-49027253.pdf',
    'fihris-maktaba': 'فهرس المكتبة - المكتبة القانونية المصرية-a28ce399.pdf',
    'mawarith': 'المواريث - شرح عملي-510d46e4.pdf',
    'mudhakirat-madani': 'مذكرات-الدفاع-1-المدني-a02e6f7c-00238355.pdf',
    'mudhakirat-jinai': 'مذكرات-الدفاع-2-الجنائي-3370b800-266891d6.pdf',
    'mudhakirat-ahwal': 'مذكرات-الدفاع-3-الأحوال-الشخصية-مصحح2-d5a8b2bc-6a2ff7d3.pdf',
    'mudhakirat-majlis-dawla': 'مذكرات-الدفاع-4-مجلس-الدولة-مصحح2-0ec70c89-ec70aa02.pdf',
    'mudhakirat-naqd': 'مذكرات-الدفاع-5-الطعن-بالنقض-e6226518-49676931.pdf',
    'ithbat-25-sharh': 'شرح قانون الإثبات في المواد المدنية والتجارية · ٢٥ لسنة ١٩٦٨ · نسخة مصححة ١٠ ديسمبر ٢٠٢٦ للمراجعة - المكتبة القانونية المصرية-d9b520e9.pdf',
    'siyagh-uqud': 'صيغ-العقود-b9819c01-cfe0173a.pdf',
    'amlak-dawla-168': 'قانون التصرف في أملاك الدولة الخاصة — قانون ١٦٨ لسنة ٢٠٢٥-632c396b.pdf',
    'scc-cases-2026': 'أحكام المحكمة الدستورية العليا — دليل الدعاوى ٢٠٢٦-eb5a9889.pdf',
    'naqd-mabadi': 'مبادئ محكمة النقض — دليل المبادئ وأرقام الطعون-25aa11b8.pdf',
}

bad, cat, n_books = [], 0, 0
for b in D['books']:
    pdf = pathlib.Path('/downloads') / M[b['slug']]
    n = int(subprocess.run(['pdfinfo', str(pdf)], capture_output=True, text=True)
            .stdout.split('Pages:')[1].split()[0])
    if not b.get('hidden') and b['cat'] != 'guide':
        cat += b['pages']
        n_books += 1
    if n != b['pages']:
        bad.append((b['slug'], b['pages'], n))
    print(f"{b['slug']:24} site={b['pages']:4} pdf={n:4} "
          f"{'DIFF' if n != b['pages'] else 'ok'}")
print('visible catalog books:', n_books, 'sum declared:', cat)
print('differences:', bad)
