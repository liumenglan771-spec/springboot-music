from __future__ import annotations

import copy
import shutil
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn


ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "music.enhanced.template-structure.docx"
SOURCE = ROOT / "music.enhanced.template-structure.before-template-format.docx"
BROKEN_BACKUP = ROOT / "music.enhanced.template-structure.before-image-format-fix.docx"


def has_image(paragraph) -> bool:
    return bool(
        paragraph._p.findall(".//" + qn("w:drawing"))
        or paragraph._p.findall(".//" + qn("w:pict"))
    )


def replace_paragraph_properties(dst_paragraph, src_paragraph) -> None:
    dst_p = dst_paragraph._p
    dst_p_pr = dst_p.pPr
    if dst_p_pr is not None:
        dst_p.remove(dst_p_pr)
    src_p_pr = src_paragraph._p.pPr
    if src_p_pr is not None:
        dst_p.insert(0, copy.deepcopy(src_p_pr))


def main() -> None:
    if not TARGET.exists():
        raise FileNotFoundError(TARGET)
    if not SOURCE.exists():
        raise FileNotFoundError(SOURCE)
    if not BROKEN_BACKUP.exists():
        shutil.copy2(TARGET, BROKEN_BACKUP)

    src_doc = Document(SOURCE)
    dst_doc = Document(TARGET)
    src_images = [p for p in src_doc.paragraphs if has_image(p)]
    dst_images = [p for p in dst_doc.paragraphs if has_image(p)]
    if len(src_images) != len(dst_images):
        raise RuntimeError(f"image paragraph count mismatch: source={len(src_images)} target={len(dst_images)}")

    for src, dst in zip(src_images, dst_images):
        replace_paragraph_properties(dst, src)

    dst_doc.save(TARGET)
    print(f"restored_image_paragraphs={len(dst_images)}")
    print(f"source={SOURCE}")
    print(f"broken_backup={BROKEN_BACKUP}")
    print(f"target={TARGET}")


if __name__ == "__main__":
    main()
