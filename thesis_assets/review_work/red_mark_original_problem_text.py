from pathlib import Path

from docx import Document
from docx.oxml.ns import qn
from docx.shared import RGBColor


WORK = Path(r"E:\javaCode\springbooton398\thesis_assets\review_work")
SRC = WORK / "review_with_rewrites_base.docx"
OUT = WORK / "review_original_red_with_rewrites.docx"
RED = RGBColor(192, 0, 0)


def mark_paragraph_red(paragraph):
    for run in paragraph.runs:
        run.font.color.rgb = RED
        if run.font.name is None:
            run.font.name = "宋体"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")


def mark_cell_red(cell):
    for p in cell.paragraphs:
        mark_paragraph_red(p)


doc = Document(str(SRC))

# Mark original paragraphs that have explicit modification suggestions.
problem_starts = [
    "本文主要研究分析了如何开发出一个具有实用性的原创歌曲分享平台",
    "本文内容从基本的系统架构到具体的编程框架",
    "随着移动互联网、数字音频技术和 Web 应用技术的不断发展",
    "但从目前原创歌曲分享平台的发展情况来看",
    "从数据关系看，普通用户与歌曲作品之间是一对多关系",
    "举报业务由 reports 和 comment_reports 共同支撑",
    "后端开发主要采用 Java 语言",
    "在数据访问方面，后端通过 JDBC 技术与 MySQL 数据库建立连接",
    "创作者中心作品管理代码：",
    "消息通知代码：",
    "管理员账号新增功能实现代码：",
    "游客模块面向未登录访问者",
    "作为数字音乐服务建设的重要组成部分",
    "原创音乐传播是当前数字音乐平台发展的一个重点方向",
    "通过本文的分析，可以看出目前原创歌曲分享平台建设中仍存在一些共性问题",
    "加强原创音乐作品的传播与保护",
    "参考文献",
    "郭凯．基于Android环境下的校园信息系统设计与实现",
    "尹辉. XML密钥管理系统的研究与设计",
    "Nathan Nachandiya",
]

# Also mark the first abstract paragraph because it was flagged for length/generic wording.
problem_starts.append("随着互联网技术和数字媒体的快速发展，音乐创作与传播方式也发生了明显变化")

marked = set()
for p in doc.paragraphs:
    text = p.text.strip()
    for start in problem_starts:
        if text.startswith(start):
            mark_paragraph_red(p)
            marked.add(start)
            break

# Mark contiguous code blocks after code titles, so the original code needing formatting is visibly red.
code_title_starts = [
    "创作者中心作品管理代码：",
    "消息通知代码：",
    "音乐互动代码：",
    "管理员账号新增功能实现代码：",
    "游客发现音乐代码：",
]

paragraphs = list(doc.paragraphs)
for i, p in enumerate(paragraphs):
    if p.text.strip() in code_title_starts:
        mark_paragraph_red(p)
        j = i + 1
        while j < len(paragraphs):
            t = paragraphs[j].text.strip()
            if not t:
                j += 1
                continue
            # Stop at next section heading / image caption / prose section.
            if (
                t.startswith("5.")
                or t.startswith("图")
                or t.startswith("结    论")
                or t.startswith("参考文献")
                or t.startswith("致    谢")
                or t.startswith("【修改建议】")
                or t.startswith("【修改后参考】")
            ):
                break
            mark_paragraph_red(paragraphs[j])
            j += 1

# Mark title cells in the first two cover tables if they contain the duplicate wording or title wording.
for table in doc.tables[:2]:
    for row in table.rows:
        for cell in row.cells:
            text = cell.text.strip()
            if "基于Spring Boot+Vue实现的" in text or "歌曲分享平台" in text:
                mark_cell_red(cell)

doc.save(str(OUT))
print(str(OUT))
print("marked_starts", len(marked))
