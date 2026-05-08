from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor


WORK = Path(r"E:\javaCode\springbooton398\thesis_assets\review_work")
SRC = WORK / "review_copy.docx"
OUT = WORK / "review_marked.docx"

RED = RGBColor(192, 0, 0)
BLUE = RGBColor(31, 78, 121)
GRAY = RGBColor(89, 89, 89)


def set_east_asia_font(run, font_name="宋体"):
    run.font.name = font_name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font_name)


doc = Document(str(SRC))
styles = doc.styles
base_paragraphs = list(doc.paragraphs)

if "Review Red Note" not in styles:
    style = styles.add_style("Review Red Note", WD_STYLE_TYPE.PARAGRAPH)
    style.font.name = "宋体"
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    style.font.size = Pt(10.5)
    style.font.color.rgb = RED
    style.paragraph_format.space_before = Pt(3)
    style.paragraph_format.space_after = Pt(3)

if "Review Summary Heading" not in styles:
    style = styles.add_style("Review Summary Heading", WD_STYLE_TYPE.PARAGRAPH)
    style.font.name = "黑体"
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
    style.font.size = Pt(14)
    style.font.bold = True
    style.font.color.rgb = BLUE
    style.paragraph_format.space_before = Pt(8)
    style.paragraph_format.space_after = Pt(4)

if "Review Summary Body" not in styles:
    style = styles.add_style("Review Summary Body", WD_STYLE_TYPE.PARAGRAPH)
    style.font.name = "宋体"
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    style.font.size = Pt(10.5)
    style.font.color.rgb = GRAY
    style.paragraph_format.space_after = Pt(4)


def insert_after(paragraph, text="", style=None, color=RED):
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    p = paragraph._parent.add_paragraph()
    p._p = new_p
    p._element = new_p
    if style:
        p.style = style
    if text:
        run = p.add_run(text)
        run.font.color.rgb = color
        run.font.size = Pt(10.5)
        set_east_asia_font(run)
    return p


def add_red_note_after_index(idx_1based, note):
    p = base_paragraphs[idx_1based - 1]
    return insert_after(p, "【修改建议】" + note, "Review Red Note", RED)


for i, p in enumerate(base_paragraphs):
    if p.text.strip() == "摘    要":
        anchor = base_paragraphs[i - 1]
        insert_after(
            anchor,
            "【修改建议】封面/内封题名中出现“基于Spring Boot+Vue实现的的原创歌曲分享平台”，建议删去重复的“的”，统一为“基于Spring Boot+Vue实现的原创歌曲分享平台”。",
            "Review Red Note",
            RED,
        )
        break

