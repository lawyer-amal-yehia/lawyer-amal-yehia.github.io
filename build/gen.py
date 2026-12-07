# -*- coding: utf-8 -*-
"""Pleading-template generator for the office site (approved frame).
Usage: python3 gen.py data/<file>.json ...   -> writes docx+pdf into OUT/<dir>/<slug>.*
Frame: page border, letterhead band, boxed side-margin box, justified body,
بناء عليه, الطلبات, ولأجل العلم/, footer page number. A4 RTL, Noto Naskh Arabic.
"""
import json, os, subprocess, sys
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH as WA
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

FONT = "Noto Naskh Arabic"
ALIGN = {'right': WA.RIGHT, 'left': WA.LEFT, 'center': WA.CENTER, 'justify': WA.JUSTIFY}
D = "..............."
DT = "..../..../........"
USABLE, BOXW, GAP = 17.6, 4.1, 0.35
ORD = ["أولاً", "ثانياً", "ثالثاً", "رابعاً", "خامساً", "سادساً", "سابعاً", "ثامناً", "تاسعاً", "عاشراً"]
OUT = os.environ.get("OUT", "/downloads/out")


def el(tag, **a):
    e = OxmlElement(tag)
    for k, v in a.items():
        e.set(qn('w:' + k), str(v))
    return e


def style_run(r, size, bold=False, underline=False):
    r.font.name = FONT
    r.font.size = Pt(size)
    r.bold = bold
    r.underline = underline
    rPr = r._element.get_or_add_rPr()
    rf = rPr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts'); rPr.insert(0, rf)
    for k in ('ascii', 'hAnsi', 'cs'):
        rf.set(qn('w:' + k), FONT)
    rPr.append(OxmlElement('w:rtl'))
    rPr.append(el('w:szCs', val=int(size * 2)))
    if bold:
        rPr.append(OxmlElement('w:bCs'))


def new_doc():
    doc = Document()
    st = doc.styles['Normal']
    st.font.name = FONT
    rf = st.element.get_or_add_rPr().find(qn('w:rFonts'))
    for k in ('ascii', 'hAnsi', 'cs'):
        rf.set(qn('w:' + k), FONT)
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.top_margin = Cm(1.5); sec.bottom_margin = Cm(1.5)
    sec.left_margin = Cm(1.7); sec.right_margin = Cm(1.7)
    sec.footer_distance = Cm(0.7)
    sec._sectPr.append(OxmlElement('w:bidi'))
    # page border
    pgb = OxmlElement('w:pgBorders'); pgb.set(qn('w:offsetFrom'), 'page')
    for edge in ('top', 'left', 'bottom', 'right'):
        pgb.append(el('w:' + edge, val='single', sz=6, space=26, color='000000'))
    sec._sectPr.find(qn('w:pgMar')).addnext(pgb)
    # footer page number
    fp = sec.footer.paragraphs[0]
    fp.alignment = WA.CENTER
    r = fp.add_run(); style_run(r, 10)
    r._element.append(el('w:fldChar', fldCharType='begin'))
    it = OxmlElement('w:instrText'); it.set(qn('xml:space'), 'preserve'); it.text = ' PAGE '
    r._element.append(it)
    r._element.append(el('w:fldChar', fldCharType='end'))
    return doc


def fixed_table(doc, widths):
    tbl = doc.add_table(rows=1, cols=len(widths))
    tbl.autofit = False
    pr = tbl._tbl.tblPr
    pr.append(OxmlElement('w:bidiVisual'))
    pr.append(el('w:tblLayout', type='fixed'))
    pr.append(el('w:tblW', w=int(sum(widths) * 567), type='dxa'))
    tb = OxmlElement('w:tblBorders')
    for e in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        tb.append(el('w:' + e, val='none', sz=8, space=0, color='000000'))
    pr.append(tb)
    for gc, w in zip(tbl._tbl.tblGrid.findall(qn('w:gridCol')), widths):
        gc.set(qn('w:w'), str(int(w * 567)))
    for c, w in zip(tbl.rows[0].cells, widths):
        c.width = Cm(w)
    return tbl


def cell_box(cell):
    tcPr = cell._tc.get_or_add_tcPr()
    b = OxmlElement('w:tcBorders')
    for e in ('top', 'left', 'bottom', 'right'):
        b.append(el('w:' + e, val='single', sz=8, space=0, color='000000'))
    tcPr.append(b)
    tcPr.append(el('w:shd', val='clear', color='auto', fill='F4F4F4'))
    m = OxmlElement('w:tcMar')
    for k, v in (('top', 110), ('start', 100), ('bottom', 110), ('end', 100)):
        m.append(el('w:' + k, w=v, type='dxa'))
    tcPr.append(m)


def cell_mar(cell, end=170):
    tcPr = cell._tc.get_or_add_tcPr()
    m = OxmlElement('w:tcMar')
    for k, v in (('top', 0), ('start', 0), ('bottom', 0), ('end', end)):
        m.append(el('w:' + k, w=v, type='dxa'))
    tcPr.append(m)


