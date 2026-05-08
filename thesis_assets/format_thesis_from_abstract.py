from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from docx.table import Table
from docx.text.paragraph import Paragraph


ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "music.enhanced.template-structure.docx"
BACKUP = ROOT / "music.enhanced.template-structure.before-template-format.docx"
OUTPUT = ROOT / "music.enhanced.template-structure.formatted.docx"
DOCS_SCRIPT_DIR = (
    Path.home()
    / ".codex"
    / "plugins"
    / "cache"
    / "openai-primary-runtime"
    / "documents"
    / "26.430.10722"
    / "skills"
    / "documents"
    / "scripts"
)
sys.path.insert(0, str(DOCS_SCRIPT_DIR))

from table_geometry import apply_table_geometry, column_widths_from_weights, section_content_width_dxa  # noqa: E402


ZH_ABSTRACT = "\u6458\u8981"
ZH_TOC = "\u76ee\u5f55"
ZH_CONCLUSION = "\u7ed3\u8bba"
ZH_REFS = "\u53c2\u8003\u6587\u732e"
ZH_THANKS = "\u81f4\u8c22"
ZH_KEYWORDS = "\u5173\u952e\u8bcd"
ZH_CHAPTER = "\u7b2c"
ZH_CHAPTER_SUFFIX = "\u7ae0"
ZH_FIG = "\u56fe"
ZH_TABLE = "\u8868"
FONT_SONG = "\u5b8b\u4f53"
FONT_HEI = "\u9ed1\u4f53"
FONT_ROMAN = "Times New Roman"


def compact(text: str) -> str:
    return re.sub(r"[\s\u3000]+", "", text or "")


def has_picture(paragraph: Paragraph) -> bool:
    return bool(
        paragraph._p.findall(".//" + qn("w:drawing"))
        or paragraph._p.findall(".//" + qn("w:pict"))
    )


def iter_blocks(doc: Document):
    for child in doc.element.body.iterchildren():
        if child.tag == qn("w:p"):
            yield Paragraph(child, doc), child
        elif child.tag == qn("w:tbl"):
            yield Table(child, doc), child


def remove_descendants(element, tag: str) -> int:
    removed = 0
    for node in list(element.iter(qn(tag))):
        parent = node.getparent()
        if parent is not None:
            parent.remove(node)
            removed += 1
    return removed


def remove_fill_formatting(element) -> int:
    removed = 0
    removed += remove_descendants(element, "w:shd")
    removed += remove_descendants(element, "w:highlight")
    return removed


def set_rfonts(run, east_asia: str, western: str = FONT_ROMAN) -> None:
    r_pr = run._r.get_or_add_rPr()
    r_fonts = r_pr.rFonts
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.insert(0, r_fonts)
    r_fonts.set(qn("w:ascii"), western)
    r_fonts.set(qn("w:hAnsi"), western)
    r_fonts.set(qn("w:cs"), western)
    r_fonts.set(qn("w:eastAsia"), east_asia)


def apply_run_format(
    run,
    *,
    east_asia: str = FONT_SONG,
    size_pt: float = 12,
    bold: bool | None = False,
    italic: bool | None = False,
) -> None:
    run.font.name = FONT_ROMAN
    set_rfonts(run, east_asia)
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = RGBColor(0, 0, 0)
    remove_fill_formatting(run._r)


def set_exact_line(paragraph: Paragraph, points: float = 20) -> None:
    paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    paragraph.paragraph_format.line_spacing = Pt(points)


def clear_line_rule(paragraph: Paragraph) -> None:
    spacing = paragraph._p.get_or_add_pPr().find(qn("w:spacing"))
    if spacing is None:
        return
    for attr in ("w:line", "w:lineRule"):
        q_attr = qn(attr)
        if q_attr in spacing.attrib:
            del spacing.attrib[q_attr]


def apply_paragraph_runs(paragraph: Paragraph, **kwargs) -> None:
    for run in paragraph.runs:
        apply_run_format(run, **kwargs)


def normalize_body(paragraph: Paragraph) -> None:
    paragraph.style = "Normal"
    paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = paragraph.paragraph_format
    pf.left_indent = None
    pf.right_indent = None
    pf.first_line_indent = Cm(0.85)
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    set_exact_line(paragraph, 20)
    apply_paragraph_runs(paragraph, east_asia=FONT_SONG, size_pt=12, bold=False)


def normalize_front_heading(paragraph: Paragraph) -> None:
    paragraph.style = "Normal"
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = paragraph.paragraph_format
    pf.left_indent = None
    pf.right_indent = None
    pf.first_line_indent = None
    pf.space_before = Pt(36)
    pf.space_after = Pt(24)
    set_exact_line(paragraph, 20)
    apply_paragraph_runs(paragraph, east_asia=FONT_HEI, size_pt=16, bold=True)


