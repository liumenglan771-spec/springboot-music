from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.oxml.ns import qn
from docx.shared import Inches, Pt


DOCX = Path("music.enhanced.5chapter.docx")

PAGES = {
    "第 1 章 绪论": "3",
    "1.1 研究背景": "3",
    "1.2 研究意义": "3",
    "1.3 国内外研究现状": "4",
    "1.4 研究内容": "4",
    "第 2 章 系统设计": "5",
    "2.1 系统需求分析": "5",
    "2.2 系统总体架构设计": "6",
    "2.3 功能模块设计": "7",
    "2.4 业务流程设计": "8",
    "2.5 接口交互设计": "9",
    "第 3 章 数据库设计": "11",
    "3.1 数据库设计原则": "11",
    "3.2 概念结构设计": "11",
    "3.3 逻辑结构设计": "12",
    "3.4 表关系与数据流说明": "17",
    "第 4 章 系统开发的相关技术": "19",
    "4.1 前端开发技术": "19",
    "4.2 服务端开发技术": "19",
    "4.3 数据库与数据访问技术": "20",
    "4.4 文件上传与安全控制技术": "20",
    "第 5 章 系统界面展示和部分代码": "21",
    "5.1 前台首页与公开浏览界面": "21",
    "5.2 歌曲详情与播放互动界面": "22",
    "5.3 创作者中心与作品发布界面": "23",
    "5.4 管理端界面与数据维护": "24",
    "5.5 关键代码实现": "27",
    "5.6 系统测试与结果分析": "28",
    "结    论": "30",
    "参考文献": "31",
    "致    谢": "32",
}


def set_run_font(run, *, size=12, bold=False):
    run.font.name = "宋体"
    rpr = run._element.get_or_add_rPr()
    rpr.rFonts.set(qn("w:eastAsia"), "宋体")
    rpr.rFonts.set(qn("w:ascii"), "Times New Roman")
    rpr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    run.font.size = Pt(size)
    run.bold = bold


def main():
    doc = Document(DOCX)
    in_toc = False
    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        if text == "目    录":
            in_toc = True
            continue
        if in_toc and text == "第 1 章 绪论" and paragraph.style.name.startswith("Heading"):
            break
        if not in_toc:
            continue
        page = PAGES.get(text)
        if page is None:
            continue
        level = 2 if text[:1].isdigit() else 1
        paragraph.clear()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
        paragraph.paragraph_format.left_indent = Pt(24 if level == 2 else 0)
        paragraph.paragraph_format.tab_stops.clear_all()
        paragraph.paragraph_format.tab_stops.add_tab_stop(
            Inches(6.2), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS
        )
        left = paragraph.add_run(text)
        set_run_font(left, size=11 if level == 2 else 12, bold=(level == 1))
        tab = paragraph.add_run("\t")
        set_run_font(tab, size=11 if level == 2 else 12, bold=(level == 1))
        right = paragraph.add_run(page)
        set_run_font(right, size=11 if level == 2 else 12, bold=(level == 1))
    doc.save(DOCX)
    print(f"updated static TOC page numbers: {DOCX}")


if __name__ == "__main__":
    main()
