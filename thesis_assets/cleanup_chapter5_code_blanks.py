# -*- coding: utf-8 -*-
from __future__ import annotations

import shutil
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn


ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "music.enhanced.template-structure.docx"
BACKUP = ROOT / "music.enhanced.template-structure.before-code-blank-cleanup.docx"

CODE_LABELS = {
    "\u521b\u4f5c\u8005\u4e2d\u5fc3\u4f5c\u54c1\u7ba1\u7406\u4ee3\u7801\uff1a",
    "\u6d88\u606f\u901a\u77e5\u4ee3\u7801\uff1a",
    "\u97f3\u4e50\u4e92\u52a8\u4ee3\u7801\uff1a",
    "\u7ba1\u7406\u7aef\u5de5\u4f5c\u53f0\u4ee3\u7801\uff1a",
    "\u7ba1\u7406\u7aef\u5217\u8868\u7ba1\u7406\u4ee3\u7801\uff1a",
    "\u6e38\u5ba2\u53d1\u73b0\u97f3\u4e50\u4ee3\u7801\uff1a",
}


def remove_paragraph(paragraph) -> None:
    element = paragraph._element
    parent = element.getparent()
    parent.remove(element)
    paragraph._p = paragraph._element = None


def has_image(paragraph) -> bool:
    return bool(
        paragraph._p.findall(".//" + qn("w:drawing"))
        or paragraph._p.findall(".//" + qn("w:pict"))
    )


def main() -> None:
    if not TARGET.exists():
        raise FileNotFoundError(TARGET)
    if not BACKUP.exists():
        shutil.copy2(TARGET, BACKUP)

    doc = Document(TARGET)
    labels = CODE_LABELS
    paragraphs = doc.paragraphs
    to_remove = []
    in_code = False
    after_code_blank_run = False
    blank_seen = 0

    for paragraph in paragraphs:
        text = paragraph.text.strip()
        if text in labels:
            in_code = True
            after_code_blank_run = False
            blank_seen = 0
            continue
        if in_code:
            if text:
                continue
            if has_image(paragraph):
                in_code = False
                after_code_blank_run = False
                blank_seen = 0
                continue
            in_code = False
            after_code_blank_run = True
            blank_seen = 1
            continue
        if after_code_blank_run:
            if text:
                after_code_blank_run = False
                blank_seen = 0
                continue
            if has_image(paragraph):
                after_code_blank_run = False
                blank_seen = 0
                continue
            blank_seen += 1
            if blank_seen > 1:
                to_remove.append(paragraph)

    for paragraph in to_remove:
        remove_paragraph(paragraph)

    doc.save(TARGET)
    print(f"removed_extra_code_blanks={len(to_remove)}")
    print(f"backup={BACKUP}")
    print(f"target={TARGET}")


if __name__ == "__main__":
    main()