def normalize_heading(paragraph: Paragraph, level: int) -> None:
    paragraph.style = f"Heading {level}"
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER if level == 1 else WD_ALIGN_PARAGRAPH.LEFT
    pf = paragraph.paragraph_format
    pf.left_indent = None
    pf.right_indent = None
    pf.first_line_indent = None
    if level == 1:
        pf.space_before = Pt(36)
        pf.space_after = Pt(24)
        size = 16
    elif level == 2:
        pf.space_before = Pt(9.6)
        pf.space_after = Pt(2.4)
        size = 14
    else:
        pf.space_before = Pt(9.6)
        pf.space_after = Pt(2.4)
        size = 13
    set_exact_line(paragraph, 20)
    apply_paragraph_runs(paragraph, east_asia=FONT_HEI, size_pt=size, bold=True)


def normalize_caption(paragraph: Paragraph) -> None:
    try:
        paragraph.style = "Caption"
    except Exception:
        paragraph.style = "Normal"
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = paragraph.paragraph_format
    pf.left_indent = None
    pf.right_indent = None
    pf.first_line_indent = None
    pf.space_before = Pt(6)
    pf.space_after = Pt(6)
    set_exact_line(paragraph, 20)
    apply_paragraph_runs(paragraph, east_asia=FONT_SONG, size_pt=10.5, bold=False)


def normalize_keywords(paragraph: Paragraph, english: bool = False) -> None:
    paragraph.style = "Normal"
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = paragraph.paragraph_format
    pf.left_indent = None if english else Cm(1.69)
    pf.right_indent = None
    pf.first_line_indent = None if english else Cm(-1.69)
    pf.space_before = Pt(0 if english else 12)
    pf.space_after = Pt(0)
    set_exact_line(paragraph, 20)
    apply_paragraph_runs(paragraph, east_asia=FONT_HEI if not english else FONT_SONG, size_pt=12, bold=False)


def normalize_toc(paragraph: Paragraph) -> None:
    text = paragraph.text.strip()
    c = compact(text)
    style_name = "toc 2"
    if c.startswith(ZH_CHAPTER) or c.startswith(ZH_CONCLUSION) or c.startswith(ZH_REFS) or c.startswith(ZH_THANKS):
        style_name = "toc 1"
    elif re.match(r"^\d+\.\d+\.\d+", text):
        style_name = "toc 3"
    elif re.match(r"^\d+\.\d+", text):
        style_name = "toc 2"
    try:
        paragraph.style = style_name
    except Exception:
        paragraph.style = "Normal"
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = paragraph.paragraph_format
    pf.first_line_indent = None
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    set_exact_line(paragraph, 20)
    apply_paragraph_runs(paragraph, east_asia=FONT_HEI if style_name == "toc 1" else FONT_SONG, size_pt=12, bold=False)


def normalize_picture_paragraph(paragraph: Paragraph) -> None:
    paragraph.style = "Normal"
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = paragraph.paragraph_format
    pf.left_indent = None
    pf.right_indent = None
    pf.first_line_indent = None
    pf.space_before = Pt(6)
    pf.space_after = Pt(6)
    clear_line_rule(paragraph)
    apply_paragraph_runs(paragraph, east_asia=FONT_SONG, size_pt=12, bold=False)


def classify_paragraph(paragraph: Paragraph, toc_mode: bool) -> tuple[str, bool]:
    text = paragraph.text.strip()
    c = compact(text)
    lower = text.lower()
    if not text and has_picture(paragraph):
        return "picture", toc_mode
    if not text:
        return "empty", toc_mode
    if c == ZH_TOC:
        return "front_heading", True
    if toc_mode and re.search(r"\t|\d+$", text) and not re.match(r"^\s*" + ZH_CHAPTER + r"\s*\d+\s*" + ZH_CHAPTER_SUFFIX, text):
        return "toc", toc_mode
    if re.match(r"^\s*" + ZH_CHAPTER + r"\s*\d+\s*" + ZH_CHAPTER_SUFFIX, text):
        return "heading1", False
    if c in {ZH_ABSTRACT, ZH_CONCLUSION, ZH_REFS, ZH_THANKS} or lower == "abstract":
        return "front_heading", toc_mode
    if c.startswith(ZH_KEYWORDS):
        return "keywords", toc_mode
    if lower.startswith("keywords"):
        return "keywords_en", toc_mode
    if paragraph.style is not None and paragraph.style.name == "Caption":
        return "caption", toc_mode
    if re.match(r"^\s*[\u56fe\u8868]\s*\d+", text):
        return "caption", toc_mode
    if re.match(r"^\s*\d+\.\d+\.\d+\s+", text):
        return "heading3", toc_mode
    if re.match(r"^\s*\d+\.\d+\s+", text):
        return "heading2", toc_mode
    return "body", toc_mode


def clear_table_borders(table: Table) -> None:
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.find(qn("w:tblBorders"))
    if borders is not None:
        tbl_pr.remove(borders)
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        border = OxmlElement(f"w:{edge}")
        border.set(qn("w:val"), "nil")
        borders.append(border)
    tbl_pr.append(borders)


def set_cell_border(cell, edge: str, val: str = "single", size: int = 4, color: str = "auto") -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = tc_pr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tc_pr.append(borders)
    existing = borders.find(qn(f"w:{edge}"))
    if existing is not None:
        borders.remove(existing)
    border = OxmlElement(f"w:{edge}")
    border.set(qn("w:val"), val)
    if val != "nil":
        border.set(qn("w:sz"), str(size))
        border.set(qn("w:space"), "0")
        border.set(qn("w:color"), color)
    borders.append(border)


