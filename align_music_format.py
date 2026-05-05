from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt


ROOT = Path(r"E:\javaCode\springbooton398")
TEMPLATE = ROOT / "template1_format_work.docx"
TARGET = ROOT / "music.docx"
FALLBACK = ROOT / "music-格式对齐版.docx"


def ensure_rfonts(run, east: str, ascii_font: str) -> None:
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    rfonts.set(qn("w:eastAsia"), east)
    rfonts.set(qn("w:ascii"), ascii_font)
    rfonts.set(qn("w:hAnsi"), ascii_font)


def set_run_font_by_style(run, east: str, ascii_font: str, size_pt: float | None = None, bold=None) -> None:
    run.font.name = ascii_font
    ensure_rfonts(run, east, ascii_font)
    if size_pt is not None:
        run.font.size = Pt(size_pt)
    if bold is not None:
        run.bold = bold


def is_keyword_paragraph(text: str) -> bool:
    return text.startswith("关键词：") or text.startswith("Keywords:")


def is_code_paragraph(paragraph) -> bool:
    if any((run.font.name or "").lower().startswith("consolas") for run in paragraph.runs):
        return True
    text = paragraph.text.strip()
    code_tokens = (
        "@PostMapping", "@GetMapping", "@RequestMapping", "public ", "private ", "return ",
        "router.beforeEach", "const ", "if (", "next(", "Map.of(", "{", "}", ");"
    )
    return any(token in text for token in code_tokens) and len(text) < 120


def apply_body_format(paragraph) -> None:
    pf = paragraph.paragraph_format
    paragraph.alignment = None
    pf.left_indent = None
    pf.right_indent = None
    pf.first_line_indent = Pt(24)
    pf.space_before = None
    pf.space_after = None
    pf.line_spacing_rule = WD_LINE_SPACING.AT_LEAST
    pf.line_spacing = Pt(18)
    pf.keep_together = False
    pf.keep_with_next = False
    pf.page_break_before = False


def apply_keyword_format(paragraph) -> None:
    pf = paragraph.paragraph_format
    paragraph.alignment = None
    pf.left_indent = Pt(48)
    pf.right_indent = None
    pf.first_line_indent = Pt(-48)
    pf.space_before = Pt(12)
    pf.space_after = None
    pf.line_spacing_rule = WD_LINE_SPACING.AT_LEAST
    pf.line_spacing = Pt(18)

    text = paragraph.text
    for run in paragraph.runs:
        if text.startswith("关键词："):
            if run.text.startswith("关键词："):
                set_run_font_by_style(run, "黑体", "黑体", 12, False)
            else:
                set_run_font_by_style(run, "宋体", "Times New Roman", 12, False)
        elif text.startswith("Keywords:"):
            if run.text.startswith("Keywords:"):
                set_run_font_by_style(run, "黑体", "黑体", 12, False)
            else:
                set_run_font_by_style(run, "宋体", "Times New Roman", 12, False)


def apply_h1_format(paragraph) -> None:
    pf = paragraph.paragraph_format
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.left_indent = None
    pf.right_indent = None
    pf.first_line_indent = None
    pf.space_before = Pt(36)
    pf.space_after = Pt(24)
    pf.line_spacing_rule = WD_LINE_SPACING.AT_LEAST
    pf.line_spacing = Pt(18)
    pf.page_break_before = True
    for run in paragraph.runs:
        set_run_font_by_style(run, "黑体", "Times New Roman", 16, True)


def apply_h2_h3_format(paragraph, size_pt: float) -> None:
    pf = paragraph.paragraph_format
    paragraph.alignment = None
    pf.left_indent = None
    pf.right_indent = None
    pf.first_line_indent = None
    pf.space_before = Pt(9.6)
    pf.space_after = Pt(2.4)
    pf.line_spacing_rule = WD_LINE_SPACING.AT_LEAST
    pf.line_spacing = Pt(18)
    pf.page_break_before = False
    for run in paragraph.runs:
        set_run_font_by_style(run, "黑体", "Times New Roman", size_pt, True)


