from pathlib import Path
from shutil import copyfile

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from docx.text.paragraph import Paragraph


WORK = Path(r"E:\javaCode\springbooton398\thesis_assets\review_work")
SRC = WORK / "review_marked_base.docx"
OUT = WORK / "review_original_red_with_rewrites.docx"
FINAL = Path(r"D:\毕业设计\22411100123刘澜澜论文-原文问题标红含修改段落副本.docx")

RED = RGBColor(192, 0, 0)
SONGTI = "宋体"
CONSOLAS = "Consolas"


def set_east_asia_font(run, name: str) -> None:
    run.font.name = name
    if run._element.rPr is None:
        run._element.get_or_add_rPr()
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)


def mark_run_red(run) -> None:
    run.font.color.rgb = RED


def mark_paragraph_red(paragraph: Paragraph) -> None:
    if not paragraph.runs and paragraph.text:
        paragraph.add_run(paragraph.text)
    for run in paragraph.runs:
        mark_run_red(run)


def mark_cell_red(cell) -> None:
    for paragraph in cell.paragraphs:
        mark_paragraph_red(paragraph)


def style_reference_paragraph(paragraph: Paragraph) -> None:
    paragraph.style = "Rewrite Red Reference"
    paragraph.paragraph_format.space_before = Pt(2)
    paragraph.paragraph_format.space_after = Pt(4)
    for run in paragraph.runs:
        mark_run_red(run)
        set_east_asia_font(run, SONGTI)
        run.font.size = Pt(10.5)


def insert_after(paragraph: Paragraph, text: str, label: str = "【修改后参考】") -> Paragraph:
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    new_para = Paragraph(new_p, paragraph._parent)
    new_para.style = "Rewrite Red Reference"
    r1 = new_para.add_run(label)
    r1.bold = True
    r2 = new_para.add_run(text)
    for run in (r1, r2):
        mark_run_red(run)
        set_east_asia_font(run, SONGTI)
        run.font.size = Pt(10.5)
    new_para.paragraph_format.space_before = Pt(2)
    new_para.paragraph_format.space_after = Pt(4)
    return new_para


def nonempty_previous(paragraphs, index: int):
    for j in range(index - 1, -1, -1):
        if paragraphs[j].text.strip():
            return paragraphs[j]
    return None


def nonempty_next(paragraphs, index: int):
    for j in range(index + 1, len(paragraphs)):
        if paragraphs[j].text.strip():
            return paragraphs[j]
    return None


def starts_with_any(text: str, prefixes: list[str]) -> bool:
    return any(text.startswith(prefix) for prefix in prefixes)


def mark_code_block(paragraphs, title_text: str) -> None:
    for i, paragraph in enumerate(paragraphs):
        if paragraph.text.strip() != title_text:
            continue
        mark_paragraph_red(paragraph)
        j = i + 1
        code_started = False
        while j < len(paragraphs):
            text = paragraphs[j].text.strip()
            if not text:
                j += 1
                continue
            if text.startswith("【修改建议】") or text.startswith("【修改后参考】"):
                j += 1
                continue
            if (
                text.startswith("5.")
                or text.startswith("图")
                or text.startswith("结")
                or text.startswith("参考文献")
                or text.startswith("致")
            ):
                break
            code_started = True
            mark_paragraph_red(paragraphs[j])
            for run in paragraphs[j].runs:
                if text.startswith(("@", "public ", "AuthUser ", "List<", "notifications", "select ", "from ", "where ", "return ", "async ", "const ", "await ", "if ", "}", "url:", "method:", "data:", "params:", "page", "songs.", "liked.", "favorited.")):
                    set_east_asia_font(run, CONSOLAS)
            j += 1
        if code_started:
            continue


doc = Document(str(SRC))

if "Rewrite Red Reference" not in doc.styles:
    style = doc.styles.add_style("Rewrite Red Reference", WD_STYLE_TYPE.PARAGRAPH)
    style.font.name = SONGTI
    style._element.rPr.rFonts.set(qn("w:eastAsia"), SONGTI)
    style.font.size = Pt(10.5)
    style.font.color.rgb = RED
    style.paragraph_format.space_before = Pt(2)
    style.paragraph_format.space_after = Pt(4)

paragraphs = list(doc.paragraphs)

# 1. Mark the original places that correspond to existing red suggestions.
skip_previous_for = ("封面/内封题名",)
for i, paragraph in enumerate(paragraphs):
    text = paragraph.text.strip()
    if not text.startswith("【修改建议】"):
        continue
    if any(key in text for key in skip_previous_for):
        continue
    prev = nonempty_previous(paragraphs, i)
    if prev is not None:
        mark_paragraph_red(prev)

