from __future__ import annotations

import os
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt


def norm(text: str | None) -> str:
    return " ".join((text or "").split())


def main() -> None:
    target = Path(os.environ["DOCX_TARGET"])
    doc = Document(str(target))

    caption_text = "表5.1 系统测试结果"
    caption = next(p for p in doc.paragraphs if norm(p.text) == caption_text)
    caption.paragraph_format.page_break_before = True
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Locate the table by its header row and keep it compact enough to sit
    # naturally after the caption. Do not enable repeating table headers.
    for table in doc.tables:
        if not table.rows:
            continue
        header = [norm(cell.text) for cell in table.rows[0].cells]
        if header == ["测试类别", "测试内容", "判断依据", "结果"]:
            for row in table.rows:
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        paragraph.paragraph_format.space_before = Pt(0)
                        paragraph.paragraph_format.space_after = Pt(0)
                        for run in paragraph.runs:
                            run.font.size = Pt(9)
            break

    doc.save(str(target))
    print(f"adjusted {target}")


if __name__ == "__main__":
    main()