def first_para_used(container):
    """python-docx cells start with one empty paragraph; reuse it."""
    return container.paragraphs[0] if getattr(container, '_tc', None) is not None and \
        len(container.paragraphs) == 1 and not container.paragraphs[0].text and \
        not getattr(container, '_used', False) else None


def p_add(container, text="", size=11.5, bold=False, align='right', after=5, before=0,
          line=1.4, underline=False, keep=False, parts=None):
    p = None
    if hasattr(container, '_tc') and not getattr(container, '_used', False):
        p = container.paragraphs[0]
        container._used = True
    else:
        p = container.add_paragraph()
    p._element.get_or_add_pPr().append(OxmlElement('w:bidi'))
    pf = p.paragraph_format
    pf.space_after = Pt(after); pf.space_before = Pt(before); pf.line_spacing = line
    if keep:
        pf.keep_with_next = True; pf.keep_together = True
    p.alignment = ALIGN[align]
    for txt, b, u in (parts or ([(text, bold, underline)] if text else [])):
        style_run(p.add_run(txt), size, b, u)
    return p


def rule(doc, after=8):
    p = doc.add_paragraph()
    pPr = p._element.get_or_add_pPr()
    pPr.append(OxmlElement('w:bidi'))
    bd = OxmlElement('w:pBdr')
    bd.append(el('w:bottom', val='single', sz=6, space='1', color='595959'))
    pPr.append(bd)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.space_before = Pt(0)


def letterhead(doc, t):
    tbl = fixed_table(doc, [3.5, USABLE - 7.0, 3.5])
    right, mid, left = tbl.rows[0].cells
    for c in (right, mid, left):
        cell_mar(c, 0)
    p_add(right, "رقم " + D, size=10, after=0)
    p_add(mid, "مكتب الأستاذ/ " + D + " – للمحاماة والاستشارات القانونية", size=11, bold=True,
          align='center', after=0)
    hdr = t['header']
    p_add(left, hdr[0], size=10, bold=True, align='left', after=0, line=1.1)
    for x in hdr[1:]:
        p_add(left, x, size=9, align='left', after=0, line=1.1)
    rule(doc)


def margin_box(cell, t):
    cell_box(cell)
    p_add(cell, parts=[("الموضوع: ", True, False), (t['name'], False, False)], size=9.5,
          after=5, line=1.25)
    p_add(cell, parts=[("المؤرخ: ", True, False), (DT, False, False)], size=9.5, after=5, line=1.2)
    p_add(cell, t.get('box_claim', "طلب المدعي وتحت مسئوليته القانونية"), size=9.5, after=5, line=1.25)
    p_add(cell, t.get('box_agent', "وكيل المدعي"), size=9.5, after=5, line=1.25)
    p_add(cell, "التوقيع", size=9.5, bold=True, after=14, line=1.2)
    p_add(cell, "الختم", size=9.5, bold=True, after=14, line=1.2)


def build(t, out):
    doc = new_doc()
    letterhead(doc, t)
    tbl = fixed_table(doc, [BOXW, USABLE - BOXW - GAP])
    box, main = tbl.rows[0].cells
    cell_mar(main)
    margin_box(box, t)
    p_add(main, "", size=6, after=0)
    p_add(main, t['name'], size=14.5, bold=True, align='center', before=2, after=8,
          line=1.15, underline=True, keep=True)
    for line in t['parties']:
        p_add(main, line, size=11, align='justify', after=4, line=1.3)
    p_add(main, t['intro'], size=11.5, align='justify', after=5)
    p_add(doc, "الموضوع", size=14, bold=True, align='center', underline=True, before=6, after=5, keep=True)
    for s in t['sections']:
        p_add(doc, s['h'], size=13, bold=True, align='right', before=4, after=3, keep=True)
        for para in s['p']:
            p_add(doc, para, size=11.5, align='justify', after=5)
    p_add(doc, "بناء عليه", size=13, bold=True, align='center', underline=True, before=6, after=4, keep=True)
    p_add(doc, t['serve'], size=11.5, align='justify', after=5)
    p_add(doc, "الطلبات", size=14, bold=True, align='center', underline=True, before=4, after=4, keep=True)
    for i, r in enumerate(t['requests']):
        p_add(doc, f"{ORD[i]}: {r}", size=11.5, align='justify', after=4)
    p_add(doc, "المرفقات: " + (t.get('attachments') or D), size=11, align='right', before=6, after=4)
    p_add(doc, "ولأجل العلم/", size=13, bold=True, align='left', before=6, after=0)
    path = os.path.join(out, t['dir'], t['slug'] + '.docx')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    doc.save(path)
    return path


def to_pdf(path):
    r = subprocess.run(['soffice', '--headless', '--norestore', '--convert-to', 'pdf',
                        '--outdir', os.path.dirname(path), path], capture_output=True, text=True)
    pdf = path[:-5] + '.pdf'
    if not os.path.exists(pdf):
        print("PDF FAILED", path, r.stderr[-300:])
    return pdf


if __name__ == '__main__':
    items = []
    for f in sys.argv[1:]:
        items += json.load(open(f, encoding='utf-8'))
    for t in items:
        p = build(t, OUT)
        to_pdf(p)
        print("built", p)