# 2. Mark additional original paragraphs that are rewritten as whole paragraphs.
problem_prefixes = [
    "随着互联网技术和数字媒体的快速发展，音乐创作与传播方式也发生了明显变化。",
    "本文主要研究分析了如何开发出一个具有实用性的原创歌曲分享平台",
    "本文内容从基本的系统架构到具体的编程框架",
    "随着移动互联网、数字音频技术和 Web 应用技术的不断发展",
    "但从目前原创歌曲分享平台的发展情况来看",
    "从数据关系看，普通用户与歌曲作品之间是一对多关系",
    "举报业务由 reports 和 comment_reports 共同支撑",
    "后端开发主要采用 Java 语言。",
    "在数据访问方面，后端通过 JDBC 技术与 MySQL 数据库建立连接",
    "游客模块面向未登录访问者，主要提供登录注册",
    "作为数字音乐服务建设的重要组成部分",
    "原创音乐传播是当前数字音乐平台发展的一个重点方向",
    "通过本文的分析，可以看出目前原创歌曲分享平台建设中仍存在一些共性问题",
    "加强原创音乐作品的传播与保护",
]

for paragraph in paragraphs:
    text = paragraph.text.strip()
    if starts_with_any(text, problem_prefixes):
        mark_paragraph_red(paragraph)

# 3. Mark code titles and their original code blocks.
for title in [
    "创作者中心作品管理代码：",
    "消息通知代码：",
    "音乐互动代码：",
    "管理员账号新增功能实现代码：",
    "游客发现音乐代码：",
]:
    mark_code_block(paragraphs, title)

# 4. Mark the duplicated title in the cover/title table without touching the original file.
for table in doc.tables[:2]:
    mark_continuation = False
    for row in table.rows:
        row_text = " ".join(cell.text.strip() for cell in row.cells)
        if "基于Spring Boot+Vue实现的的原创" in row_text:
            mark_continuation = True
            for cell in row.cells:
                if "基于Spring Boot+Vue实现的的原创" in cell.text:
                    mark_cell_red(cell)
            continue
        if mark_continuation and "歌曲分享平台" in row_text:
            for cell in row.cells:
                if "歌曲分享平台" in cell.text:
                    mark_cell_red(cell)
            mark_continuation = False

# 5. Mark the reference list because it needs topical replacement.
in_references = False
for paragraph in paragraphs:
    text = paragraph.text.strip()
    if text == "参考文献":
        in_references = True
        mark_paragraph_red(paragraph)
        continue
    if in_references and text.startswith("致"):
        break
    if in_references and text:
        mark_paragraph_red(paragraph)

