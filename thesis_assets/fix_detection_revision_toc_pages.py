from __future__ import annotations

import os
from pathlib import Path

from docx import Document


def norm(text: str | None) -> str:
    return " ".join((text or "").split())


def replace_exact(doc: Document, old: str, new: str) -> None:
    for paragraph in doc.paragraphs:
        if norm(paragraph.text) == old:
            for run in list(paragraph.runs):
                run._element.getparent().remove(run._element)
            paragraph.add_run(new)
            return
    raise ValueError(f"not found: {old}")


def main() -> None:
    target = Path(os.environ["DOCX_TARGET"])
    doc = Document(str(target))
    replacements = {
        "5.4 系统测试与结果分析 36": "5.4 系统测试与结果分析 34",
        "结 论 38": "结 论 36",
        "参考文献 39": "参考文献 37",
        "致 谢 40": "致 谢 38",
    }
    for old, new in replacements.items():
        replace_exact(doc, old, new)
    doc.save(str(target))
    print(f"fixed toc pages {target}")


if __name__ == "__main__":
    main()
