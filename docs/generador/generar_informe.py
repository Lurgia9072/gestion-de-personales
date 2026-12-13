# -*- coding: utf-8 -*-
"""
Genera el Informe Final del proyecto "Gestión de Personales" a partir de la
plantilla oficial de CIBERTEC (carátula, logo, encabezado y pie de página).

Uso:  python3 generar_informe.py <plantilla.docx> <salida.docx> [paginas.json]
Si se pasa paginas.json (títulos -> número de página) se rellenan los índices.
"""
import copy
import json
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from lxml import etree

ROOT = Path(__file__).resolve().parents[2]
CAP = ROOT / "docs" / "capturas"
DIA = ROOT / "docs" / "diagramas"

TEMPLATE, OUT = sys.argv[1], sys.argv[2]
PAGES = json.loads(Path(sys.argv[3]).read_text()) if len(sys.argv) > 3 else {}

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NAVY = RGBColor(0x1F, 0x38, 0x64)

DOCENTE = "[NOMBRE Y APELLIDOS DEL DOCENTE]"
AULA = "[AULA]"
SEMESTRE = "2026-II"

ALUMNOS = [
    ("i202317587", "APAZA ARIAS, JORGE ALEXIS"),
    ("i202500888", "PERALTA MONJA, MARY CRUZ"),
    ("i202400593", "VILLANUEVA CHAPPA, LUIS ALBERTO"),
    ("i202023015", "YUPA ARIAS, LURGIA ALIDA"),
]
COORDINADOR = "PERALTA MONJA, MARY CRUZ"

doc = Document(TEMPLATE)
body = doc.element.body

# ---------------------------------------------------------------------------
# 1. Estilos: Arial 11, interlineado simple (según el plan de proyecto)
# ---------------------------------------------------------------------------
styles_el = doc.styles.element


def set_arial(rpr):
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.insert(0, rf)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), "Arial")


set_arial(styles_el.find(qn("w:docDefaults")).find(qn("w:rPrDefault")).find(qn("w:rPr")))
ppr_def = styles_el.find(qn("w:docDefaults")).find(qn("w:pPrDefault")).find(qn("w:pPr"))
sp = ppr_def.find(qn("w:spacing"))
sp.set(qn("w:line"), "240")
sp.set(qn("w:after"), "120")

normal = doc.styles["Normal"]
normal.font.size = Pt(11)
normal.font.name = "Arial"
set_arial(normal.element.get_or_add_rPr())
normal.paragraph_format.line_spacing = 1.0
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

for name, size, center, before, after in (("Heading 1", 13, True, 0, 18), ("Heading 2", 11.5, False, 14, 6),
                                          ("Heading 3", 11, False, 10, 4)):
    st = doc.styles[name]
    set_arial(st.element.get_or_add_rPr())
    st.font.size = Pt(size)
    st.font.bold = True
    st.font.color.rgb = NAVY
    st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    st.paragraph_format.space_before = Pt(before)
    st.paragraph_format.space_after = Pt(after)
    st.paragraph_format.keep_with_next = True

for name in ("toc 1", "toc 2", "toc 3", "List Paragraph", "footnote text", "Header", "Footer"):
    try:
        st = doc.styles[name]
        set_arial(st.element.get_or_add_rPr())
    except KeyError:
        pass
for name, ind, bold in (("toc 1", 0, True), ("toc 2", 0.4, False), ("toc 3", 0.9, False)):
    st = doc.styles[name]
    st.font.size = Pt(11)
    st.font.bold = bold
    pf = st.paragraph_format
    pf.left_indent = Cm(ind)
    pf.space_after = Pt(3 if name != "toc 1" else 4)
    pf.space_before = Pt(6 if name == "toc 1" else 0)
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.line_spacing = 1.0
doc.styles["footnote text"].font.size = Pt(8)

# Estilo para leyendas de figuras y tablas
from docx.enum.style import WD_STYLE_TYPE

cap_style = doc.styles.add_style("Leyenda GP", WD_STYLE_TYPE.PARAGRAPH)
cap_style.base_style = normal
cap_style.font.size = Pt(9)
cap_style.font.italic = True
cap_style.font.color.rgb = RGBColor(0x33, 0x41, 0x55)
cap_style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
cap_style.paragraph_format.space_after = Pt(10)

# ---------------------------------------------------------------------------
# 2. Página: A4, márgenes sup/inf 3 cm, izq/der 2.5 cm
# ---------------------------------------------------------------------------
children = list(body.iterchildren())
sect_with_headers = None
for el in children:
    s = el.find(f"{qn('w:pPr')}/{qn('w:sectPr')}")
    if s is not None:
        sect_with_headers = copy.deepcopy(s)
final_sect = children[-1]
body.replace(final_sect, sect_with_headers)
pg = sect_with_headers.find(qn("w:pgMar"))
pg.set(qn("w:top"), str(int(3 * 567)))
pg.set(qn("w:bottom"), str(int(3 * 567)))
pg.set(qn("w:left"), str(int(2.5 * 567)))
pg.set(qn("w:right"), str(int(2.5 * 567)))

# Encabezado: "Informe de Proyecto – Gestión de Personales"
for rel in doc.part.rels.values():
    if rel.reltype.endswith("/header"):
        hdr = rel.target_part
        for t in hdr.element.iter(qn("w:t")):
            if t.text and "Informe de Proyecto" in t.text:
                t.text = "Informe de Proyecto – Gestión de Personales"
    if rel.reltype.endswith("/footer"):
        ftr = rel.target_part
        for t in ftr.element.iter(qn("w:t")):
            if t.text == "22":  # número de página "cacheado" en la plantilla
                t.text = "2"

# Borrar todo el contenido de ejemplo posterior a la carátula
sdt = children[0]
for el in children[1:-1]:
    body.remove(el)

# ---------------------------------------------------------------------------
# 3. Carátula (dentro del control de contenido de la plantilla)
# ---------------------------------------------------------------------------
sdt_content = sdt.find(qn("w:sdtContent"))
paras = list(sdt_content.iter(qn("w:p")))


def ptext(p):
    return "".join(t.text or "" for t in p.iter(qn("w:t")))


# quitar el índice estático que viene dentro de la carátula (después de "2026")
idx_2026 = next(i for i, p in enumerate(paras) if ptext(p).strip() == "2026")
for p in paras[idx_2026 + 1:]:
    p.getparent().remove(p)


def rewrite(p, text, size=None, bold=True, color="1F3864", align=None, highlight=False):
    for r in list(p):
        if r.tag in (qn("w:r"), qn("w:hyperlink"), qn("w:proofErr"), qn("w:bookmarkStart"), qn("w:bookmarkEnd")):
            p.remove(r)
    ppr = p.find(qn("w:pPr"))
    if ppr is None:
        ppr = OxmlElement("w:pPr")
        p.insert(0, ppr)
    if align:
        jc = ppr.find(qn("w:jc"))
        if jc is None:
            jc = OxmlElement("w:jc")
            ppr.append(jc)
        jc.set(qn("w:val"), align)
        ind = ppr.find(qn("w:ind"))
        if ind is not None:
            ppr.remove(ind)
    parts = text if isinstance(text, list) else [(text, highlight)]
    for txt, hl in parts:
        r = OxmlElement("w:r")
        rpr = OxmlElement("w:rPr")
        rf = OxmlElement("w:rFonts")
        for a in ("w:ascii", "w:hAnsi", "w:cs"):
            rf.set(qn(a), "Arial")
        rpr.append(rf)
        if bold:
            rpr.append(OxmlElement("w:b"))
        c = OxmlElement("w:color")
        c.set(qn("w:val"), color)
        rpr.append(c)
        if size:
            sz = OxmlElement("w:sz")
            sz.set(qn("w:val"), str(int(size * 2)))
            rpr.append(sz)
        if hl:
            h = OxmlElement("w:highlight")
            h.set(qn("w:val"), "yellow")
            rpr.append(h)
        r.append(rpr)
        t = OxmlElement("w:t")
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        t.text = txt
        r.append(t)
        p.append(r)


paras = list(sdt_content.iter(qn("w:p")))
by_text = {ptext(p).strip(): p for p in paras}
rewrite(by_text["Título del Proyecto"], "GESTIÓN DE PERSONALES", size=20)
titulo_p = by_text["GESTIÓN DE PERSONALES"] if "GESTIÓN DE PERSONALES" in by_text else None
# subtítulo debajo del título
sub = copy.deepcopy(by_text["NOMBRE DEL CURSO"])
paras_after = [p for p in paras if ptext(p).strip() == ""]
rewrite(sub, "Sistema web de gestión de empleados, cargos y salarios", size=12, bold=False, color="334155")
[p for p in paras if ptext(p) == "GESTIÓN DE PERSONALES"][0].addnext(sub)

rewrite(by_text["NOMBRE DEL CURSO"], "DESARROLLO DE APLICACIONES WEB I", size=12)
rewrite(by_text["GRUPO N° XX (EN MAYÚSCULAS)"], [(f"QUINTO CICLO  ·  AULA: ", False), (AULA, True), (f"  ·  SEMESTRE {SEMESTRE}", False)], size=11)
grupo = copy.deepcopy(by_text["NOMBRE DEL CURSO"])
rewrite(grupo, "GRUPO N° 05", size=12)
by_text["GRUPO N° XX (EN MAYÚSCULAS)"].addnext(grupo)

alumnos_p = [p for p in paras if ptext(p).startswith("APELLIDOS Y NOMBRES DEL ALUMNO")]
anchor = alumnos_p[0]
rewrite(anchor, f"COORDINADORA: {COORDINADOR}", size=11, align="left")
rewrite(alumnos_p[1], "INTEGRANTES:", size=11, align="left")
last = alumnos_p[1]
rewrite(alumnos_p[2], "", size=11, align="left")
alumnos_p[2].getparent().remove(alumnos_p[2])
for cod, nom in ALUMNOS:
    np_ = copy.deepcopy(alumnos_p[1])
    rewrite(np_, f"•  {nom}  ({cod})", size=11, bold=False, color="1F2937", align="left")
    last.addnext(np_)
    last = np_
rewrite(by_text["DOCENTE: Nombres y Apellidos del docente"], [("DOCENTE: ", False), (DOCENTE, True)], size=11)
rewrite(by_text["2026"], "Lima, 2026", size=11)
_cover = list(sdt_content.iter(qn("w:p")))
_i_doc = next(i for i, p in enumerate(_cover) if ptext(p).startswith("DOCENTE"))
for p in _cover[_i_doc - 3:]:
    if ptext(p).strip() == "" and p.find(".//" + qn("w:drawing")) is None and "pict" not in etree.tostring(p).decode():
        p.getparent().remove(p)
_cover = list(sdt_content.iter(qn("w:p")))
_doc_p = next(p for p in _cover if ptext(p).startswith("DOCENTE"))
_year_p = next(p for p in _cover if ptext(p) == "Lima, 2026")
for _p, _b in ((_doc_p, "480"), (_year_p, "240")):
    _ppr = _p.find(qn("w:pPr"))
    _sp = _ppr.find(qn("w:spacing"))
    if _sp is None:
        _sp = OxmlElement("w:spacing")
        _ppr.append(_sp)
    _sp.set(qn("w:before"), _b)
for _p in _cover:
    _t = ptext(_p)
    if _t.startswith(("•", "INTEGRANTES", "COORDINADORA")):
        _ppr = _p.find(qn("w:pPr"))
        _sp = _ppr.find(qn("w:spacing"))
        if _sp is None:
            _sp = OxmlElement("w:spacing")
            _ppr.append(_sp)
        for _a, _v in (("w:before", "0"), ("w:after", "80"), ("w:line", "240"), ("w:lineRule", "auto")):
            _sp.set(qn(_a), _v)