def apply_special_title_format(paragraph) -> None:
    pf = paragraph.paragraph_format
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.left_indent = None
    pf.right_indent = None
    pf.first_line_indent = None
    pf.space_before = Pt(36)
    pf.space_after = Pt(24)
    pf.line_spacing_rule = WD_LINE_SPACING.AT_LEAST
    pf.line_spacing = Pt(18)
    pf.keep_with_next = True
    pf.page_break_before = True
    for run in paragraph.runs:
        set_run_font_by_style(run, "黑体", "黑体", 16, True)


def apply_caption_format(paragraph) -> None:
    pf = paragraph.paragraph_format
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.left_indent = None
    pf.right_indent = None
    pf.first_line_indent = None
    pf.space_before = None
    pf.space_after = None
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    pf.line_spacing = 1.0
    for run in paragraph.runs:
        set_run_font_by_style(run, "黑体", "Arial", 10, False)


def apply_table_caption_format(paragraph) -> None:
    pf = paragraph.paragraph_format
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.left_indent = None
    pf.right_indent = None
    pf.first_line_indent = None
    pf.space_before = None
    pf.space_after = None
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    pf.line_spacing = 1.0
    for run in paragraph.runs:
        set_run_font_by_style(run, "仿宋_GB2312", "仿宋_GB2312", 16, False)


def apply_code_format(paragraph) -> None:
    pf = paragraph.paragraph_format
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.left_indent = None
    pf.right_indent = None
    pf.first_line_indent = Pt(21)
    pf.space_before = None
    pf.space_after = None
    pf.line_spacing_rule = None
    pf.line_spacing = None
    for run in paragraph.runs:
        set_run_font_by_style(run, "Consolas", "Consolas", 10.5, False)


def copy_section_settings(source_doc: Document, target_doc: Document) -> None:
    src = source_doc.sections[0]
    for sec in target_doc.sections:
        sec.orientation = src.orientation
        sec.page_width = src.page_width
        sec.page_height = src.page_height
        sec.top_margin = src.top_margin
        sec.bottom_margin = src.bottom_margin
        sec.left_margin = src.left_margin
        sec.right_margin = src.right_margin
        sec.header_distance = src.header_distance
        sec.footer_distance = src.footer_distance
        sec.gutter = src.gutter
        sec.start_type = src.start_type


def normalize_paragraphs(doc: Document) -> None:
    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        if not text:
            continue
        style_name = paragraph.style.name if paragraph.style else ""
        if text in {"摘    要", "ABSTRACT", "目    录"}:
            apply_special_title_format(paragraph)
        elif style_name == "Heading 1":
            apply_h1_format(paragraph)
        elif style_name == "Heading 2":
            apply_h2_h3_format(paragraph, 14)
        elif style_name == "Heading 3":
            apply_h2_h3_format(paragraph, 13)
        elif style_name == "Caption":
            apply_caption_format(paragraph)
        elif style_name == "Body Text Indent":
            apply_table_caption_format(paragraph)
        elif is_keyword_paragraph(text):
            apply_keyword_format(paragraph)
        elif is_code_paragraph(paragraph):
            apply_code_format(paragraph)
        elif style_name == "Normal":
            apply_body_format(paragraph)
            for run in paragraph.runs:
                set_run_font_by_style(run, "宋体", "Times New Roman", 12, False)


def normalize_tables(doc: Document) -> None:
    for table_index, table in enumerate(doc.tables, start=1):
        if table_index <= 2:
            continue
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    paragraph.style = doc.styles["Body Text Indent"]
                    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    pf = paragraph.paragraph_format
                    pf.first_line_indent = None
                    pf.left_indent = None
                    pf.right_indent = None
                    pf.space_before = None
                    pf.space_after = None
                    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
                    pf.line_spacing = 1.0
                    for run in paragraph.runs:
                        set_run_font_by_style(run, "仿宋_GB2312", "仿宋_GB2312", 16, False)


def align_document() -> Path:
    template_doc = Document(str(TEMPLATE))
    target_doc = Document(str(TARGET))
    copy_section_settings(template_doc, target_doc)
    normalize_paragraphs(target_doc)
    normalize_tables(target_doc)
    try:
        target_doc.save(str(TARGET))
        return TARGET
    except PermissionError:
        target_doc.save(str(FALLBACK))
        return FALLBACK


if __name__ == "__main__":
    print(align_document())