notes = {
    21: "摘要已经覆盖技术和功能，但句子较长，建议拆分为2-3句，并补入本项目更具体的功能词，如“创作者中心、评论回复、举报审核、消息通知”，降低泛化表述比例。",
    22: "该段总结性较强，建议增加1句项目实现结果，例如“平台已实现游客浏览、用户发布互动、管理员后台维护三类角色流程”，让摘要更像基于实际系统的总结。",
    88: "研究背景中引用较少且表述偏通用，建议补充近年数字音乐平台、原创音乐传播或在线音乐社区相关文献，避免引用主题偏离。",
    103: "这一段与项目联系较好，但仍偏宏观。建议加入“本项目采用创作者中心+后台审核+消息通知”的具体切入点，突出本系统与现状问题之间的对应关系。",
    159: "数据库关系说明与项目基本一致。建议把“categories.categories 和 songs.categories 形成分类对应关系”说明为“按分类名称关联/查询”，避免读者误解为外键约束。",
    160: "该段能体现项目实际设计。建议补充一句“notice_reads仅保存已读状态，通知正文由后端动态聚合生成”，这一点有助于解释消息通知图和代码。",
    198: "此处对 Java 的介绍较教材化，AIGC风险相对较高。建议减少通用定义，改为说明本项目后端如何使用 Java 完成登录鉴权、文件上传、CRUD接口和消息通知查询。",
    204: "项目实际主要使用 JdbcTemplate 和 SimpleJdbcInsert 等 Spring JDBC 能力，建议将“JDBC技术”表述为“Spring JDBC/JdbcTemplate”，更贴合代码实现。",
    226: "代码展示建议统一使用等宽字体并保留缩进；同时“loadFavorites”属于收藏列表，若标题为作品管理，建议重点保留“loadMySongs”和“submitPublish”。",
    264: "该代码标题建议改为“消息通知查询代码”或“消息通知后端查询代码”，说明它主要负责查询通知列表，而不是完整通知模块。",
    365: "该接口是通用保存接口，被管理员账号新增页面复用。建议标题改为“管理员账号新增核心接口代码”，并在正文说明前端请求路径为 /admins/save。",
    376: "游客模块通常不包含“注册登录”作为游客已登录后的功能，建议改为“游客可浏览首页、歌单、歌手和音乐详情，并可通过登录/注册入口转为普通用户”。",
    411: "结论开头较像通用模板，可适当加入本项目已实现的三类角色闭环，增强项目针对性。",
    413: "这里讨论的是行业/平台现状不足，不是本系统不足，建议保留该角度；但可将“本文认为”改为“因此，后续平台建设可从……”，语气更自然。",
    415: "参考文献与论文主题匹配度偏低，多数为校园信息系统、Android校园平台方向，容易被认为套用旧模板，也会提高AIGC/模板化风险。建议替换或补充原创音乐、数字音乐平台、在线社区、Spring Boot、Vue、MySQL、前后端分离等相关文献。",
    416: "该参考文献为校园信息系统方向，建议仅保留少量Web信息系统类文献，其余替换为数字音乐平台或原创音乐传播相关文献。",
    417: "XML密钥管理与本文原创歌曲分享平台关联较弱，建议替换为Token鉴权、Web安全或Spring Boot安全控制相关资料。",
    430: "外文文献主题为智慧校园系统，与本文主题不够贴合。建议补充在线音乐平台、用户生成内容社区或音乐推荐/互动相关英文文献。",
}

for idx, note in notes.items():
    add_red_note_after_index(idx, note)

ref_idx = None
for i, p in enumerate(doc.paragraphs):
    if p.text.strip() == "参考文献":
        ref_idx = i
        break

if ref_idx is not None:
    anchor = doc.paragraphs[ref_idx - 1]
    pb = insert_after(anchor, "", None)
    pb.add_run().add_break(WD_BREAK.PAGE)
    h = insert_after(pb, "论文评阅与AIGC风险预测（新增评阅页，非原文内容）", "Review Summary Heading", BLUE)
    h.runs[0].font.size = Pt(14)
    set_east_asia_font(h.runs[0], "黑体")

    items = [
        "总体评价：论文结构较完整，章节包括绪论、系统设计、数据库设计、技术说明、界面与关键代码展示，整体能够对应当前原创歌曲分享平台项目。论文已覆盖游客、普通用户和管理员三类角色，并能结合创作者中心、作品发布、评论回复、举报审核、消息通知等项目功能展开说明。",
        "项目贴合度：数据库表结构、部分接口路径和代码展示与当前项目基本一致，尤其是 songs、comments、reports、interactions、notice_reads 等表的说明较贴合实际。需要注意的是，个别表述如“配置管理”“首页统计”等应继续核对截图和代码，避免写出项目中没有明确展示的功能。",
        "主要修改方向：建议重点调整三类内容：一是把通用技术介绍改成项目化表达；二是统一代码缩进和代码标题；三是替换参考文献中与校园信息系统相关度过高的条目，补充数字音乐平台、原创音乐传播、前后端分离、Spring Boot、Vue3等相关文献。",
        "格子达AIGC风险等级预测：中风险偏高。原因是论文部分段落存在较明显的概括式、模板式表述，技术介绍段落偏教材化，研究现状和结论部分句式较规整，参考文献主题与论文主题不完全匹配，可能被系统判定为模板化或AI辅助痕迹较重。",
        "降风险建议：保留现有结构，在摘要、研究现状、技术介绍和结论中增加本项目真实实现细节；将长句拆成短句；把“能够、主要、通过、进一步”等高频套话适当替换为具体功能描述；参考文献尽量替换为与原创音乐平台、在线音乐社区、Web系统开发相关的真实资料。",
    ]
    prev = h
    for text in items:
        p = insert_after(prev, text, "Review Summary Body", GRAY)
        p.runs[0].font.size = Pt(10.5)
        set_east_asia_font(p.runs[0])
        prev = p

doc.save(str(OUT))
print(str(OUT))