_br = OxmlElement("w:r")
_brk = OxmlElement("w:br")
_brk.set(qn("w:type"), "page")
_br.append(_brk)
_year_p.append(_br)

# ---------------------------------------------------------------------------
# 4. Utilidades de contenido
# ---------------------------------------------------------------------------
_bookmark = [100]
_fig = [0]
_tab = [0]
TOC = []      # (nivel, texto, bookmark)
FIGS = []     # (texto, bookmark)
TABS = []     # (texto, bookmark)

# Notas al pie --------------------------------------------------------------
fn_part = next(p for p in doc.part.package.parts if str(p.partname) == "/word/footnotes.xml")
fn_root = etree.fromstring(fn_part.blob)
for f in list(fn_root):
    if f.get(qn("w:type")) is None:
        fn_root.remove(f)
_fn = [0]


def add_footnote_ref(paragraph, text):
    _fn[0] += 1
    fid = str(_fn[0])
    f = etree.SubElement(fn_root, qn("w:footnote"))
    f.set(qn("w:id"), fid)
    p = etree.SubElement(f, qn("w:p"))
    ppr = etree.SubElement(p, qn("w:pPr"))
    ps = etree.SubElement(ppr, qn("w:pStyle"))
    ps.set(qn("w:val"), "Textonotapie")
    r = etree.SubElement(p, qn("w:r"))
    rpr = etree.SubElement(r, qn("w:rPr"))
    rs = etree.SubElement(rpr, qn("w:rStyle"))
    rs.set(qn("w:val"), "Refdenotaalpie")
    etree.SubElement(r, qn("w:footnoteRef"))
    r2 = etree.SubElement(p, qn("w:r"))
    rpr2 = etree.SubElement(r2, qn("w:rPr"))
    rf = etree.SubElement(rpr2, qn("w:rFonts"))
    rf.set(qn("w:ascii"), "Arial")
    rf.set(qn("w:hAnsi"), "Arial")
    sz = etree.SubElement(rpr2, qn("w:sz"))
    sz.set(qn("w:val"), "16")
    t = etree.SubElement(r2, qn("w:t"))
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    t.text = " " + text
    run = paragraph.add_run()
    rpr = run._r.get_or_add_rPr()
    rs = OxmlElement("w:rStyle")
    rs.set(qn("w:val"), "Refdenotaalpie")
    rpr.append(rs)
    ref = OxmlElement("w:footnoteReference")
    ref.set(qn("w:id"), fid)
    run._r.append(ref)


def rich(paragraph, text):
    """Texto con **negritas**, *cursivas*, `código` y [[fn:nota al pie]]."""
    tokens = re.split(r"(\*\*.+?\*\*|`.+?`|\[\[fn:.+?\]\]|\*.+?\*)", text)
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith("**"):
            paragraph.add_run(tok[2:-2]).bold = True
        elif tok.startswith("[[fn:"):
            add_footnote_ref(paragraph, tok[5:-2])
        elif tok.startswith("`"):
            r = paragraph.add_run(tok[1:-1])
            r.font.name = "Consolas"
            r.font.size = Pt(10)
        elif tok.startswith("*"):
            paragraph.add_run(tok[1:-1]).italic = True
        else:
            paragraph.add_run(tok)
    return paragraph


def P(text, align=None, after=None, indent=None):
    p = doc.add_paragraph()
    rich(p, text)
    if align == "center":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if after is not None:
        p.paragraph_format.space_after = Pt(after)
    if indent is not None:
        p.paragraph_format.left_indent = Cm(indent)
    return p


def bullets(items, numbered=False, indent=0.6):
    for i, it in enumerate(items, 1):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(indent + 0.5)
        p.paragraph_format.first_line_indent = Cm(-0.5)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.tab_stops.add_tab_stop(Cm(indent + 0.5))
        p.add_run(f"{i}.\t" if numbered else ("•\t" if not isinstance(numbered, str) else f"{numbered[i-1]})\t"))
        rich(p, it)


def bookmark(paragraph, name):
    _bookmark[0] += 1
    bs = OxmlElement("w:bookmarkStart")
    bs.set(qn("w:id"), str(_bookmark[0]))
    bs.set(qn("w:name"), name)
    be = OxmlElement("w:bookmarkEnd")
    be.set(qn("w:id"), str(_bookmark[0]))
    paragraph._p.insert(1 if paragraph._p.pPr is not None else 0, bs)
    paragraph._p.append(be)


def page_break():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def H(level, text, toc_text=None, new_page=False):
    if level == 1 and new_page:
        page_break()
    p = doc.add_paragraph(style=f"Heading {level}")
    if level == 1 and "\n" in text:
        a, b = text.split("\n")
        p.add_run(a)
        p.add_run().add_break()
        p.add_run(b)
    else:
        p.add_run(text)
    name = f"_TocGP{len(TOC) + 1:03d}"
    bookmark(p, name)
    TOC.append((level, toc_text or text.replace("\n", ". "), name))
    return p


def field_run(paragraph, instr, result="1"):
    r1 = paragraph.add_run()
    fc = OxmlElement("w:fldChar")
    fc.set(qn("w:fldCharType"), "begin")
    r1._r.append(fc)
    r2 = paragraph.add_run()
    it = OxmlElement("w:instrText")
    it.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    it.text = f" {instr} "
    r2._r.append(it)
    r3 = paragraph.add_run()
    fc = OxmlElement("w:fldChar")
    fc.set(qn("w:fldCharType"), "separate")
    r3._r.append(fc)
    r4 = paragraph.add_run(result)
    r5 = paragraph.add_run()
    fc = OxmlElement("w:fldChar")
    fc.set(qn("w:fldCharType"), "end")
    r5._r.append(fc)
    return r4


def caption(kind, text):
    p = doc.add_paragraph(style="Leyenda GP")
    if kind == "Figura":
        _fig[0] += 1
        n = _fig[0]
    else:
        _tab[0] += 1
        n = _tab[0]
    r = p.add_run(f"{kind} ")
    r.bold = True
    rn = field_run(p, f"SEQ {kind} \\* ARABIC", str(n))
    rn.bold = True
    p.add_run(f". {text}")
    name = f"_GP{kind[:3]}{n:03d}"
    bookmark(p, name)
    (FIGS if kind == "Figura" else TABS).append((f"{kind} {n}. {text}", name))
    return p


def figure(path, text, width_cm=15.5, source="Elaboración propia."):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    c = caption("Figura", text)
    if source:
        c.add_run(f" Fuente: {source}").italic = True


def set_widths(t, widths):
    tbl = t._tbl
    tblPr = tbl.tblPr
    lay = OxmlElement("w:tblLayout")
    lay.set(qn("w:type"), "fixed")
    tblPr.append(lay)
    tw = tblPr.find(qn("w:tblW"))
    if tw is None:
        tw = OxmlElement("w:tblW")
        tblPr.append(tw)
    tw.set(qn("w:w"), str(int(sum(widths) * 567)))
    tw.set(qn("w:type"), "dxa")
    grid = tbl.tblGrid
    for gc, w in zip(grid.findall(qn("w:gridCol")), widths):
        gc.set(qn("w:w"), str(int(w * 567)))
    for row in t.rows:
        for c, w in zip(row.cells, widths):
            c.width = Cm(w)


