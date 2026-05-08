# -*- coding: utf-8 -*-
from __future__ import annotations

import shutil
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from docx.table import Table
from docx.text.paragraph import Paragraph


ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "music.enhanced.template-structure.docx"
BACKUP = ROOT / "music.enhanced.template-structure.before-placeholder-fill.docx"
MARK = "（需要你来补充的部分）"
FONT_SONG = "宋体"
FONT_ROMAN = "Times New Roman"

REPLACEMENTS = [
    "普通用户模块主要面向已登录用户，围绕个人收藏、作品发布、举报反馈、资料维护、消息查看和歌曲互动等业务展开。通过该模块，用户可以完成个人创作内容管理和音乐作品交流操作，使作品展示、用户反馈和个人中心功能形成较完整的使用流程。",
    "创作者中心是普通用户进行个人内容管理的主要入口，界面左侧为功能菜单，右侧展示对应操作区。用户可以查看喜欢的音乐和个人作品，进入发布作品窗口填写歌曲信息并上传音频、封面等资源，也可以查看举报记录并维护头像、账号、联系方式等个人资料。",
    "消息通知界面用于集中展示与用户相关的平台提醒信息，包括作品互动、回复反馈和处理结果等内容。用户可以在该界面查看通知状态和具体信息，从而及时了解个人作品、评论和平台反馈的变化情况。",
    "音乐互动界面围绕歌曲详情页展开，用户在浏览或播放作品时，可以进行评论、回复、点赞、收藏等操作，也可以对异常内容进行举报。该界面将歌曲展示与用户反馈结合起来，提高了作品交流和平台内容治理的便利性。",
    "管理员模块主要用于平台后台维护，界面采用左侧菜单和右侧内容区的管理方式。管理员可以在工作台查看平台数据概况，并对音乐作品、文章资讯、轮播图、音乐分类、评论信息、用户信息和管理员账号进行查询、新增、修改、删除等操作，从而保证平台内容和基础数据的规范管理。",
    "游客模块面向未登录访问者，主要提供登录注册、首页推荐、歌单浏览、歌手浏览和音乐详情查看等功能。游客可以通过发现音乐页面了解平台作品内容，并在需要发布作品、收藏评论或进入个人中心时完成账号登录或注册，形成从浏览到使用的入口流程。",
]


def has_image(paragraph: Paragraph) -> bool:
    return bool(
        paragraph._p.findall(".//" + qn("w:drawing"))
        or paragraph._p.findall(".//" + qn("w:pict"))
    )


def iter_body_blocks(doc: Document):
    for child in doc.element.body.iterchildren():
        if child.tag == qn("w:p"):
            yield Paragraph(child, doc)
        elif child.tag == qn("w:tbl"):
            yield Table(child, doc)


def compact(text: str) -> str:
    return "".join((text or "").split()).replace("\u3000", "")


def set_rfonts(run, east_asia: str = FONT_SONG, western: str = FONT_ROMAN) -> None:
    r_pr = run._r.get_or_add_rPr()
    r_fonts = r_pr.rFonts
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.insert(0, r_fonts)
    r_fonts.set(qn("w:ascii"), western)
    r_fonts.set(qn("w:hAnsi"), western)
    r_fonts.set(qn("w:cs"), western)
    r_fonts.set(qn("w:eastAsia"), east_asia)


def format_run(run) -> None:
    run.font.name = FONT_ROMAN
    set_rfonts(run)
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor(0, 0, 0)


def set_body_paragraph_format(paragraph: Paragraph) -> None:
    p_pr = paragraph._p.get_or_add_pPr()

    ind = p_pr.find(qn("w:ind"))
    if ind is None:
        ind = OxmlElement("w:ind")
        p_pr.append(ind)
    for attr in ("w:firstLine", "w:hanging", "w:firstLineChars", "w:hangingChars"):
        q_attr = qn(attr)
        if q_attr in ind.attrib:
            del ind.attrib[q_attr]
    ind.set(qn("w:firstLineChars"), "200")

    spacing = p_pr.find(qn("w:spacing"))
    if spacing is None:
        spacing = OxmlElement("w:spacing")
        p_pr.append(spacing)
    spacing.set(qn("w:before"), "0")
    spacing.set(qn("w:after"), "0")
    spacing.set(qn("w:line"), "400")
    spacing.set(qn("w:lineRule"), "atLeast")

    for run in paragraph.runs:
        format_run(run)


def is_body_paragraph(paragraph: Paragraph, started: bool) -> bool:
    if not started:
        return False
    text = paragraph.text.strip()
    if not text:
        return False
    if has_image(paragraph):
        return False
    style_name = paragraph.style.name if paragraph.style is not None else ""
    if style_name.startswith("Heading") or style_name in {"Caption", "toc 1", "toc 2", "toc 3"}:
        return False
    c = compact(text)
    if c in {"摘要", "目录", "结论", "参考文献", "致谢"} or text.lower() in {"abstract"}:
        return False
    if c.startswith("关键词") or text.lower().startswith("keywords"):
        return False
    if text.startswith(("图", "表")):
        return False
    if text.startswith("第") and "章" in text[:8]:
        return False
    return True


def replace_marker(paragraph: Paragraph, replacement: str) -> None:
    paragraph.clear()
    run = paragraph.add_run(replacement)
    format_run(run)
    set_body_paragraph_format(paragraph)


def main() -> None:
    if not TARGET.exists():
        raise FileNotFoundError(TARGET)
    if not BACKUP.exists():
        shutil.copy2(TARGET, BACKUP)

    doc = Document(TARGET)
    blocks = list(iter_body_blocks(doc))
    markers = [b for b in blocks if isinstance(b, Paragraph) and MARK in b.text]
    if len(markers) != len(REPLACEMENTS):
        raise RuntimeError(f"expected {len(REPLACEMENTS)} markers, found {len(markers)}")

    for paragraph, replacement in zip(markers, REPLACEMENTS):
        replace_marker(paragraph, replacement)

    started = False
    formatted = 0
    skipped_images = 0
    for block in blocks:
        if isinstance(block, Paragraph):
            if compact(block.text) == "摘要":
                started = True
            if has_image(block):
                skipped_images += 1
            if is_body_paragraph(block, started):
                set_body_paragraph_format(block)
                formatted += 1

    doc.save(TARGET)
    print(f"markers_replaced={len(markers)}")
    print(f"body_paragraphs_formatted={formatted}")
    print(f"image_paragraphs_skipped={skipped_images}")
    print(f"backup={BACKUP}")
    print(f"target={TARGET}")


if __name__ == "__main__":
    main()