def mark_header_row(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    existing = tr_pr.find(qn("w:tblHeader"))
    if existing is None:
        tr_pr.append(OxmlElement("w:tblHeader"))


def normalize_table_cell_paragraph(paragraph: Paragraph, header: bool, col_idx: int, col_count: int) -> None:
    paragraph.style = "Normal"
    paragraph.alignment = (
        WD_ALIGN_PARAGRAPH.CENTER
        if header or col_idx < min(3, col_count)
        else WD_ALIGN_PARAGRAPH.LEFT
    )
    pf = paragraph.paragraph_format
    pf.left_indent = None
    pf.right_indent = None
    pf.first_line_indent = None
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    set_exact_line(paragraph, 18)
    apply_paragraph_runs(paragraph, east_asia=FONT_SONG, size_pt=10.5, bold=True if header else False)


def choose_widths(col_count: int, total_width: int) -> list[int]:
    if col_count == 4:
        return column_widths_from_weights([0.18, 0.22, 0.25, 0.35], total_width)
    if col_count == 3:
        return column_widths_from_weights([0.32, 0.24, 0.44], total_width)
    if col_count == 2:
        return column_widths_from_weights([0.32, 0.68], total_width)
    return column_widths_from_weights([1] * col_count, total_width)


def normalize_three_line_table(table: Table, content_width_dxa: int) -> None:
    remove_fill_formatting(table._tbl)
    table.style = "Normal Table"
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    clear_table_borders(table)
    rows = list(table.rows)
    if not rows:
        return
    col_count = len(rows[0].cells)
    widths = choose_widths(col_count, content_width_dxa)
    try:
        apply_table_geometry(
            table,
            widths,
            table_width_dxa=sum(widths),
            indent_dxa=0,
            cell_margins_dxa={"top": 90, "bottom": 90, "start": 120, "end": 120},
        )
    except Exception as exc:
        print(f"WARN: table geometry skipped: {exc}")
    for row_idx, row in enumerate(rows):
        row.height = None
        if row_idx == 0:
            mark_header_row(row)
        for col_idx, cell in enumerate(row.cells):
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            remove_fill_formatting(cell._tc)
            for edge in ("top", "left", "bottom", "right"):
                set_cell_border(cell, edge, "nil")
            if row_idx == 0:
                set_cell_border(cell, "top", "single", 8)
                set_cell_border(cell, "bottom", "single", 4)
            if row_idx == len(rows) - 1:
                set_cell_border(cell, "bottom", "single", 8)
            for paragraph in cell.paragraphs:
                normalize_table_cell_paragraph(paragraph, row_idx == 0, col_idx, col_count)


def main() -> None:
    if not TARGET.exists():
        raise FileNotFoundError(TARGET)
    if not BACKUP.exists():
        shutil.copy2(TARGET, BACKUP)

    doc = Document(TARGET)
    content_width_dxa = section_content_width_dxa(doc.sections[0])
    started = False
    toc_mode = False
    changed_paragraphs = 0
    changed_tables = 0
    removed_fills = 0

    for block, element in iter_blocks(doc):
        if isinstance(block, Paragraph):
            c = compact(block.text)
            if not started and c == ZH_ABSTRACT:
                started = True
            if not started:
                continue
            removed_fills += remove_fill_formatting(element)
            kind, toc_mode = classify_paragraph(block, toc_mode)
            if kind == "front_heading":
                normalize_front_heading(block)
            elif kind == "toc":
                normalize_toc(block)
            elif kind == "heading1":
                normalize_heading(block, 1)
            elif kind == "heading2":
                normalize_heading(block, 2)
            elif kind == "heading3":
                normalize_heading(block, 3)
            elif kind == "caption":
                normalize_caption(block)
            elif kind == "keywords":
                normalize_keywords(block, english=False)
            elif kind == "keywords_en":
                normalize_keywords(block, english=True)
            elif kind == "picture":
                normalize_picture_paragraph(block)
            elif kind == "empty":
                block.paragraph_format.space_before = Pt(0)
                block.paragraph_format.space_after = Pt(0)
            else:
                normalize_body(block)
            changed_paragraphs += 1
        elif isinstance(block, Table):
            if not started:
                continue
            normalize_three_line_table(block, content_width_dxa)
            changed_tables += 1

    doc.save(OUTPUT)
    try:
        shutil.copy2(OUTPUT, TARGET)
        final_path = TARGET
    except PermissionError:
        final_path = OUTPUT
        print(f"WARN: target is locked; formatted copy left at {OUTPUT}")

    print(f"backup={BACKUP}")
    print(f"output={OUTPUT}")
    print(f"final={final_path}")
    print(f"paragraphs_formatted={changed_paragraphs}")
    print(f"tables_formatted={changed_tables}")
    print(f"fills_removed={removed_fills}")


if __name__ == "__main__":
    main()