def shade(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def table(headers, rows, widths=None, title=None, font=9.5, header_fill="1F3864", source="Elaboración propia."):
    if title:
        c = caption("Tabla", title)
        c.paragraph_format.keep_with_next = True
        c.paragraph_format.space_after = Pt(4)
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = doc.styles["Table Grid"]
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = ""
        r = cell.paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(font)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        cell.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
        shade(cell, header_fill)
    # repetir encabezado
    trPr = t.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    trPr.append(th)
    for ri, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            para = cells[i].paragraphs[0]
            para.alignment = WD_ALIGN_PARAGRAPH.LEFT
            para.paragraph_format.space_after = Pt(0)
            for k, line in enumerate(str(v).split("\n")):
                if k:
                    para = cells[i].add_paragraph()
                    para.paragraph_format.space_after = Pt(0)
                rich(para, line)
                for r in para.runs:
                    r.font.size = Pt(font)
            if ri % 2 == 1:
                shade(cells[i], "F1F5F9")
    set_widths(t, widths or [16 / len(headers)] * len(headers))
    if source:
        s = doc.add_paragraph(style="Leyenda GP")
        s.alignment = WD_ALIGN_PARAGRAPH.LEFT
        s.add_run(f"Fuente: {source}")
        s.paragraph_format.space_before = Pt(2)
    else:
        doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def code(text, title=None):
    if title:
        p = doc.add_paragraph()
        r = p.add_run(title)
        r.bold = True
        r.font.size = Pt(9.5)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
    t = doc.add_table(rows=1, cols=1)
    t.style = doc.styles["Table Grid"]
    set_widths(t, [16])
    cell = t.rows[0].cells[0]
    shade(cell, "F8FAFC")
    cell.text = ""
    para = cell.paragraphs[0]
    para.alignment = WD_ALIGN_PARAGRAPH.LEFT
    para.paragraph_format.space_after = Pt(0)
    lines = text.strip("\n").split("\n")
    for i, line in enumerate(lines):
        r = para.add_run(line)
        r.font.name = "Consolas"
        r._r.get_or_add_rPr().find(qn("w:rFonts")).set(qn("w:hAnsi"), "Consolas")
        r.font.size = Pt(8)
        if i < len(lines) - 1:
            r.add_break()
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def toc_entry(level_style, text, bm, page, indent_tab=Cm(16)):
    p = doc.add_paragraph(style=level_style)
    p.paragraph_format.tab_stops.add_tab_stop(indent_tab, WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
    h = OxmlElement("w:hyperlink")
    h.set(qn("w:anchor"), bm)
    h.set(qn("w:history"), "1")
    for txt in (text, "\t", str(page)):
        r = OxmlElement("w:r")
        if txt == "\t":
            r.append(OxmlElement("w:tab"))
        else:
            t = OxmlElement("w:t")
            t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            t.text = txt
            r.append(t)
        h.append(r)
    p._p.append(h)
    return p


def field_block(instr, entries_fn):
    """Campo TOC real de Word con resultados precalculados (actualizable con F9)."""
    first = doc.add_paragraph(style="toc 1")
    r = first.add_run()
    fc = OxmlElement("w:fldChar")
    fc.set(qn("w:fldCharType"), "begin")
    r._r.append(fc)
    r = first.add_run()
    it = OxmlElement("w:instrText")
    it.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    it.text = f" {instr} "
    r._r.append(it)
    r = first.add_run()
    fc = OxmlElement("w:fldChar")
    fc.set(qn("w:fldCharType"), "separate")
    r._r.append(fc)
    entries = entries_fn()
    # mover las entradas al primer párrafo de forma natural: el primero queda vacío
    first.paragraph_format.space_before = Pt(0)
    first.paragraph_format.space_after = Pt(0)
    endp = doc.add_paragraph(style="toc 1")
    r = endp.add_run()
    fc = OxmlElement("w:fldChar")
    fc.set(qn("w:fldCharType"), "end")
    r._r.append(fc)
    return entries


def index_title(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(13)
    r.font.color.rgb = NAVY
    p.paragraph_format.space_after = Pt(14)


# ---------------------------------------------------------------------------
# 5. Índices (se rellenan al final, cuando ya conocemos todos los títulos)
# ---------------------------------------------------------------------------
index_title("ÍNDICE")
toc_anchor = doc.add_paragraph()
page_break()
index_title("ÍNDICE DE FIGURAS")
fig_anchor = doc.add_paragraph()
page_break()
index_title("ÍNDICE DE TABLAS")
tab_anchor = doc.add_paragraph()

# ---------------------------------------------------------------------------
# 6. CONTENIDO
# ---------------------------------------------------------------------------
H(1, "RESUMEN", "Resumen", new_page=True)
P("El presente informe documenta el desarrollo de **Gestión de Personales**, una aplicación web empresarial "
  "construida por el Grupo 5 del curso Desarrollo de Aplicaciones Web I para resolver un problema frecuente en las "
  "micro y pequeñas empresas peruanas: la administración de la información de su personal en cuadernos, archivos "
  "físicos u hojas de cálculo dispersas, sin control de acceso y con alto riesgo de errores y duplicidades.")
P("La solución permite **registrar empleados, editar sus datos personales, eliminarlos, buscarlos por número de "
  "documento y consultar los cargos con sus rangos salariales**, todo a través de una interfaz profesional y "
  "minimalista que informa cada resultado mediante mensajes de éxito, advertencia o error, con animaciones en el "
  "logotipo, en los indicadores de carga y en las operaciones de crear, editar y eliminar.")
P("Técnicamente, el *backend* fue desarrollado en **Java 17 con Spring Boot 3**, combinando **Spring MVC** "
  "(servicios web REST con los métodos GET, POST, PUT y DELETE), **Spring Data JPA** (persistencia en **MySQL 8**), "
  "**Lombok** (reducción de código repetitivo) y **Spring Security** con **BCryptPasswordEncoder** para almacenar "
  "cifrada la contraseña del usuario. El acceso se realiza mediante un servicio REST de *login* que valida las "
  "credenciales guardadas en la base de datos y entrega un token JWT. El *frontend* fue construido en **Angular 19** "
  "y consume todos los servicios REST. La calidad se verificó con **19 pruebas automatizadas** (JUnit 5, "
  "`@DataJpaTest`, Mockito y MockMvc) que cubren las operaciones de insertar, actualizar, eliminar y listar de la "
  "capa de acceso a datos, las reglas de negocio y el servicio de *login*; todas resultaron exitosas.")
P("**Palabras clave:** gestión de personal, Spring Boot, Angular, API REST, BCrypt, JWT, MYPE.")

# INTRODUCCIÓN --------------------------------------------------------------
H(1, "INTRODUCCIÓN", "Introducción", new_page=True)
P("En el Perú, la gran mayoría de las empresas formales son micro y pequeñas empresas, y el empleo informal "
  "todavía alcanza a cerca de siete de cada diez trabajadores. En ese contexto, muchas organizaciones no cuentan con "
  "un registro ordenado y seguro de su personal: los datos de los trabajadores se encuentran en hojas de cálculo "
  "que se copian entre computadoras, en legajos de papel o en mensajes, lo que dificulta encontrar rápidamente a un "
  "empleado, conocer su cargo y su salario, y cumplir con las obligaciones de protección de datos personales. Este "
  "diagnóstico, junto con el análisis SEPTE, justifica la necesidad de una herramienta digital, sencilla y de bajo "
  "costo para la gestión del personal.")
P("Como respuesta, el Grupo 5 desarrolló **Gestión de Personales**, una aplicación web que centraliza la "
  "información de los empleados en una base de datos MySQL y la expone mediante servicios REST seguros. El alcance "
  "comprende el inicio de sesión con contraseña cifrada (BCrypt), el registro, la edición, la eliminación y la "
  "búsqueda por documento de empleados, y la consulta de cargos y salarios, además de un panel de indicadores.")
P("El informe se organiza de la siguiente manera: el **Capítulo 1** presenta el diagnóstico situacional, las "
  "adversidades reportadas, el análisis SEPTE y la justificación del proyecto. El **Capítulo 2** describe el "
  "proyecto: objetivos SMART, alcance, ventaja comparativa, ubicación, organización y beneficiarios. El "
  "**Capítulo 3** expone el desarrollo: cronograma, evaluación tecnológica, productos y entregables (diagramas, "
  "módulos, servicios REST, pruebas) y los recursos (guía de instalación, manual de usuario y guion del video "
  "*demo reel*). Finalmente se presentan las conclusiones, recomendaciones, glosario, bibliografía y anexos.")
P("Las herramientas empleadas fueron Java 17, Spring Boot 3.4 (Spring MVC, Spring Data JPA, Spring Security), "
  "Lombok, MySQL 8, Angular 19 con TypeScript, Maven, Node.js/npm, JUnit 5 y Mockito, además de Git, Visual Studio "
  "Code / IntelliJ IDEA y Postman o cURL para las pruebas de los servicios.")

# CAPÍTULO 1 ----------------------------------------------------------------
H(1, "CAPÍTULO 1\nDIAGNÓSTICO DEL PROBLEMA", "CAPÍTULO 1. Diagnóstico del problema", new_page=True)
H(2, "1.1. Diagnóstico situacional")
P("El estudio se enfoca en las **micro y pequeñas empresas (MYPE) de Lima Metropolitana** que tienen entre 5 y 50 "
  "trabajadores y cuyos procesos de recursos humanos son realizados por el propio dueño, un administrador o un "
  "asistente. Según el Ministerio de la Producción, al cierre de 2024 el Perú registró 2 346 592 empresas formales, "
  "de las cuales el 99,1 % eran micro y pequeñas empresas[[fn:Ministerio de la Producción – PRODUCE. (2025). PRODUCE: Perú "
  "cerró el 2024 con 2.34 millones de empresas formales. https://www.gob.pe/institucion/produce/noticias/1168972-produce-peru-cerro-el-2024-con-2-34-millones-de-empresas-formales]]. "
  "Estas organizaciones, por su tamaño, rara vez cuentan con un área de tecnología o con presupuesto para adquirir "
  "un software de recursos humanos comercial.")
P("En la observación realizada por el equipo y en conversaciones con administradores de pequeños negocios del "
  "entorno de los integrantes, se identificaron las siguientes **necesidades**: (a) contar con un registro único y "
  "confiable de los trabajadores, (b) ubicar rápidamente a un empleado a partir de su DNI o carné de extranjería, "
  "(c) conocer de manera inmediata qué cargo ocupa cada persona y si su salario está dentro del rango definido para "
  "ese cargo, y (d) restringir el acceso a esta información, que contiene datos personales.")
P("Entre las **capacidades y recursos** disponibles se encuentran el acceso generalizado a internet y a "
  "computadoras en las oficinas, el personal administrativo con conocimientos básicos de ofimática y la existencia "
  "de tecnologías de código abierto maduras (Java, Spring, Angular, MySQL) que permiten construir soluciones "
  "robustas sin pagar licencias. La **principal potencialidad** es que una herramienta web sencilla puede ser "
  "adoptada en pocos días y ejecutarse desde cualquier navegador.")

H(2, "1.2. Adversidades potenciales reportadas")
P("De acuerdo con lo observado en el contexto de estudio y con los reportes del sector, las principales "
  "adversidades que enfrentan las MYPE al gestionar la información de su personal son:")
bullets([
    "**Información dispersa y duplicada:** los datos se mantienen en varias hojas de cálculo o cuadernos; un mismo "
    "trabajador puede figurar dos veces con datos distintos.",
    "**Búsquedas lentas:** encontrar a un empleado por su documento exige abrir y revisar varios archivos.",
    "**Errores en salarios:** no existe un control que impida registrar un salario fuera del rango del cargo.",
    "**Riesgo de seguridad:** los archivos se comparten sin contraseña o con contraseñas guardadas en texto plano, "
    "contraviniendo las exigencias de la Ley de Protección de Datos Personales.",
    "**Uso de papel:** los legajos físicos ocupan espacio, se deterioran y generan consumo innecesario de recursos.",
], numbered="abcde")

H(2, "1.3. Análisis SEPTE")
P("Se analizaron las cinco variables del entorno (Social, Económica, Política, Tecnológica y Ecológica) que "
  "influyen en la gestión del personal de las MYPE peruanas.")
H(3, "1.3.1. Aspecto social")
P("El mercado laboral peruano se caracteriza por una elevada informalidad. Según el Instituto Nacional de "
  "Estadística e Informática (INEI), la tasa de empleo informal a nivel nacional fue de **70,9 %** en 2024"
  "[[fn:Instituto Nacional de Estadística e Informática – INEI. (2025). Población ocupada del país alcanzó 17 millones 322 mil 900 "
  "personas en el año 2024. https://www.gob.pe/institucion/inei/noticias/1110094-poblacion-ocupada-del-pais-alcanzo-17-millones-322-mil-900-personas-en-el-ano-2024; "
  "Gestión. (2025). Informalidad laboral disminuye, pero sigue siendo elevada. https://gestion.pe/economia/informalidad-laboral-disminuye-pero-sigue-siendo-elevada-trabajo-empleo-mtpe-inei-noticia/]], "
  "y entre julio de 2023 y junio de 2024 alcanzó el 65,6 % en el área urbana y el 94,3 % en el área rural"
  "[[fn:Perú21. (2024). El 94.3% de trabajadores del área rural son informales (con datos del INEI). https://peru21.pe/economia/el-943-de-trabajadores-del-area-rural-son-informales/]]. "
  "Una parte de esta informalidad se explica por la ausencia de registros ordenados de los trabajadores dentro de "
  "las propias empresas: sin un registro confiable es más difícil incorporarlos a planilla y acreditar su "
  "relación laboral. Una herramienta que facilite el registro y la consulta del personal contribuye, aunque de "
  "manera indirecta, a la formalización y a una mejor relación entre empleador y trabajador.")
figure(DIA / "grafico_informalidad.png", "Tasa de empleo informal en el Perú, 2024", width_cm=12,
       source="Elaboración propia con datos del INEI (2025) y Perú21 (2024).")
H(3, "1.3.2. Aspecto económico")
P("Las micro y pequeñas empresas representan el 99,1 % de las 2 346 592 empresas formales registradas al cierre de "
  "2024[[fn:Andina. (2025). Perú: número de empresas formales creció el 2024 y suman 2.34 millones. "
  "https://andina.pe/agencia/noticia-peru-numero-empresas-formales-crecio-2024-y-suman-234-millones-1029970.aspx]]. "
  "Estas empresas operan con márgenes reducidos, por lo que el costo de licencias de software de recursos humanos "
  "por usuario o por trabajador suele ser una barrera. **Gestión de Personales** se construyó íntegramente con "
  "tecnologías de código abierto (Java, Spring, Angular y MySQL), lo que elimina el costo de licencias y permite "
  "ofrecer el sistema bajo un modelo de suscripción accesible. Además, la reducción del tiempo dedicado a buscar y "
  "corregir información libera horas del personal administrativo para tareas de mayor valor.")
figure(DIA / "grafico_empresas.png", "Distribución de las empresas formales por tamaño, 2024", width_cm=11,
       source="Elaboración propia con datos de PRODUCE (2025).")
H(3, "1.3.3. Aspecto político")
P("El marco normativo peruano exige proteger los datos de los trabajadores. La **Ley N.° 29733, Ley de Protección "
  "de Datos Personales**, cuenta con un nuevo reglamento aprobado por el **Decreto Supremo N.° 016-2024-JUS**, "
  "publicado el 30 de noviembre de 2024 y vigente desde el 31 de marzo de 2025[[fn:Ministerio de Justicia y "
  "Derechos Humanos. (2024). Ejecutivo aprueba nuevo reglamento de la Ley de Protección de Datos Personales. "
  "https://www.gob.pe/institucion/minjus/noticias/1067368-ejecutivo-aprueba-nuevo-reglamento-de-la-ley-de-proteccion-de-datos-personales]]"
  "[[fn:El Peruano. (2025). Minjusdh: el lunes 31 regirá nuevo reglamento de ley de protección de datos personales. "
  "https://www.elperuano.pe/noticia/266995-minjusdh-el-lunes-31-regira-nuevo-reglamento-de-ley]], que refuerza las "
  "medidas de seguridad que deben adoptar los titulares de bancos de datos personales. Asimismo, el **Decreto "
  "Supremo N.° 018-2007-TR** establece la obligación de llevar la planilla electrónica, para lo cual el empleador "
  "debe mantener actualizados los datos de sus trabajadores[[fn:Ministerio de Trabajo y Promoción del Empleo. (2007). "
  "Decreto Supremo N.° 018-2007-TR, que establece disposiciones relativas al uso del documento denominado Planilla Electrónica. Diario Oficial El Peruano.]]. "
  "El sistema responde a estas exigencias: restringe el acceso mediante autenticación, almacena la contraseña "
  "cifrada con BCrypt y centraliza los datos para facilitar su actualización.")
H(3, "1.3.4. Aspecto tecnológico")
P("El Estado peruano impulsa la digitalización mediante la **Política Nacional de Transformación Digital al 2030**, "
  "aprobada por el Decreto Supremo N.° 085-2023-PCM[[fn:Presidencia del Consejo de Ministros. (2023). Decreto Supremo "
  "N.° 085-2023-PCM, que aprueba la Política Nacional de Transformación Digital al 2030. Diario Oficial El Peruano.]], "
  "que promueve la adopción de tecnologías digitales por parte de ciudadanos y empresas. En el plano técnico, Java "
  "y Angular se mantienen entre las tecnologías más utilizadas por los desarrolladores profesionales según la "
  "encuesta anual de Stack Overflow[[fn:Stack Overflow. (2024). 2024 Developer Survey: Technology. https://survey.stackoverflow.co/2024/technology]], "
  "y el ecosistema Spring ofrece componentes probados para seguridad (Spring Security, BCrypt), persistencia "
  "(Spring Data JPA) y servicios REST (Spring MVC). La arquitectura cliente-servidor con API REST permite, además, "
  "que en el futuro se construya una aplicación móvil que consuma los mismos servicios.")
H(3, "1.3.5. Aspecto ecológico")
P("La gestión del personal en legajos físicos implica impresiones, fotocopias y archivadores. La normativa de "
  "ecoeficiencia del sector público, aprobada por el **Decreto Supremo N.° 009-2009-MINAM**, promueve la reducción "
  "del consumo de papel y de otros recursos[[fn:Ministerio del Ambiente. (2009). Decreto Supremo N.° 009-2009-MINAM, "
  "Medidas de ecoeficiencia para el sector público. Diario Oficial El Peruano.]], una práctica que las empresas "
  "privadas también pueden adoptar. Al digitalizar el registro de empleados, el sistema reduce el uso de papel y de "
  "espacio físico de archivo, y disminuye los traslados para consultar documentos, contribuyendo a una gestión más "
  "sostenible.")

H(2, "1.4. Justificación del proyecto")
P("De acuerdo con el diagnóstico situacional y el análisis SEPTE realizado, la necesidad de ejecutar el presente "
  "proyecto se justifica porque:")
bullets([
    "**Se centraliza** la información del personal en una base de datos única, evitando duplicidades gracias a la "
    "validación del número de documento como dato único.",
    "**Permite** ubicar a un empleado por su documento en segundos y conocer su cargo y salario, mejorando la "
    "atención de consultas internas.",
    "**Se controla** que el salario registrado esté dentro del rango definido para cada cargo, reduciendo errores "
    "que impactan en la planilla.",
    "**Se protege** la información con un inicio de sesión seguro (contraseña cifrada con BCrypt y token JWT), "
    "alineado con la Ley N.° 29733 y su reglamento.",
    "**Se reduce** el uso de papel y el costo de licencias al emplear tecnologías de código abierto.",
], numbered="abcde")
P("**Aporte e impacto.** Para las **empresas**, el sistema mejora la productividad del área administrativa y la "
  "calidad de la información para la toma de decisiones (por ejemplo, conocer la planilla mensual activa). Para las "
  "**personas**, los trabajadores ven sus datos registrados correctamente y protegidos. Para la **sociedad**, una "
  "mejor gestión del personal facilita la formalización laboral y el cumplimiento de la normativa.")

# CAPÍTULO 2 ----------------------------------------------------------------
H(1, "CAPÍTULO 2\nDESCRIPCIÓN DEL PROYECTO", "CAPÍTULO 2. Descripción del proyecto", new_page=True)
P("**Gestión de Personales** es una aplicación web empresarial para administrar el personal de una organización. "
  "El usuario administrador inicia sesión con su correo y contraseña y accede a un panel con indicadores (total de "
  "empleados, empleados activos, cargos y planilla mensual), al módulo de **Empleados** (registrar, editar, "
  "eliminar, listar y buscar por documento) y al módulo de **Cargos y salarios** (consultar el rango salarial, el "
  "promedio pagado y la cantidad de empleados por cargo).")
P("**Herramientas y software.** En el *backend* se utilizó Java 17, Spring Boot 3.4 (Spring MVC, Spring Data JPA, "
  "Spring Security, Bean Validation), Lombok, la librería JJWT y MySQL 8. En el *frontend* se utilizó Angular 19 "
  "(componentes *standalone*, *signals*, formularios reactivos, `HttpClient` e interceptores) con TypeScript y SCSS. "
  "La infraestructura objetivo es un servidor (local o en la nube) con JDK 17 y MySQL, y un servidor web para los "
  "archivos estáticos de Angular.")
P("**Niveles de seguridad.** (1) Autenticación mediante un servicio REST de *login* que valida usuario y contraseña "
  "almacenados en la BD; (2) contraseñas cifradas con `BCryptPasswordEncoder` (hash con *salt*, nunca en texto plano); "
  "(3) autorización sin estado con token **JWT** firmado (HS384) con expiración de 8 horas; (4) todos los endpoints, "
  "excepto el de *login*, exigen el encabezado `Authorization: Bearer`; (5) política CORS que solo admite el origen "
  "del *frontend*; (6) validación de datos en el cliente y en el servidor (Bean Validation) y manejo centralizado de "
  "errores que no expone detalles internos.")
P("**Formas de ingreso de dinero previstas.** Se plantea un modelo **SaaS** (*software como servicio*) con una "
  "suscripción mensual por empresa según el número de empleados (por ejemplo, plan básico de hasta 25 empleados y "
  "plan estándar de hasta 100), un cobro único por implementación y migración de datos desde hojas de cálculo, y "
  "servicios de soporte y personalización (nuevos reportes o módulos).")

H(2, "2.1. Objetivos")
P("**Objetivo general:** desarrollar una aplicación web empresarial con Spring Framework en el *backend* y Angular "
  "en el *frontend* que permita gestionar de forma segura la información de los empleados, sus cargos y salarios, "
  "aplicando buenas prácticas y patrones de diseño.")
P("**Objetivos específicos (SMART):**")
smart = [
    ("Objetivo 1", "Reducir en **60 %** el tiempo promedio de registro o actualización de los datos de un empleado "
     "(de 10 minutos con hojas de cálculo a 4 minutos o menos) durante las **4 semanas** siguientes a la "
     "implementación del sistema.",
     "%Reducción = 1 − (TiempoConSistema / TiempoSinSistema)",
     "**TiempoConSistema:** tiempo promedio que toma registrar o editar un empleado usando el sistema.\n"
     "**TiempoSinSistema:** tiempo promedio que tomaba la misma tarea antes del sistema (línea base: 10 min)."),
    ("Objetivo 2", "Lograr que el **95 %** de las búsquedas de empleados por número de documento y de las consultas "
     "de cargo y salario se resuelvan en **menos de 5 segundos** durante el **primer mes** de uso.",
     "%Consultas rápidas = (ConsultasMenores5s / TotalConsultas) × 100",
     "**ConsultasMenores5s:** número de búsquedas resueltas en menos de 5 segundos.\n"
     "**TotalConsultas:** número total de búsquedas realizadas en el periodo."),
    ("Objetivo 3", "Asegurar que el **100 %** de las contraseñas se almacenen cifradas con BCrypt y que el **100 %** "
     "de las pruebas automatizadas de la capa de acceso a datos y del servicio de *login* sean exitosas antes de la "
     "**sustentación final (Sesión 13)**.",
     "%Pruebas exitosas = (PruebasExitosas / PruebasEjecutadas) × 100",
     "**PruebasExitosas:** pruebas JUnit que finalizan sin fallas ni errores.\n"
     "**PruebasEjecutadas:** total de pruebas ejecutadas con `mvn test` (resultado obtenido: 19/19 = 100 %)."),
]
for i, (n, obj, ind, donde) in enumerate(smart, 1):
    c = caption("Tabla", f"Objetivo específico {i} y su indicador")
    c.paragraph_format.keep_with_next = True
    c.paragraph_format.space_after = Pt(4)
    t = doc.add_table(rows=3, cols=2)
    t.style = doc.styles["Table Grid"]
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_widths(t, [3, 13])
    for row, (k, v) in zip(t.rows, ((n, obj), ("Indicador", ind), ("Donde", donde))):
        row.cells[0].width = Cm(3)
        row.cells[1].width = Cm(13)
        row.cells[0].text = ""
        rr = row.cells[0].paragraphs[0].add_run(k)
        rr.bold = True
        rr.font.size = Pt(10)
        shade(row.cells[0], "DCE6F2")
        row.cells[1].text = ""
        for j, line in enumerate(v.split("\n")):
            para = row.cells[1].paragraphs[0] if j == 0 else row.cells[1].add_paragraph()
            para.alignment = WD_ALIGN_PARAGRAPH.LEFT
            para.paragraph_format.space_after = Pt(2)
            rich(para, line)
            for r in para.runs:
                r.font.size = Pt(10)
                if k == "Indicador":
                    r.font.name = "Cambria Math"
                    r.italic = True
    doc.add_paragraph().paragraph_format.space_after = Pt(4)

H(2, "2.2. Alcance")
P("El presente proyecto comprendió las fases de **análisis** (diagnóstico, requerimientos y casos de uso), "
  "**diseño** (arquitectura en capas, modelo de datos y prototipo de interfaz), **construcción** (API REST en Spring "
  "Boot y aplicación Angular), **pruebas** (unitarias, de la capa de acceso a datos y de integración del *login*) y "
  "**documentación** (informe, guía de instalación, manual de usuario, presentación y video). Asimismo, el proyecto "
  "abarcó hasta la etapa de **despliegue en un entorno local de demostración**; la puesta en producción en una "
  "empresa piloto queda como siguiente etapa.")
P("**Funcionamiento y lógica.** La aplicación sigue una arquitectura cliente-servidor en capas. El *frontend* "
  "Angular envía peticiones HTTP con datos en formato JSON; un interceptor agrega el token JWT y muestra el indicador "
  "de carga. En el *backend*, el filtro de seguridad valida el token, el controlador REST recibe la petición y "
  "valida los datos, el servicio aplica las reglas de negocio (documento único, salario dentro del rango del cargo, "
  "no eliminar cargos con empleados) y el repositorio Spring Data JPA persiste la información en MySQL. Las "
  "respuestas de error se devuelven con un formato uniforme que el *frontend* convierte en mensajes de advertencia o "
  "error para el usuario.")
P("**Funcionalidades incluidas en el alcance:**")
table(["N.°", "Funcionalidad", "Servicio REST", "Pantalla"], [
    ["1", "Iniciar sesión con correo y contraseña cifrada (BCrypt)", "POST /api/auth/login", "Login"],
    ["2", "Registrar empleado", "POST /api/empleados", "Empleados – Nuevo"],
    ["3", "Editar datos personales y laborales", "PUT /api/empleados/{id}", "Empleados – Editar"],
    ["4", "Eliminar empleado (con confirmación)", "DELETE /api/empleados/{id}", "Empleados"],
    ["5", "Buscar empleado por número de documento", "GET /api/empleados/documento/{n}\nGET /api/empleados?documento=", "Empleados – Buscar"],
    ["6", "Listar empleados", "GET /api/empleados", "Empleados"],
    ["7", "Consultar cargos y salarios", "GET /api/cargos", "Cargos y salarios"],
    ["8", "Mantener cargos (registrar, editar, eliminar)", "POST / PUT / DELETE /api/cargos", "Cargos y salarios"],
    ["9", "Panel de indicadores", "GET /api/empleados/resumen", "Inicio"],
    ["10", "Cerrar sesión", "—", "Menú lateral"],
], widths=[1, 6.5, 5, 3.5], title="Funcionalidades incluidas en el alcance del proyecto")
P("**Fuera del alcance:** el cálculo de la planilla (descuentos, AFP/ONP, gratificaciones), la generación de boletas "
  "de pago, la gestión de asistencia y la administración de múltiples usuarios con distintos roles.")
P("**Documentación entregada que sustenta el desarrollo:**")
table(["Documento / archivo", "Descripción"], [
    ["Informe del proyecto (.docx / .doc / .pdf)", "El presente documento, elaborado sobre la plantilla institucional."],
    ["backend/", "Código fuente de la API REST (Spring Boot, Maven) con sus pruebas automatizadas."],
    ["frontend/", "Código fuente de la aplicación Angular."],
    ["database/script_bd_gestion_personales.sql", "Script de creación de la base de datos, tablas y datos iniciales."],
    ["docs/diagramas/", "Diagramas de casos de uso, arquitectura, clases, entidad-relación, flujo de login y cronograma."],
    ["docs/capturas/", "Evidencias de funcionamiento (pantallas, mensajes, servicios REST, base de datos y pruebas)."],
    ["README.md", "Guía rápida de instalación y ejecución."],
    ["Presentación (.pptx)", "Diapositivas para la sustentación del proyecto."],
], widths=[6, 10], title="Documentación entregada")

H(2, "2.3. Ventaja comparativa")
P("Mediante la técnica de *benchmarking* se comparó la solución con las dos alternativas más comunes en el "
  "contexto de estudio: la gestión con hojas de cálculo y la contratación de un software de recursos humanos "
  "comercial en la nube.")
table(["Funcionalidad", "Hojas de cálculo", "Software RR.HH. comercial", "Gestión de Personales"], [
    ["Registro centralizado de empleados", "X", "X", "X"],
    ["Búsqueda inmediata por número de documento", "", "X", "X"],
    ["Validación de documento único (sin duplicados)", "", "X", "X"],
    ["Consulta de cargos con rango y promedio salarial", "", "X", "X"],
    ["Validación del salario según el rango del cargo", "", "", "X"],
    ["Acceso con contraseña cifrada (BCrypt) y token JWT", "", "X", "X"],
    ["Mensajes claros de éxito, advertencia y error", "", "X", "X"],
    ["Acceso web desde cualquier navegador y diseño adaptable", "", "X", "X"],
    ["Sin costo de licencias (código abierto)", "", "", "X"],
    ["Código fuente adaptable a la empresa", "X", "", "X"],
    ["Cálculo de planilla y boletas", "", "X", ""],
], widths=[6.6, 3, 3.4, 3], title="Cuadro comparativo de funcionalidades (benchmarking)")
P("La ventaja comparativa de **Gestión de Personales** es ofrecer las funciones esenciales de un software comercial "
  "(registro, búsqueda, seguridad y consulta de salarios) **sin costo de licencias**, con reglas de negocio propias "
  "de las MYPE (como la validación del salario por cargo) y con un código que puede adaptarse a cada empresa.")

H(2, "2.4. Ubicación e institución responsable del proyecto")
P("La solución está dirigida al **área de administración o recursos humanos de micro y pequeñas empresas de Lima "
  "Metropolitana**. El espacio virtual donde se aloja es un servidor de aplicaciones con Java 17 y MySQL 8 (local o "
  "en la nube) y un servidor web para el *frontend*; los usuarios acceden desde el navegador de sus computadoras "
  "de oficina o dispositivos móviles.")
P("La institución responsable del desarrollo es el **Grupo 5** de la carrera de **Computación e Informática** de la "
  "**Escuela de Tecnología del Instituto de Educación Superior CIBERTEC**, en el marco del curso Desarrollo de "
  "Aplicaciones Web I.")

H(2, "2.5. Organización del proyecto")
P("El equipo se organizó asignando roles según las fortalezas de cada integrante:")
table(["Rol", "Cant.", "Responsable", "Perfil del puesto"], [
    ["Jefa de proyecto / Coordinadora", "1", "Peralta Monja, Mary Cruz",
     "Planifica el cronograma, coordina reuniones, consolida el informe y controla los entregables."],
    ["Analista de sistemas y base de datos", "1", "Apaza Arias, Jorge Alexis",
     "Levanta requerimientos, elabora casos de uso, el modelo entidad-relación y el script SQL."],
    ["Programador backend y QA", "1", "Villanueva Chappa, Luis Alberto",
     "Implementa la API REST con Spring Boot, la seguridad (BCrypt, JWT) y las pruebas JUnit."],
    ["Programadora frontend y UX", "1", "Yupa Arias, Lurgia Alida",
     "Implementa la aplicación Angular, el diseño de interfaz, las animaciones y los mensajes."],
    ["Analista financiero (rol compartido)", "—", "Peralta Monja / Apaza Arias",
     "Estima costos y define el modelo de ingresos (suscripción SaaS)."],
    ["Asesor legal (rol compartido)", "—", "Yupa Arias / Villanueva Chappa",
     "Revisa el cumplimiento de la Ley N.° 29733 y su reglamento en el tratamiento de datos."],
], widths=[4, 1.2, 4.3, 6.5], title="Organización del equipo del proyecto")

H(2, "2.6. Beneficiarios directos e indirectos")
P("**Beneficiarios directos:**")
bullets([
    "**Administradores y personal de recursos humanos de las MYPE**, que usan el sistema para registrar, buscar y "
    "consultar la información del personal en menos tiempo y con menos errores.",
    "**Dueños y gerentes de las empresas**, que obtienen información confiable (planilla activa, empleados por cargo) "
    "para tomar decisiones.",
    "**Integrantes del Grupo 5 (desarrolladores)**, que aplican y consolidan competencias en Spring Boot, Angular, "
    "seguridad y pruebas.",
])
P("**Beneficiarios indirectos:**")
bullets([
    "**Trabajadores de las empresas**, cuyos datos personales se mantienen correctos, actualizados y protegidos.",
    "**Entidades del Estado (SUNAT, MTPE)**, que reciben información más ordenada cuando la empresa formaliza a su "
    "personal en planilla.",
    "**Proveedores de servicios de TI y de alojamiento**, que pueden ofrecer infraestructura y soporte a las empresas "
    "que adopten la solución.",
])

# CAPÍTULO 3 ----------------------------------------------------------------
H(1, "CAPÍTULO 3\nDESARROLLO DEL PROYECTO", "CAPÍTULO 3. Desarrollo del proyecto", new_page=True)
H(2, "3.1. Cronograma de actividades")
P("El proyecto se desarrolló durante el semestre 2026-II, con el avance del 50 % en la Sesión 11 y la "
  "presentación final en la Sesión 13.")
table(["N.°", "Actividad", "Inicio", "Fin", "Responsable"], [
    ["1", "Análisis del problema y diagnóstico SEPTE", "07/09/2026", "13/09/2026", "Todo el equipo"],
    ["2", "Definición de objetivos SMART y alcance", "14/09/2026", "18/09/2026", "M. Peralta"],
    ["3", "Diseño de base de datos y arquitectura", "21/09/2026", "27/09/2026", "J. Apaza"],
    ["4", "Backend: entidades y repositorios (JPA, Lombok)", "28/09/2026", "07/10/2026", "L. Villanueva"],
    ["5", "Servicio REST de login con Spring Security y BCrypt", "08/10/2026", "14/10/2026", "L. Villanueva"],
    ["6", "Pruebas de la capa de acceso a datos", "15/10/2026", "20/10/2026", "L. Villanueva / J. Apaza"],
    ["7", "Avance del proyecto 50 % (Sesión 11)", "21/10/2026", "21/10/2026", "Todo el equipo"],
    ["8", "API REST de empleados y cargos (GET, POST, PUT, DELETE)", "22/10/2026", "31/10/2026", "L. Villanueva"],
    ["9", "Frontend Angular: login, empleados y cargos", "02/11/2026", "15/11/2026", "L. Yupa"],
    ["10", "Mensajes, animaciones y diseño de la interfaz", "16/11/2026", "21/11/2026", "L. Yupa"],
    ["11", "Pruebas integrales y corrección de errores", "23/11/2026", "28/11/2026", "Todo el equipo"],
    ["12", "Informe final, presentación y video demo reel", "30/11/2026", "07/12/2026", "M. Peralta"],
    ["13", "Sustentación final (Sesión 13)", "09/12/2026", "09/12/2026", "Todo el equipo"],
], widths=[1, 7.2, 2.3, 2.3, 3.2], title="Cronograma de actividades")
figure(DIA / "cronograma.png", "Diagrama de Gantt del proyecto", width_cm=16)

H(2, "3.2. Evaluación tecnológica")
P("Se evaluaron las tecnologías considerando lo solicitado en el plan de proyecto del curso, la madurez de cada "
  "herramienta, su licencia y la curva de aprendizaje del equipo.")
table(["Componente", "Tecnología elegida", "Versión", "Justificación"], [
    ["Lenguaje backend", "Java", "17 (LTS)", "Lenguaje empresarial tipado, multiplataforma; requisito del curso."],
    ["Framework backend", "Spring Boot", "3.4.5", "Configuración automática, servidor Tomcat embebido, ecosistema Spring."],
    ["Servicios REST", "Spring MVC", "6.2", "`@RestController` y mapeo de GET, POST, PUT y DELETE."],
    ["Persistencia", "Spring Data JPA / Hibernate", "3.4 / 6.6", "Repositorios con consultas derivadas, sin SQL repetitivo."],
    ["Seguridad", "Spring Security + BCrypt + JJWT", "6.4 / 0.12.6", "Cifrado de contraseñas y autenticación sin estado."],
    ["Código repetitivo", "Lombok", "1.18", "`@Getter`, `@Setter`, `@Builder`, `@RequiredArgsConstructor`."],
    ["Base de datos", "MySQL", "8.0", "Motor relacional libre y ampliamente usado en el mercado."],
    ["Frontend", "Angular + TypeScript", "19.2", "Componentes standalone, signals, formularios reactivos, HttpClient."],
    ["Pruebas", "JUnit 5, Mockito, MockMvc, H2", "—", "Pruebas de repositorios, servicios y controladores."],
    ["Construcción", "Maven / npm", "3.9 / 10", "Gestión de dependencias y empaquetado."],
    ["Diagramas", "Graphviz", "2.42", "Diagramas generados a partir de texto, versionables."],
], widths=[3, 4, 2.2, 6.8], title="Evaluación tecnológica de las herramientas empleadas")
P("**Patrones y buenas prácticas aplicados:** arquitectura en capas (*Controller – Service – Repository*), patrón "
  "**Repository** (Spring Data), **DTO** (*Data Transfer Object*) para no exponer las entidades, **inyección de "
  "dependencias** por constructor, **Builder** (Lombok), interfaces de servicio con su implementación, manejo "
  "centralizado de excepciones (`@RestControllerAdvice`), **Interceptor** y **Guard** en Angular, servicios "
  "*singleton* para mensajes y carga, y configuración externa en `application.properties`.")

H(2, "3.3. Productos y entregables")
P("A continuación se presentan los productos desarrollados según la especificación y el alcance del proyecto.")
H(3, "3.3.1. Diagramas de análisis y diseño")
figure(DIA / "casos_uso.png", "Diagrama de casos de uso", width_cm=9.5)
table(["Caso de uso", "Descripción", "Mensajes que muestra"], [
    ["CU01 Iniciar sesión", "Valida correo y contraseña contra la BD (BCrypt) y obtiene un JWT.",
     "Éxito: bienvenida · Advertencia: datos incompletos · Error: credenciales incorrectas"],
    ["CU02 Registrar empleado", "Registra un empleado validando documento único y salario del cargo.",
     "Éxito: registrado · Advertencia: formulario incompleto, duplicado, salario fuera de rango"],
    ["CU03 Editar datos personales", "Actualiza datos personales y laborales del empleado.",
     "Éxito: actualizado · Advertencia: datos inválidos"],
    ["CU04 Eliminar empleado", "Elimina previa confirmación, con animación de salida de la fila.",
     "Confirmación · Éxito: eliminado · Información: cancelado"],
    ["CU05 Buscar por documento", "Búsqueda exacta (8–12 caracteres) o parcial.",
     "Información: resultados · Advertencia: vacío / no encontrado"],
    ["CU06 Listar empleados", "Muestra la tabla de empleados con cargo, salario y estado.", "Error: sin conexión"],
    ["CU07 Consultar cargos y salarios", "Muestra rango salarial, promedio y cantidad de empleados por cargo.", "—"],
    ["CU08 Mantener cargos", "Registra, edita o elimina cargos (no elimina si tienen empleados).",
     "Éxito · Advertencia: cargo con empleados, rango inválido"],
    ["CU09 Ver panel de inicio", "Indicadores: total, activos, cargos y planilla mensual.", "—"],
    ["CU10 Cerrar sesión", "Finaliza la sesión previa confirmación.", "Información: sesión cerrada"],
], widths=[3.6, 6.4, 6], title="Especificación resumida de los casos de uso", font=9)
figure(DIA / "arquitectura.png", "Arquitectura de la solución en capas", width_cm=16)
figure(DIA / "clases.png", "Diagrama de clases del backend", width_cm=15.5)
figure(DIA / "er.png", "Modelo entidad-relación de la base de datos bd_gestion_personales", width_cm=12.5)
figure(DIA / "secuencia_login.png", "Flujo del servicio REST de login", width_cm=12)

H(3, "3.3.2. Módulos, modelos y componentes desarrollados")
P("**Backend (paquete `pe.edu.cibertec.gestionpersonales`):**")
table(["Paquete", "Componentes", "Responsabilidad"], [
    ["entity", "Usuario, Cargo, Empleado", "Entidades JPA anotadas con Lombok (@Getter, @Setter, @Builder)."],
    ["repository", "UsuarioRepository, CargoRepository, EmpleadoRepository", "Interfaces JpaRepository con consultas derivadas y JPQL."],
    ["dto", "LoginRequest/Response, EmpleadoDTO, CargoDTO, ResumenDTO, ApiError", "Objetos de transferencia con validaciones (@NotBlank, @Email, @Pattern…)."],
    ["service / service.impl", "AuthService, EmpleadoService, CargoService", "Reglas de negocio y conversión entidad ↔ DTO."],
    ["controller", "AuthController, EmpleadoController, CargoController", "Servicios REST (GET, POST, PUT, DELETE)."],
    ["security", "JwtService, JwtAuthFilter", "Generación y validación del token JWT."],
    ["config", "SecurityConfig, DataInitializer", "BCryptPasswordEncoder, CORS, reglas de acceso y datos iniciales."],
    ["exception", "GlobalExceptionHandler y excepciones propias", "Respuestas de error uniformes (400, 401, 404, 409, 500)."],
], widths=[3, 6, 7], title="Componentes del backend")
P("**Frontend (Angular 19):**")
table(["Carpeta", "Componentes", "Responsabilidad"], [
    ["core/services", "AuthService, EmpleadoService, CargoService", "Consumo de los servicios REST."],
    ["core/services", "ToastService, LoadingService, ConfirmService", "Mensajes (éxito, error, advertencia, información), carga y confirmación."],
    ["core/interceptors", "authInterceptor", "Agrega el JWT, activa el indicador de carga y gestiona la sesión expirada."],
    ["core/guards", "authGuard, guestGuard", "Protegen las rutas privadas y la pantalla de login."],
    ["shared", "LogoComponent, LoaderComponent, ToastContainer, ConfirmDialog, Icon", "Logo animado, indicador de carga, notificaciones, diálogo e íconos."],
    ["pages", "Login, Layout, Dashboard, Empleados, EmpleadoForm, Cargos", "Pantallas de la aplicación."],
], widths=[3.2, 6.3, 6.5], title="Componentes del frontend")

H(3, "3.3.3. Archivos de creación y configuración de los componentes")
P("La base de datos se crea con el script `database/script_bd_gestion_personales.sql` (ver Anexo 02) o "
  "automáticamente con Hibernate (`ddl-auto=update`). La configuración principal del *backend* es:")
code("""spring.datasource.url=jdbc:mysql://localhost:3306/bd_gestion_personales?createDatabaseIfNotExist=true
spring.datasource.username=root
spring.datasource.password=root
spring.jpa.hibernate.ddl-auto=update
app.jwt.expiration-ms=28800000
app.cors.allowed-origins=http://localhost:4200
app.admin.correo=lurgiayupa@gmail.com
app.admin.password=123          # se guarda cifrada con BCrypt al iniciar""", "application.properties (extracto)")
P("El usuario administrador se crea al iniciar la aplicación (`DataInitializer`), cifrando la contraseña con "
  "`passwordEncoder.encode(...)`. En la base de datos se observa el *hash* BCrypt y nunca el texto plano:")
figure(CAP / "34_bd_mysql_bcrypt.png", "Tablas en MySQL y contraseña almacenada con BCrypt", width_cm=16)

H(3, "3.3.4. Servicios web REST implementados")
table(["Método", "Endpoint", "Descripción", "Respuestas"], [
    ["POST", "/api/auth/login", "Login: valida credenciales (BCrypt) y devuelve JWT", "200, 400, 401"],
    ["GET", "/api/empleados", "Lista empleados (parámetro opcional ?documento=)", "200, 401"],
    ["GET", "/api/empleados/{id}", "Obtiene un empleado", "200, 404"],
    ["GET", "/api/empleados/documento/{numero}", "Busca por número de documento", "200, 404"],
    ["GET", "/api/empleados/resumen", "Indicadores del panel", "200"],
    ["POST", "/api/empleados", "Registra un empleado", "201, 400, 409"],
    ["PUT", "/api/empleados/{id}", "Actualiza un empleado", "200, 400, 404, 409"],
    ["DELETE", "/api/empleados/{id}", "Elimina un empleado", "200, 404"],
    ["GET", "/api/cargos", "Lista cargos con rango, promedio y n.° de empleados", "200"],
    ["POST / PUT / DELETE", "/api/cargos[/{id}]", "Mantenimiento de cargos", "201/200, 400, 404, 409"],
], widths=[2.4, 5.2, 5.9, 2.5], title="Servicios web REST del sistema", font=9)
P("Las siguientes evidencias muestran la ejecución real de cada servicio contra la base de datos MySQL:")
figure(CAP / "27_api_login_ok.png", "Servicio REST de login: credenciales correctas, respuesta con token JWT", width_cm=15.5)
figure(CAP / "28_api_login_validaciones.png", "Servicio REST de login: validaciones (401, 400) y acceso sin token", width_cm=15.5)
figure(CAP / "29_api_post_empleado.png", "POST /api/empleados: registro de un empleado (201 Created)", width_cm=13)
figure(CAP / "30_api_get_documento.png", "GET /api/empleados/documento/{n}: búsqueda por documento", width_cm=13)
figure(CAP / "31_api_put_empleado.png", "PUT /api/empleados/{id}: actualización de datos personales", width_cm=13)
figure(CAP / "32_api_delete_empleado.png", "DELETE /api/empleados/{id} y validación de reglas de negocio (404, 409)", width_cm=15.5)
figure(CAP / "33_api_get_cargos.png", "GET /api/cargos: consulta de cargos y salarios", width_cm=15.5)

H(3, "3.3.5. Archivos de pruebas y medios de validación de resultados")
P("Las pruebas se ubican en `backend/src/test/java` y se ejecutan con `mvn test` sobre una base de datos H2 en "
  "memoria (modo MySQL), de modo que no alteran los datos reales.")
table(["Clase de prueba", "Tipo", "Pruebas", "Qué verifica"], [
    ["EmpleadoRepositoryTest", "@DataJpaTest", "6", "**Insertar, actualizar, eliminar y listar** empleados; búsqueda por documento; consultas agregadas."],
    ["CargoRepositoryTest", "@DataJpaTest", "4", "**Insertar, actualizar, eliminar y listar** cargos."],
    ["UsuarioRepositoryTest", "@DataJpaTest", "1", "La contraseña se persiste cifrada con BCrypt y se valida con matches()."],
    ["EmpleadoServiceImplTest", "JUnit 5 + Mockito", "4", "Registro válido, documento duplicado, salario fuera de rango, documento inexistente."],
    ["AuthControllerTest", "@SpringBootTest + MockMvc", "4", "Login correcto (JWT), contraseña incorrecta (401), validación (400), acceso sin token (401)."],
    ["**Total**", "", "**19**", "**19 pruebas exitosas, 0 fallas, 0 errores (100 %)**"],
], widths=[4.2, 3.3, 1.5, 7], title="Pruebas automatizadas implementadas")
figure(CAP / "35_pruebas_unitarias.png", "Resultado de la ejecución de las pruebas (mvn test)", width_cm=16)
code("""@Test
@DisplayName("Actualizar: modifica los datos personales de un empleado")
void actualizarEmpleado() {
    Empleado guardado = empleadoRepository.save(nuevo("70000002", "Maria"));
    guardado.setNombres("Maria Fernanda");
    guardado.setTelefono("987654321");
    guardado.setSalario(new BigDecimal("4500"));
    empleadoRepository.saveAndFlush(guardado);

    Empleado actualizado = empleadoRepository.findById(guardado.getId()).orElseThrow();
    assertThat(actualizado.getNombres()).isEqualTo("Maria Fernanda");
    assertThat(actualizado.getSalario()).isEqualByComparingTo("4500");
}""", "Ejemplo: prueba de actualización en la capa de acceso a datos (EmpleadoRepositoryTest)")

H(2, "3.4. Recursos")
H(3, "3.4.1. Guía de instalación y configuración")
table(["Software", "Versión mínima", "Uso"], [
    ["JDK", "17", "Compilar y ejecutar el backend."],
    ["Apache Maven", "3.9", "Dependencias y ejecución del backend (o el Maven integrado del IDE)."],
    ["MySQL Server", "8.0", "Base de datos (usuario root / contraseña root, configurable)."],
    ["Node.js y npm", "20 / 10", "Dependencias y ejecución del frontend."],
    ["Navegador", "Chrome, Edge o Firefox actualizados", "Uso de la aplicación."],
], widths=[3.5, 4.5, 8], title="Requisitos de software")
P("**Pasos de instalación:**")
bullets([
    "Iniciar el servicio de MySQL y, opcionalmente, ejecutar `database/script_bd_gestion_personales.sql` (la "
    "aplicación crea la base de datos y las tablas automáticamente si no existen).",
    "Si el usuario o la contraseña de MySQL son distintos, editar `backend/src/main/resources/application.properties`.",
    "Ejecutar el backend: en la carpeta `backend`, ejecutar `mvn spring-boot:run` (o ejecutar la clase "
    "`GestionPersonalesApplication` desde el IDE). La API queda disponible en `http://localhost:8080`.",
    "Ejecutar el frontend: en la carpeta `frontend`, ejecutar `npm install` y luego `npm start`. La aplicación queda "
    "disponible en `http://localhost:4200`.",
    "Ingresar con el correo **lurgiayupa@gmail.com** y la contraseña **123**.",
    "Para ejecutar las pruebas: en la carpeta `backend`, ejecutar `mvn test`.",
], numbered=True)

H(3, "3.4.2. Manual de usuario")
P("**a) Inicio de sesión.** Al abrir la aplicación se muestra la pantalla de acceso con el logotipo animado (las "
  "figuras se dibujan, el logotipo aparece con un efecto de rebote y luego queda flotando). El usuario ingresa su "
  "correo y contraseña y presiona **Ingresar**.")
figure(CAP / "01_login.png", "Pantalla de inicio de sesión con logotipo animado")
P("Si el formulario está incompleto se muestra una **advertencia** (amarillo) y el formulario se sacude; si las "
  "credenciales no son válidas, el servidor responde 401 y se muestra un **mensaje de error** (rojo) “No se logró "
  "iniciar sesión”. Mientras se validan las credenciales se muestra el indicador de carga animado.")
figure(CAP / "03_login_error_credenciales.png", "Mensajes de advertencia (datos incompletos) y de error (credenciales incorrectas)")
figure(CAP / "04_cargando_login.png", "Indicador de carga animado mientras se validan las credenciales")
P("**b) Panel de inicio.** Tras un ingreso correcto aparece el mensaje de **éxito** “¡Bienvenido!” y el panel con "
  "los indicadores principales, los últimos empleados registrados y la distribución de empleados por cargo.")
figure(CAP / "05_dashboard_bienvenida.png", "Panel de inicio con mensaje de bienvenida")
P("**c) Listado de empleados.** En el menú **Empleados** se muestra la tabla con documento, nombre, cargo, salario, "
  "fecha de ingreso, estado y las acciones de editar y eliminar. Las filas aparecen con una animación escalonada.")
figure(CAP / "06_empleados_listado.png", "Listado de empleados")
P("**d) Registrar un empleado.** Con el botón **Nuevo empleado** se abre un formulario modal animado. Si se intenta "
  "guardar con campos obligatorios vacíos, los campos se marcan en rojo y aparece una advertencia.")
figure(CAP / "07_nuevo_empleado_validacion.png", "Validación del formulario de registro")
P("Al seleccionar el cargo se muestra el rango salarial permitido. Si el salario está fuera de ese rango, el sistema "
  "muestra la advertencia “Salario fuera de rango” y no permite guardar.")
figure(CAP / "08_salario_fuera_rango_warning.png", "Advertencia de salario fuera del rango del cargo")
figure(CAP / "09_formulario_completo.png", "Formulario de registro completo")
P("Al guardar correctamente se muestra el mensaje de **éxito** “Empleado registrado” y la nueva fila aparece al "
  "inicio de la tabla resaltada en verde.")
figure(CAP / "10_empleado_registrado_exito.png", "Mensaje de éxito al registrar un empleado")
P("Si el número de documento ya existe, el servidor responde 409 y se muestra la advertencia correspondiente.")
figure(CAP / "11_documento_duplicado_warning.png", "Advertencia de documento duplicado")
P("**e) Buscar por documento.** Se escribe el número en el buscador y se presiona **Buscar**. Con 8 o más caracteres "
  "se realiza una búsqueda exacta y con menos caracteres, una búsqueda parcial. El botón **Limpiar** vuelve a "
  "mostrar todos los empleados.")
figure(CAP / "12_busqueda_por_documento.png", "Búsqueda de un empleado por número de documento")
figure(CAP / "13_busqueda_no_encontrado.png", "Advertencia cuando no se encuentra el documento")
figure(CAP / "14_busqueda_vacia_warning.png", "Advertencia al buscar sin ingresar un documento")
P("**f) Editar datos personales.** Con el ícono de lápiz se abre el formulario con los datos cargados; al guardar se "
  "muestra el mensaje de **éxito** “Empleado actualizado”.")
figure(CAP / "15_editar_empleado.png", "Edición de los datos personales de un empleado")
figure(CAP / "16_empleado_actualizado_exito.png", "Mensaje de éxito al actualizar un empleado")
P("**g) Eliminar un empleado.** Con el ícono de papelera se abre un diálogo de confirmación con ícono animado. Al "
  "confirmar, la fila se resalta en rojo y se desliza fuera de la tabla, y se muestra el mensaje de **éxito**.")
figure(CAP / "17_confirmar_eliminacion.png", "Diálogo de confirmación de eliminación")
figure(CAP / "18_animacion_eliminar.png", "Animación de salida de la fila eliminada")
figure(CAP / "19_empleado_eliminado_exito.png", "Mensaje de éxito al eliminar un empleado")
P("**h) Error de conexión.** Si el servidor no está disponible, se muestra un **mensaje de error** “No se logró "
  "cargar los empleados” indicando que se verifique que la API esté en ejecución.")
figure(CAP / "20_error_sin_conexion.png", "Mensaje de error cuando no hay conexión con el servidor")
P("**i) Cargos y salarios.** El menú **Cargos y salarios** muestra cada cargo con su área, descripción, barra de "
  "rango salarial (mínimo, promedio y máximo) y la cantidad de empleados. Se puede filtrar por nombre o área y "
  "registrar, editar o eliminar cargos; si un cargo tiene empleados asignados, el sistema advierte que no se puede "
  "eliminar.")
figure(CAP / "21_cargos_salarios.png", "Consulta de cargos y salarios")
figure(CAP / "22_cargo_con_empleados_warning.png", "Advertencia al intentar eliminar un cargo con empleados")
P("**j) Cerrar sesión.** Con el ícono de salida del menú lateral se solicita confirmación y se muestra un mensaje "
  "informativo al cerrar la sesión.")
figure(CAP / "24_confirmar_cerrar_sesion.png", "Confirmación para cerrar sesión")
P("**Resumen de mensajes del sistema:**")
table(["Tipo", "Color", "Cuándo se muestra", "Ejemplos"], [
    ["Éxito", "Verde", "La operación se completó correctamente.", "¡Bienvenido!, Empleado registrado, Empleado actualizado, Empleado eliminado"],
    ["Error (no se logró)", "Rojo", "Credenciales incorrectas, error del servidor o sin conexión.", "No se logró iniciar sesión, No se logró cargar los empleados"],
    ["Advertencia (warning)", "Ámbar", "Datos incompletos o inválidos, o una regla de negocio no se cumple.", "Formulario incompleto, Salario fuera de rango, Documento duplicado, No encontrado"],
    ["Información", "Azul", "Resultado informativo o acción cancelada.", "Búsqueda completada, Operación cancelada, Sesión cerrada"],
], widths=[3, 1.8, 5.2, 6], title="Tipos de mensajes de la aplicación")

H(3, "3.4.3. Video demo reel")
P("Como entregable adicional se elabora un video estructurado de 3 a 5 minutos, que no reemplaza a la "
  "sustentación, según el siguiente guion:")
table(["Tiempo", "Segmento", "Contenido"], [
    ["0:00 – 0:30", "Presentación", "Nombre del producto, curso, Grupo 5 e integrantes; problema que resuelve."],
    ["0:30 – 1:00", "Arquitectura", "Diagrama de capas: Angular → API REST Spring Boot → MySQL; seguridad BCrypt + JWT."],
    ["1:00 – 1:40", "Login", "Login con datos incompletos (advertencia), contraseña incorrecta (error) y acceso correcto."],
    ["1:40 – 3:00", "Empleados", "Registrar (validaciones y éxito), buscar por documento, editar y eliminar con animación."],
    ["3:00 – 3:40", "Cargos y salarios", "Consulta de rangos y promedios; advertencia al eliminar un cargo con empleados."],
    ["3:40 – 4:20", "Evidencia técnica", "Servicios REST (GET, POST, PUT, DELETE), hash BCrypt en MySQL y `mvn test` (19/19)."],
    ["4:20 – 4:50", "Cierre", "Conclusiones e impacto del proyecto."],
], widths=[2.5, 3, 10.5], title="Guion del video demo reel")

# CONCLUSIONES Y RECOMENDACIONES --------------------------------------------
H(1, "CONCLUSIONES Y RECOMENDACIONES", "Conclusiones y recomendaciones", new_page=True)
H(2, "Conclusiones", "Conclusiones")
bullets([
    "En cuanto al problema identificado, el diagnóstico SEPTE confirmó que las MYPE —el 99,1 % de las empresas "
    "formales del país— necesitan herramientas digitales de bajo costo para ordenar la información de su personal "
    "en un mercado laboral con 70,9 % de informalidad; **Gestión de Personales** responde a esa necesidad "
    "centralizando el registro, la búsqueda por documento y la consulta de cargos y salarios.",
    "La combinación de Spring MVC, Spring Data JPA, Lombok y Spring Security permitió implementar una API REST "
    "completa (GET, POST, PUT y DELETE) con un servicio de *login* cuyas credenciales residen en MySQL y cuya "
    "contraseña se almacena cifrada con BCryptPasswordEncoder, cumpliendo la especificación del curso y la exigencia "
    "de proteger los datos personales establecida en la Ley N.° 29733 y su reglamento.",
    "Las 19 pruebas automatizadas (insertar, actualizar, eliminar y listar en la capa de acceso a datos, reglas de "
    "negocio y *login*) se ejecutaron con 100 % de éxito, y la aplicación Angular consume todos los servicios REST "
    "informando cada resultado con mensajes de éxito, advertencia o error, lo que reduce los errores del usuario y "
    "evidencia la calidad y la aplicabilidad de la solución.",
], numbered=True)
H(2, "Recomendaciones", "Recomendaciones")
bullets([
    "Considerando que la solución se probó en un entorno de demostración, se recomienda realizar un piloto en una "
    "MYPE real durante al menos cuatro semanas para medir los indicadores SMART (tiempo de registro y de búsqueda) "
    "con usuarios reales antes de su despliegue definitivo.",
    "Se sugiere ampliar el sistema con gestión de múltiples usuarios y roles, auditoría de cambios, recuperación de "
    "contraseña por correo y la exportación de reportes a Excel y PDF; y, para producción, almacenar la clave JWT y "
    "las credenciales de la base de datos en variables de entorno y publicar la aplicación con HTTPS.",
    "Para quienes desarrollen un proyecto similar, se recomienda diseñar desde el inicio un formato uniforme de "
    "respuestas de error en la API y un servicio central de mensajes en el *frontend*, así como escribir las pruebas "
    "de la capa de acceso a datos junto con los repositorios, pues ello facilita detectar errores temprano.",
], numbered=True)

# GLOSARIO -------------------------------------------------------------------
H(1, "GLOSARIO", "Glosario", new_page=True)
glos = [
    ("API REST", "Interfaz de programación que expone recursos mediante HTTP usando los métodos GET, POST, PUT y DELETE y datos en formato JSON."),
    ("BCrypt", "Algoritmo de *hash* adaptativo con *salt* para almacenar contraseñas de forma segura; en Spring se usa mediante `BCryptPasswordEncoder`."),
    ("CORS", "*Cross-Origin Resource Sharing*: mecanismo que define qué orígenes web pueden consumir una API."),
    ("DTO", "*Data Transfer Object*: objeto que transporta datos entre capas sin exponer las entidades de la base de datos."),
    ("Endpoint", "URL concreta de un servicio REST asociada a un método HTTP."),
    ("Entidad JPA", "Clase Java mapeada a una tabla de la base de datos mediante anotaciones como `@Entity` y `@Table`."),
    ("Hash", "Resultado de aplicar una función unidireccional a un dato; no permite recuperar el valor original."),
    ("Interceptor", "Componente de Angular que procesa todas las peticiones HTTP; aquí agrega el token y controla el indicador de carga."),
    ("JWT", "*JSON Web Token*: token firmado que contiene la identidad del usuario y una fecha de expiración (RFC 7519)."),
    ("Lombok", "Librería que genera automáticamente *getters*, *setters*, constructores y *builders* mediante anotaciones."),
    ("MYPE", "Micro y pequeña empresa."),
    ("ORM", "*Object-Relational Mapping*: técnica que relaciona objetos del programa con tablas relacionales (Hibernate)."),
    ("SaaS", "*Software as a Service*: modelo en el que el software se ofrece mediante suscripción y se usa por internet."),
    ("SEPTE", "Análisis de los factores Social, Económico, Político, Tecnológico y Ecológico del entorno."),
    ("SMART", "Criterios para formular objetivos: específicos, medibles, alcanzables, relevantes y con plazo definido."),
    ("Spring Boot", "Marco de trabajo que simplifica la creación de aplicaciones Spring con configuración automática y servidor embebido."),
    ("Spring Data JPA", "Módulo de Spring que genera la implementación de repositorios de acceso a datos a partir de interfaces."),
    ("Spring Security", "Módulo de Spring para la autenticación, la autorización y la protección de aplicaciones."),
    ("Toast", "Notificación breve y no intrusiva que aparece en una esquina de la pantalla y desaparece sola."),
]
table(["Término", "Definición"], [[f"**{a}**", b] for a, b in glos], widths=[3.5, 12.5], title="Glosario de términos", source=None)

# BIBLIOGRAFÍA ---------------------------------------------------------------
H(1, "BIBLIOGRAFÍA", "Bibliografía", new_page=True)
biblio = [
    "Andina. (2025). *Perú: número de empresas formales creció el 2024 y suman 2.34 millones*. https://andina.pe/agencia/noticia-peru-numero-empresas-formales-crecio-2024-y-suman-234-millones-1029970.aspx",
    "Angular. (2025). *Angular documentation*. Google. https://angular.dev",
    "Congreso de la República del Perú. (2011). *Ley N.° 29733, Ley de Protección de Datos Personales*. Diario Oficial El Peruano.",
    "El Peruano. (2025). *Minjusdh: el lunes 31 regirá nuevo reglamento de ley de protección de datos personales*. https://www.elperuano.pe/noticia/266995-minjusdh-el-lunes-31-regira-nuevo-reglamento-de-ley",
    "Gestión. (2025). *Informalidad laboral disminuye, pero sigue siendo elevada*. https://gestion.pe/economia/informalidad-laboral-disminuye-pero-sigue-siendo-elevada-trabajo-empleo-mtpe-inei-noticia/",
    "Instituto Nacional de Estadística e Informática. (2025). *Población ocupada del país alcanzó 17 millones 322 mil 900 personas en el año 2024*. https://www.gob.pe/institucion/inei/noticias/1110094-poblacion-ocupada-del-pais-alcanzo-17-millones-322-mil-900-personas-en-el-ano-2024",
    "Jones, M., Bradley, J., & Sakimura, N. (2015). *JSON Web Token (JWT)* (RFC 7519). Internet Engineering Task Force. https://www.rfc-editor.org/rfc/rfc7519",
    "Ministerio de Justicia y Derechos Humanos. (2024). *Decreto Supremo N.° 016-2024-JUS, que aprueba el Reglamento de la Ley N.° 29733*. https://www.congreso.gob.pe/Docs/DGP/DIDP/files/ds_016-2024-jus.pdf",
    "Ministerio de Justicia y Derechos Humanos. (2024). *Ejecutivo aprueba nuevo reglamento de la Ley de Protección de Datos Personales*. https://www.gob.pe/institucion/minjus/noticias/1067368-ejecutivo-aprueba-nuevo-reglamento-de-la-ley-de-proteccion-de-datos-personales",
    "Ministerio de la Producción. (2025). *PRODUCE: Perú cerró el 2024 con 2.34 millones de empresas formales*. https://www.gob.pe/institucion/produce/noticias/1168972-produce-peru-cerro-el-2024-con-2-34-millones-de-empresas-formales",
    "Ministerio de Trabajo y Promoción del Empleo. (2007). *Decreto Supremo N.° 018-2007-TR, disposiciones relativas al uso de la Planilla Electrónica*. Diario Oficial El Peruano.",
    "Ministerio del Ambiente. (2009). *Decreto Supremo N.° 009-2009-MINAM, Medidas de ecoeficiencia para el sector público*. Diario Oficial El Peruano.",
    "Oracle. (2024). *MySQL 8.0 reference manual*. https://dev.mysql.com/doc/refman/8.0/en/",
    "Perú21. (2024). *El 94.3% de trabajadores del área rural son informales*. https://peru21.pe/economia/el-943-de-trabajadores-del-area-rural-son-informales/",
    "Presidencia del Consejo de Ministros. (2023). *Decreto Supremo N.° 085-2023-PCM, que aprueba la Política Nacional de Transformación Digital al 2030*. Diario Oficial El Peruano.",
    "Project Lombok. (2025). *Project Lombok features*. https://projectlombok.org/features/",
    "Spring. (2025). *Spring Boot reference documentation*. VMware Tanzu. https://docs.spring.io/spring-boot/",
    "Spring. (2025). *Spring Data JPA reference documentation*. VMware Tanzu. https://docs.spring.io/spring-data/jpa/reference/",
    "Spring. (2025). *Spring Security reference: Password storage*. VMware Tanzu. https://docs.spring.io/spring-security/reference/features/authentication/password-storage.html",
    "Stack Overflow. (2024). *2024 Developer Survey: Technology*. https://survey.stackoverflow.co/2024/technology",
    "Walls, C. (2022). *Spring in action* (6.ª ed.). Manning Publications.",
]
for b in biblio:
    p = P(b)
    p.paragraph_format.left_indent = Cm(1.25)
    p.paragraph_format.first_line_indent = Cm(-1.25)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT

# ANEXOS ---------------------------------------------------------------------
H(1, "ANEXOS", "Anexos", new_page=True)
H(2, "Anexo 01: Cumplimiento de la especificación y rúbrica del proyecto", "Anexo 01. Cumplimiento de la especificación y rúbrica")
table(["Requisito del plan de proyecto", "Cómo se cumple", "Evidencia"], [
    ["Backend Java con Spring Data, Lombok, Spring MVC y Spring Security", "Spring Boot 3.4 con los cuatro componentes combinados.", "3.3.2, Figura de arquitectura"],
    ["Frontend en Angular", "Angular 19 con componentes standalone.", "3.3.2, 3.4.2"],
    ["Servicio REST de login con usuario y password en BD", "POST /api/auth/login contra la tabla usuario.", "Figuras de API login"],
    ["Password cifrado con BCryptPasswordEncoder", "Hash $2a$10$… en la columna password.", "Figura MySQL/BCrypt"],
    ["Servicios REST GET, POST, PUT y DELETE que persisten en BD", "EmpleadoController y CargoController.", "3.3.4"],
    ["Aplicación Angular que consume todos los servicios", "EmpleadoService, CargoService y AuthService.", "3.4.2"],
    ["Pruebas de insertar, actualizar, eliminar y listar (capa de datos)", "EmpleadoRepositoryTest y CargoRepositoryTest.", "3.3.5"],
    ["Diagnóstico SEPTE con fuentes en pie de página", "Cinco variables con notas al pie y gráficos.", "1.3"],
    ["Al menos dos objetivos SMART", "Tres objetivos con indicador y plazo.", "2.1"],
    ["Justificación y beneficiarios", "Aporte a empresas, personas y sociedad; directos e indirectos.", "1.4, 2.6"],
    ["Conclusiones y recomendaciones (máximo tres)", "Tres conclusiones y tres recomendaciones.", "Conclusiones y recomendaciones"],
    ["Formato: A4, márgenes 3/2.5 cm, Arial 11, interlineado simple", "Configurado en este documento.", "—"],
], widths=[5.6, 6, 4.4], title="Matriz de cumplimiento de la especificación del proyecto", font=9)

H(2, "Anexo 02: Script de la base de datos", "Anexo 02. Script de la base de datos")
sql = (ROOT / "database" / "script_bd_gestion_personales.sql").read_text(encoding="utf-8")
sql = sql.split("-- Usuario administrador")[0].strip()
code(sql, "database/script_bd_gestion_personales.sql (creación de tablas)")

H(2, "Anexo 03: Código fuente principal", "Anexo 03. Código fuente principal")
src = ROOT / "backend" / "src" / "main" / "java" / "pe" / "edu" / "cibertec" / "gestionpersonales"


def strip_imports(text):
    lines = [l for l in text.splitlines() if not l.startswith("import ") and not l.startswith("package ")]
    return "\n".join(lines).strip()


code(strip_imports((src / "service" / "impl" / "AuthServiceImpl.java").read_text()), "AuthServiceImpl.java – servicio de login con BCrypt")
code(strip_imports((src / "controller" / "EmpleadoController.java").read_text()), "EmpleadoController.java – servicios REST GET, POST, PUT y DELETE")
code(strip_imports((src / "config" / "SecurityConfig.java").read_text()), "SecurityConfig.java – Spring Security, BCryptPasswordEncoder y CORS")
fe = ROOT / "frontend" / "src" / "app" / "core"
code(strip_imports((fe / "services" / "empleado.service.ts").read_text()), "empleado.service.ts – consumo de los servicios REST desde Angular")
code(strip_imports((fe / "services" / "toast.service.ts").read_text()), "toast.service.ts – servicio central de mensajes")

H(2, "Anexo 04: Evidencias adicionales", "Anexo 04. Evidencias adicionales")
figure(CAP / "02_login_validacion_warning.png", "Validación del formulario de login")
figure(CAP / "23_cargando_datos.png", "Indicador de carga al consultar datos")
figure(CAP / "25_sesion_cerrada.png", "Mensaje informativo al cerrar sesión")
figure(CAP / "26_login_movil.png", "Vista de la pantalla de inicio de sesión en un teléfono móvil", width_cm=6)

# ---------------------------------------------------------------------------
# 7. Rellenar índices
# ---------------------------------------------------------------------------
def build_at(anchor, builder):
    # se construye al final del documento y luego se mueve tras el ancla
    start = len(list(body.iterchildren()))
    builder()
    new = list(body.iterchildren())[start - 1:-1]  # excluye sectPr
    pos = anchor._p
    for el in new:
        pos.addnext(el)
        pos = el
    body.remove(anchor._p)


def pg(key):
    return PAGES.get(key, 0)


def build_toc():
    def entries():
        for lvl, text, bm in TOC:
            toc_entry(f"toc {lvl}", text, bm, pg(bm))
    field_block('TOC \\o "1-3" \\h \\z \\u', entries)


def build_figs():
    def entries():
        for text, bm in FIGS:
            toc_entry("toc 2", text, bm, pg(bm))
    field_block('TOC \\h \\z \\c "Figura"', entries)


def build_tabs():
    def entries():
        for text, bm in TABS:
            toc_entry("toc 2", text, bm, pg(bm))
    field_block('TOC \\h \\z \\c "Tabla"', entries)


# los índices de figuras/tablas usan sangría cero
build_at(toc_anchor, build_toc)
build_at(fig_anchor, build_figs)
build_at(tab_anchor, build_tabs)

fn_part._blob = etree.tostring(fn_root, xml_declaration=True, encoding="UTF-8", standalone=True)
doc.core_properties.title = "Gestión de Personales – Informe Final"
doc.core_properties.author = "Grupo 5 – Desarrollo de Aplicaciones Web I"
doc.core_properties.subject = "Sistema web de gestión de empleados"
doc.save(OUT)

# Exportar los títulos para el cálculo de páginas
meta = {"toc": [(bm, text) for _, text, bm in TOC], "figs": [(bm, t) for t, bm in FIGS], "tabs": [(bm, t) for t, bm in TABS]}
Path(OUT).with_suffix(".meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1))
print("OK", OUT, len(TOC), "títulos,", len(FIGS), "figuras,", len(TABS), "tablas,", _fn[0], "notas")