# 6. Add revised reference paragraphs after the related red suggestion paragraphs.
rewrite_by_suggestion_prefix = {
    "【修改建议】封面/内封题名": "题目建议统一为“基于Spring Boot+Vue实现的原创歌曲分享平台”，删除重复的“的”，保持封面、内封、诚信声明和正文题名表述一致。",
    "【修改建议】摘要已经覆盖技术和功能": "本文围绕原创歌曲在线发布、浏览互动和后台维护等需求，构建了一个基于 Vue3 与 Spring Boot 的原创歌曲分享平台。系统面向游客、普通用户和管理员三类角色，普通用户可在创作者中心发布作品、管理个人歌曲、参与收藏点赞、评论回复、举报反馈和消息通知查看，管理员可对用户、分类、作品、评论、举报和资讯等内容进行维护。平台使用 MySQL 保存核心业务数据，并通过 Token 鉴权和文件上传功能支撑访问控制以及封面、音频、歌词等资源管理。",
    "【修改建议】该段总结性较强": "系统实现后，已形成游客浏览、用户创作互动和管理员后台维护的基本业务闭环。游客可以浏览首页、歌单、歌手和歌曲详情；普通用户可以完成作品发布、互动反馈和个人中心管理；管理员可以完成平台基础数据和内容信息维护。运行结果表明，该系统能够满足原创歌曲分享平台的基本使用需求。",
    "【修改建议】研究背景中引用较少": "随着数字音乐平台和在线内容社区的发展，原创音乐作品的传播逐渐从单一展示转向发布、互动、反馈和治理并重的模式。创作者不仅需要上传音频文件，还需要管理封面、歌词、分类、发布时间等作品信息；用户也不再只是被动收听，而是通过收藏、点赞、评论、回复和举报等方式参与作品传播。因此，建设面向原创歌曲发布与互动管理的 Web 平台具有较明确的应用价值。",
    "【修改建议】这一段与项目联系较好": "结合当前原创歌曲分享平台的发展现状可以看出，平台建设不仅要解决歌曲浏览和播放问题，还需要关注创作者作品管理、用户互动反馈和后台内容治理。本项目通过创作者中心实现个人作品发布与管理，通过评论回复、收藏点赞和举报功能增强用户互动，通过后台管理和消息通知提升平台维护效率，从而回应当前平台建设中互动不足和治理不集中等问题。",
    "【修改建议】数据库关系说明与项目基本一致": "从数据关系看，普通用户与歌曲作品之间是一对多关系，songs.userid 记录创作者编号；音乐分类与歌曲作品主要通过 categories.categories 和 songs.categories 按分类名称进行关联查询，而不是依赖外键约束；评论、评论点赞、评论回复和评论举报围绕 comments 表继续展开；收藏和歌曲点赞统一保存在 interactions 表中，并通过 type 字段区分互动类型。",
    "【修改建议】该段能体现项目实际设计": "举报业务由 reports 和 comment_reports 共同支撑。reports 表保存管理端需要审核的统一举报记录，reporttype 用于区分歌曲举报和评论举报；notice_reads 表只保存用户已读过的通知标识，通知正文不单独落表，而是由后端根据举报、点赞、评论回复等业务数据动态聚合生成。",
    "【修改建议】此处对 Java 的介绍较教材化": "本项目后端使用 Java 与 Spring Boot 实现接口服务，主要承担登录鉴权、歌曲数据查询、作品发布、评论回复、举报处理、文件上传和消息通知查询等业务逻辑。后端通过统一返回对象封装处理结果，并结合拦截器校验 Token，使普通用户和管理员能够在各自权限范围内访问对应接口。",
    "【修改建议】项目实际主要使用 JdbcTemplate": "在数据访问方面，项目主要使用 Spring JDBC 中的 JdbcTemplate 和 SimpleJdbcInsert 完成数据库操作。服务端根据不同业务接口执行分页查询、条件筛选、新增、修改和删除等操作，并通过模块配置减少重复 CRUD 代码，使数据访问逻辑更加统一。",
    "【修改建议】代码展示建议统一使用等宽字体": "标题可调整为“创作者中心作品发布与管理代码”。展示时建议保留 loadMySongs() 和 submitPublish() 两个方法：前者用于加载当前用户发布的作品列表，后者根据 editingSongId 判断执行新增作品或修改作品，并在提交成功后重新加载作品数据。",
    "【修改建议】该代码标题建议改为": "标题可调整为“消息通知后端查询代码”。该接口根据当前登录用户编号查询作品被举报、作品被点赞等通知数据，并按照 addtime 倒序封装为通知列表，返回给前端消息通知弹窗展示。",
    "【修改建议】该接口是通用保存接口": "标题可调整为“管理员账号新增核心接口代码”。管理员账号新增页面提交时请求 /admins/save，后端通过通用 save 接口完成权限校验，并调用 legacyCrudService.save() 将账号信息写入 admins 表。",
    "【修改建议】游客模块通常不包含": "游客模块面向未登录访问者，主要提供首页推荐、歌单浏览、歌手浏览和音乐详情查看等功能。游客可以在不登录的情况下了解平台作品内容，当需要发布作品、收藏点赞、发表评论或进入个人中心时，再通过登录或注册入口转为普通用户。",
    "【修改建议】结论开头较像通用模板": "本文围绕原创歌曲分享平台的建设与实现展开，完成了游客浏览、普通用户创作互动和管理员后台维护三类角色的主要功能。系统以原创歌曲作品为核心，结合分类浏览、作品发布、评论回复、收藏点赞、举报反馈和消息通知等功能，初步实现了原创音乐作品从发布到互动再到管理的业务流程。从功能应用看，平台能够为创作者提供作品发布和个人作品管理入口，为普通用户提供歌曲浏览、收藏点赞、评论交流和举报反馈渠道，也为管理员提供用户、分类、作品、评论、举报和资讯等后台维护功能。",
    "【修改建议】这里讨论的是行业/平台现状不足": "通过分析可以看出，当前原创歌曲分享平台建设仍存在原创作品推广渠道有限、用户互动深度不足、内容审核机制有待完善、个性化服务水平不高等共性问题。因此，后续平台建设可从内容质量、用户服务、平台治理和智能推荐等方面继续优化。今后，原创歌曲分享平台的发展应更加重视原创作品传播、用户体验提升和平台内容治理，通过完善互动反馈机制、加强内容审核管理，并结合个性化推荐等技术手段，进一步提升平台的服务效果和应用价值。",
    "【修改建议】参考文献与论文主题匹配度偏低": "参考文献建议重新调整为三类：一类为数字音乐平台、原创音乐传播、在线社区或用户生成内容相关研究；一类为 Spring Boot、Vue3、前后端分离和 Web 系统开发相关资料；一类为 MySQL、Token 鉴权、文件上传或 Web 安全相关资料。校园信息系统方向文献可少量保留作为信息系统建设参考，但不宜占主要比例。",
}

paragraphs_before_insert = list(doc.paragraphs)
for paragraph in reversed(paragraphs_before_insert):
    text = paragraph.text.strip()
    for prefix, rewrite in rewrite_by_suggestion_prefix.items():
        if text.startswith(prefix):
            insert_after(paragraph, rewrite)
            break

doc.save(str(OUT))
copyfile(OUT, FINAL)
print(f"saved={OUT}")
print(f"final={FINAL}")
