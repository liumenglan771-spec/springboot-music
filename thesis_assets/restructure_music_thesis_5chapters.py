from __future__ import annotations

import importlib.util
import shutil
from pathlib import Path

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt


ROOT = Path(__file__).resolve().parent.parent
SOURCE_DOCX = ROOT / "music.enhanced.5chapter.docx"
DOCX = ROOT / "music.enhanced.template-structure.docx"
TMP_DOCX = ROOT / "music.enhanced.template-structure.tmp.docx"
BACKUP_DOCX = ROOT / "music.enhanced.5chapter.before-template-structure.docx"
ASSETS = ROOT / "thesis_assets"
TABLE_GEOMETRY = Path(
    r"C:\Users\liulanlan\.codex\plugins\cache\openai-primary-runtime\documents\26.430.10722\skills\documents\scripts\table_geometry.py"
)


def load_table_geometry():
    spec = importlib.util.spec_from_file_location("table_geometry", TABLE_GEOMETRY)
    if spec is None or spec.loader is None:
        return None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


TG = load_table_geometry()


def set_run_font(run, *, name="宋体", size=12, bold=None, italic=None):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), "Times New Roman" if name == "宋体" else name)
    run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), "Times New Roman" if name == "宋体" else name)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def format_body_paragraph(paragraph, *, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    paragraph.alignment = align
    fmt = paragraph.paragraph_format
    fmt.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    fmt.space_before = Pt(0)
    fmt.space_after = Pt(0)
    if indent:
        fmt.first_line_indent = Pt(24)


def add_body(doc, text):
    paragraph = doc.add_paragraph()
    format_body_paragraph(paragraph)
    run = paragraph.add_run(text)
    set_run_font(run, size=12)
    return paragraph


def add_heading(doc, text, level=1, *, page_break=False):
    if page_break:
        doc.add_page_break()
    paragraph = doc.add_paragraph(style=f"Heading {level}")
    paragraph.clear()
    run = paragraph.add_run(text)
    if level == 1:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.space_before = Pt(12)
        paragraph.paragraph_format.space_after = Pt(12)
        set_run_font(run, name="黑体", size=16, bold=True)
    elif level == 2:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
        paragraph.paragraph_format.space_before = Pt(8)
        paragraph.paragraph_format.space_after = Pt(4)
        set_run_font(run, name="黑体", size=14, bold=True)
    else:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
        paragraph.paragraph_format.space_before = Pt(6)
        paragraph.paragraph_format.space_after = Pt(3)
        set_run_font(run, name="黑体", size=12, bold=True)
    return paragraph


def add_caption(doc, text):
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(3)
    paragraph.paragraph_format.space_after = Pt(6)
    run = paragraph.add_run(text)
    set_run_font(run, size=10.5)
    return paragraph


def set_table_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = f"w:{edge}"
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "4")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), "999999")


def add_figure(doc, filename, caption, width=5.8):
    path = ASSETS / filename
    if path.exists():
        paragraph = doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = paragraph.add_run()
        run.add_picture(str(path), width=Inches(width))
    else:
        paragraph = doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = paragraph.add_run(f"（图片文件缺失：{filename}）")
        set_run_font(run, size=10.5)
    add_caption(doc, caption)


def add_table(doc, caption, headers, rows, weights=(1.4, 1.8, 1.8, 4.8)):
    add_caption(doc, caption)
    table = doc.add_table(rows=1, cols=len(headers))
    table_style_names = {style.name for style in doc.styles if style.type == WD_STYLE_TYPE.TABLE}
    if "Table Grid" in table_style_names:
        table.style = "Table Grid"
    elif "Normal Table" in table_style_names:
        table.style = "Normal Table"
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_table_borders(table)
    header_cells = table.rows[0].cells
    for idx, header in enumerate(headers):
        header_cells[idx].text = ""
        p = header_cells[idx].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(header)
        set_run_font(run, name="黑体", size=10.5, bold=True)
        header_cells[idx].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    for row in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            cells[idx].text = ""
            p = cells[idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if idx == len(headers) - 1 else WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            run = p.add_run(str(value))
            set_run_font(run, size=10.5)
            cells[idx].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    if TG is not None:
        width = TG.section_content_width_dxa(doc.sections[0])
        widths = TG.column_widths_from_weights(weights, width)
        TG.apply_table_geometry(table, widths, table_width_dxa=sum(widths), indent_dxa=0)
    return table


def add_code_block(doc, caption, code):
    add_caption(doc, caption)
    for line in code.strip("\n").splitlines():
        paragraph = doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
        paragraph.paragraph_format.first_line_indent = Pt(0)
        paragraph.paragraph_format.left_indent = Pt(18)
        paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)
        run = paragraph.add_run(line)
        set_run_font(run, name="Consolas", size=9.5)


def keep_front_matter(doc):
    keep_idx = None
    for idx, paragraph in enumerate(doc.paragraphs):
        text = paragraph.text.strip()
        if text.startswith("Keywords:"):
            keep_idx = idx
            break
    if keep_idx is None:
        keep_idx = 28
    keep_element = doc.paragraphs[keep_idx]._p
    body = doc._body._element
    seen = False
    for child in list(body):
        if child is keep_element:
            seen = True
            continue
        if seen and child.tag != qn("w:sectPr"):
            body.remove(child)


def add_toc(doc):
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run("目    录")
    set_run_font(run, name="黑体", size=16, bold=True)

    entries = [
        (1, "第 1 章 绪论"),
        (2, "1.1 研究背景和价值"),
        (3, "1.1.1 研究背景"),
        (3, "1.1.2 研究价值"),
        (2, "1.2 研究现状"),
        (2, "1.3 研究内容"),
        (1, "第 2 章 系统设计"),
        (2, "2.1 系统功能设计"),
        (2, "2.2 前端"),
        (3, "2.2.1 用户界面"),
        (3, "2.2.2 交互逻辑"),
        (2, "2.3 后端"),
        (2, "2.4 数据交互"),
        (1, "第 3 章 数据库设计"),
        (2, "3.1 数据库"),
        (2, "3.2 数据结构"),
        (3, "3.2.1 基础表结构"),
        (3, "3.2.2 交互扩展表结构"),
        (1, "第 4 章 系统开发的相关技术"),
        (2, "4.1 前端开发技术"),
        (2, "4.2 后端开发技术"),
        (2, "4.3 数据库技术"),
        (2, "4.4 开发框架"),
        (1, "第 5 章 系统界面展示和部分代码"),
        (2, "5.1 用户首页"),
        (3, "5.1.1 歌曲详情与播放互动界面"),
        (2, "5.2 管理员模块"),
        (3, "5.2.1 用户管理"),
        (3, "5.2.2 音乐分类管理"),
        (3, "5.2.3 音乐分享与举报管理"),
        (2, "5.3 创作者模块"),
        (3, "5.3.1 创作者中心"),
        (3, "5.3.2 作品发布与消息通知"),
        (2, "5.4 部分代码和测试"),
        (3, "5.4.1 Token 鉴权实现"),
        (3, "5.4.2 歌曲查询与互动实现"),
        (3, "5.4.3 文件上传实现"),
        (3, "5.4.4 系统测试与结果分析"),
        (1, "结    论"),
        (1, "参考文献"),
        (1, "致    谢"),
    ]
    for level, text in entries:
        paragraph = doc.add_paragraph()
        paragraph.paragraph_format.left_indent = Pt(24 if level == 2 else 0)
        paragraph.paragraph_format.space_after = Pt(1)
        run = paragraph.add_run(text)
        set_run_font(run, size=11 if level == 2 else 12, bold=(level == 1))
    doc.add_page_break()


def add_chapter_1(doc):
    add_heading(doc, "第 1 章 绪论", 1)
    add_heading(doc, "1.1 研究背景和价值", 2)
    add_body(doc, "原创歌曲分享平台不是单纯的音频展示站点，而是将作品发布、分类浏览、在线播放、评论互动、举报处理和创作者管理整合在一起的内容平台。围绕这一目标设计系统，有助于把作品数据、用户行为和平台治理统一到同一套业务结构中。")
    add_heading(doc, "1.1.1 研究背景", 3)
    for text in [
        "随着移动互联网和数字音频技术的发展，音乐作品的生产方式和传播方式发生了明显变化。个人创作者可以通过普通录音设备、音频编辑软件和网络平台完成歌曲制作与发布，原创音乐内容的数量持续增长。对于此类内容而言，单纯保存音频文件已经无法满足用户需求，作品还需要配套封面、歌词、创作说明、作者信息、分类标签和互动反馈，才能形成完整的传播链路。",
        "传统静态展示类站点通常只提供作品列表和简单详情，难以支撑歌曲检索、分类浏览、在线播放、收藏点赞、评论回复、举报处理和创作者个人管理等连续业务。原创歌曲分享平台则需要同时面向游客、普通用户和管理员三类主体：游客关注低门槛浏览，普通用户关注互动与作品发布，管理员关注分类、资讯、用户、评论和举报等数据维护。三类角色的业务边界共同构成平台的核心需求。",
        "本系统以原创歌曲分享平台为研究对象，采用 Spring Boot、Vue3 和 MySQL 构建前端与服务端分离的 B/S 架构系统。系统围绕音乐分享表组织歌曲资源，结合用户表、分类表、评论表、收藏点赞表、举报表、资讯表和配置表，完成从作品发布、作品展示、用户互动到平台治理的业务闭环。该课题具有较典型的 Web 系统工程特征，适合从系统设计、数据库设计、关键技术和界面实现等角度进行系统论述。",
    ]:
        add_body(doc, text)

    add_heading(doc, "1.1.2 研究价值", 3)
    for text in [
        "从应用层面看，原创歌曲分享平台能够为独立音乐创作者提供较完整的作品展示空间。创作者不仅可以上传音频资源，还可以维护封面、歌词、简介和创作背景，使作品呈现从单一文件扩展为结构化内容。普通用户能够通过首页推荐、分类筛选、关键词检索和歌手聚合发现作品，并通过收藏、点赞和评论表达反馈。",
        "从平台治理层面看，原创内容的公开传播需要配套的管理机制。系统通过举报记录、审核状态和审核回复保存用户反馈，使管理员能够对歌曲作品和评论内容进行处理。虽然该机制仍属于基础治理能力，但已经覆盖内容平台中常见的反馈、留痕和审核场景。",
        "从工程实践层面看，本系统同时涉及前端页面组织、服务端接口设计、Token 鉴权、文件上传、关系型数据库建模、通用管理接口复用和页面状态同步等内容。与单纯的后台管理系统相比，原创歌曲分享平台更强调前台体验、用户互动和管理端治理之间的协同，能够较全面体现 Web 应用开发过程中的分层设计思想。",
    ]:
        add_body(doc, text)

    add_heading(doc, "1.2 研究现状", 2)
    for text in [
        "国外音乐平台中，SoundCloud、Spotify、YouTube Music 等产品已经形成较成熟的音乐分发、播放和用户互动模式。其中 SoundCloud 更强调创作者上传和社区传播，用户可以围绕作品进行评论、收藏和转发。这类平台说明，音乐系统的价值不仅在于播放资源，还在于围绕作品形成用户关系和数据反馈。",
        "国内音乐平台中，网易云音乐、QQ 音乐、酷狗音乐等产品已经具备歌曲播放、歌单推荐、评论互动、资讯运营和创作者入驻等能力。尤其是评论区和歌单体系，使用户不再只是被动收听者，而是成为内容传播和情感表达的一部分。但是大型商业平台往往包含复杂版权、推荐算法和运营机制，中小型系统更适合抽取其中的基础业务流程进行实现。",
        "从同类系统实现情况看，部分音乐分享类项目仍停留在单表作品管理和简单播放层面，对游客、普通用户和管理员之间的边界划分不够清晰，对创作者中心、评论回复、举报反馈和通知提醒之间的协同考虑不足。本系统在保留常规管理端维护能力的基础上，进一步增加公开浏览、歌曲详情互动、个人作品管理和消息通知等功能，使系统结构更接近真实内容平台。",
    ]:
        add_body(doc, text)

    add_heading(doc, "1.3 研究内容", 2)
    for text in [
        "本文围绕原创歌曲分享平台的设计与实现展开。第一，分析系统的角色需求和功能需求，明确游客、普通用户和管理员三类用户的业务范围；第二，设计系统总体架构、功能模块、业务流程和接口交互方式；第三，依据项目 SQL 脚本和服务端运行逻辑完成数据库设计说明，重点梳理核心表、交互表和表间关系；第四，说明系统采用的前端、服务端、数据库访问、文件上传和安全控制相关技术；第五，结合真实界面和关键代码说明系统功能实现过程，并通过测试分析验证主要业务流程。",
        "全文大章结构设置为五章。第 1 章为绪论，说明研究背景、价值、现状和研究内容；第 2 章为系统设计，说明系统功能、前端、后端和数据交互；第 3 章为数据库设计，说明数据库与数据结构；第 4 章为系统开发的相关技术，说明前端、后端、数据库和开发框架；第 5 章为系统界面展示和部分代码，结合用户首页、管理员模块、创作者模块与关键代码说明系统实现效果。",
    ]:
        add_body(doc, text)


def add_chapter_2(doc):
    add_heading(doc, "第 2 章 系统设计", 1, page_break=True)
    add_heading(doc, "2.1 系统功能设计", 2)
    for text in [
        "系统用户主要分为游客、普通用户和管理员。游客不需要登录即可访问发现页、歌单页、歌手页、歌曲详情页和资讯详情页，可以浏览歌曲列表、查看歌词、播放歌曲并了解平台资讯。普通用户在注册登录后，可以收藏和点赞歌曲、发表评论、回复评论、举报作品或评论，并在创作者中心管理个人收藏、个人作品、举报记录、个人资料和消息通知。管理员登录管理端后，可以维护用户、音乐分类、音乐分享、评论、收藏、举报、资讯、轮播配置等数据，并查看平台首页统计。",
        "功能需求包括公开浏览、用户认证、歌曲互动、作品发布、创作者中心、平台治理、管理端维护和文件服务等方面。公开浏览需要支持首页聚合、歌曲分页、分类筛选、区域筛选、关键词检索、热门排序、推荐排序和最新排序；歌曲互动需要支持收藏、点赞、评论、评论点赞、评论回复、评论删除和评论举报；作品发布需要支持歌曲文件、封面图片、歌词文件和作品元数据的组合提交；管理端需要支持分页查询、条件筛选、添加、修改、删除和审核处理。",
        "非功能需求主要体现在性能、安全、可靠性、可维护性和易用性。性能方面，首页、歌曲列表、评论列表和管理端列表均应采用分页或限制数量查询，避免一次性加载全部数据。安全方面，公开接口和受保护接口必须区分，收藏、点赞、评论、举报、作品发布、个人资料维护和管理端接口均依赖 Token 校验。可靠性方面，系统需要对空评论、缺失作品文件、非法上传类型和不存在的歌曲编号进行处理。可维护性方面，前端按照公开页面、创作者中心和管理端组织页面，服务端按照认证、公共查询、用户互动、文件服务和通用管理划分接口。",
    ]:
        add_body(doc, text)
    add_figure(doc, "fig_2_1_use_case_formal.png", "图2.1 系统用例图")

    add_heading(doc, "2.2 前端", 2)
    add_body(doc, "前端源代码位于 admin-vue3 目录，整体采用 Vue3、Vue Router、Element Plus、Axios 和 Vite 组织。页面按照公开浏览、创作者中心和管理端三类场景拆分，使普通浏览、个人创作和平台管理的入口互不混淆。")
    add_heading(doc, "2.2.1 用户界面", 3)
    for text in [
        "公开访问界面包括 Discover、Playlists、Artists、SongDetail、NewsDetail 和 PublicLayout 等页面。Discover 页面承担首页发现功能，展示轮播、热门作品、分类入口、歌手聚合和资讯卡片；Playlists 页面按照分类和作品数据组织歌单；Artists 页面按发布者聚合作品；SongDetail 页面展示歌曲封面、音频播放、歌词、创作背景、评论和互动按钮；NewsDetail 页面展示平台资讯。",
        "管理端界面位于 views/modules 目录，包含 users、yonghu、yinyuefenlei、yinyuefenxiang、discussyinyuefenxiang、jubao、storeup、news 和 config 等模块。每个模块通常包含 list.vue 和 add-or-update.vue，用于完成分页列表、条件搜索、添加、编辑、删除和审核处理。创作者中心页面 CreatorCenter 则集中展示普通用户的收藏、作品、举报、资料和通知。",
    ]:
        add_body(doc, text)
    add_heading(doc, "2.2.2 交互逻辑", 3)
    for text in [
        "前端路由采用 hash 模式组织。公开页面不要求登录，创作者中心要求普通用户登录，管理端 /index 及其子路由要求登录并限制普通用户直接进入。当普通用户试图访问管理端路径时，路由守卫会将其引导到创作者中心；当未登录用户访问创作者中心时，会跳转到登录页并记录 redirect 参数。",
        "前端通过封装后的 HTTP 工具与后端交互，在受保护请求中携带 Token。播放相关状态由 playerStore 管理，用户从首页、歌单、歌手页或详情页点击播放时，歌曲信息会同步到播放器状态。文件上传先调用 /file/upload 获取文件名，再将封面、音频、歌词和作品元数据一起提交给后端保存。",
    ]:
        add_body(doc, text)
    add_figure(doc, "fig_3_1_architecture_formal.png", "图2.2 系统总体架构图")

    add_heading(doc, "2.3 后端", 2)
    add_body(doc, "后端源代码位于 springbooton398-backend-v4 目录，整体以 Spring Boot 4 和 Java 21 为基础。后端按照公开音乐查询、用户音乐互动、认证、通用管理、文件服务和系统统计进行职责划分，并通过统一返回对象保持接口响应格式一致。")
    module_rows = [
        ("公开访问模块", "游客、普通用户", "首页聚合、分类浏览、歌曲分页、歌手聚合、歌单生成、资讯详情、歌曲详情查看", "对应前端 Discover、Playlists、Artists、SongDetail、NewsDetail 页面和 /api/public 接口。"),
        ("用户认证模块", "普通用户、管理员", "注册、登录、退出、Token 生成、Token 校验、身份跳转", "普通用户对应 yonghu 表，管理员对应 users 表，登录会话保存在 token 表。"),
        ("用户互动模块", "普通用户", "收藏、点赞、发表评论、评论点赞、评论回复、评论删除、作品举报、评论举报", "主要由 UserMusicInteractionController 实现，互动数据写入 storeup、discussyinlefenxiang、jubao 和交互明细表。"),
        ("创作者中心模块", "普通用户", "我的收藏、我的作品、作品发布、作品编辑、作品删除、我的举报、消息通知、个人资料", "前端 CreatorCenter 页面集中展示个人业务，服务端根据 Token 读取当前用户数据。"),
        ("管理端模块", "管理员", "用户管理、分类管理、音乐分享管理、评论管理、举报审核、资讯管理、配置管理、统计看板", "管理端通过通用 CRUD 服务和模块注册表限定可操作表。"),
        ("文件服务模块", "普通用户、管理员", "上传封面、音频、歌词和文档，下载文件，FLAC 内嵌封面提取", "FileController 负责白名单校验、路径规范化和文件保存。"),
    ]
    add_table(doc, "表2.1 系统功能模块划分表", ["模块", "使用角色", "主要功能", "项目实现依据"], module_rows)
    for text in [
        "系统模块划分体现了前台体验和后台治理并重的特点。公开访问模块负责降低浏览门槛，用户互动模块负责产生用户行为数据，创作者中心模块负责支持内容生产，管理端模块负责维护平台基础数据和治理记录。各模块通过统一接口和数据库表连接，形成从内容生产到内容消费再到平台治理的闭环。",
    ]:
        add_body(doc, text)

    add_heading(doc, "2.4 数据交互", 2)
    for text in [
        "用户浏览流程从发现页开始。前端调用 /api/public/home 获取轮播、热门歌曲、分类、资讯和歌手信息，再调用 /api/public/songs 获取分页歌曲列表。用户可以通过关键词、分类、区域和排序条件重新请求列表。进入歌曲详情页后，服务端读取歌曲信息并同步增加点击量，同时返回最近评论数据。若用户需要收藏、点赞、评论或举报，系统会先检查登录状态，未登录用户被引导到登录页，登录成功后再执行对应操作。",
        "作品发布流程由文件上传和作品信息保存两个阶段构成。普通用户进入创作者中心后，先选择封面、歌曲文件和歌词文件，前端通过 /file/upload 上传文件并获得返回文件名；随后提交歌曲标题、分类、区域、发布时间、简介、创作背景和文件路径。服务端根据 Token 读取当前用户编号、账号和姓名，将作品写入 yinlefenxiang 表。作品发布后可以在首页、歌曲列表、歌曲详情页和个人作品列表中被查询。",
        "举报处理流程体现平台治理。用户可以在歌曲详情页举报作品，也可以在评论区举报评论。服务端读取被举报对象的作品名称、发布时间、简介、发布用户和评论内容等信息，写入 jubao 表，并通过 reporttype 区分作品举报和评论举报。管理员在管理端举报页面查看举报原因和详细说明，填写审核状态和审核回复，使举报处理形成记录。",
    ]:
        add_body(doc, text)
    add_figure(doc, "fig_3_2_business_flow_formal.png", "图2.3 用户浏览与互动流程图")
    add_figure(doc, "fig_3_3_publish_flow_formal.png", "图2.4 作品发布流程图")

    add_body(doc, "在接口层面，系统将公开读取接口、登录用户互动接口、管理端通用接口和文件接口分开组织。主要业务接口如下表所示。")
    api_rows = [
        ("/api/public/categories", "GET", "游客", "获取音乐分类及各分类作品数量"),
        ("/api/public/home", "GET", "游客", "获取首页轮播、热门作品、分类、资讯和歌手聚合数据"),
        ("/api/public/songs", "GET", "游客", "按关键词、分类、区域和排序方式分页查询歌曲"),
        ("/api/public/songs/{id}", "GET", "游客", "获取歌曲详情并增加点击量"),
        ("/api/public/songs/{id}/comments", "GET", "游客/用户", "分页获取评论、点赞状态和回复列表"),
        ("/api/user/music/songs/{id}/favorite", "POST", "普通用户", "切换歌曲收藏状态"),
        ("/api/user/music/songs/{id}/like", "POST", "普通用户", "切换歌曲点赞状态并同步点赞数"),
        ("/api/user/music/songs/{id}/comment", "POST", "普通用户", "发表歌曲评论"),
        ("/api/user/music/comments/{id}/reply", "POST", "普通用户", "回复指定评论"),
        ("/api/user/music/songs/{id}/report", "POST", "普通用户", "举报歌曲作品"),
        ("/api/user/music/comments/{id}/report", "POST", "普通用户", "举报评论内容"),
        ("/api/user/music/my-songs", "GET/POST", "普通用户", "查询和发布个人作品"),
        ("/api/user/music/notifications", "GET", "普通用户", "聚合评论、点赞、收藏、回复和举报通知"),
        ("/file/upload", "POST", "登录用户", "上传封面、音频、歌词或其他允许文件"),
    ]
    add_table(doc, "表2.2 主要业务接口说明表", ["接口路径", "方法", "访问主体", "功能说明"], api_rows, weights=(2.8, 1.0, 1.2, 4.0))
    add_body(doc, "接口交互设计遵循公开读取和登录写入分离的原则。公开接口只返回平台可公开展示的数据，不返回用户密码、Token 等敏感信息；受保护接口由服务端统一校验 Token，并从请求上下文读取当前用户身份，避免前端伪造用户编号。统一返回结构使前端能够按照 code、msg 和 data 处理成功、失败和未登录状态。")


def schema_tables():
    return [
        ("表3.1 管理员表（users）", [
            ("id", "bigint", "主键，自增", "管理员编号"),
            ("username", "varchar(100)", "非空", "管理员登录账号"),
            ("password", "varchar(100)", "非空", "管理员登录密码"),
            ("role", "varchar(100)", "默认管理员", "账号角色"),
            ("addtime", "timestamp", "默认当前时间", "新增时间"),
        ]),
        ("表3.2 普通用户表（yonghu）", [
            ("id", "bigint", "主键，自增", "普通用户编号"),
            ("addtime", "timestamp", "默认当前时间", "创建时间"),
            ("yonghuzhanghao", "varchar(200)", "非空，唯一", "用户账号"),
            ("mima", "varchar(200)", "非空", "用户密码"),
            ("yonghuxingming", "varchar(200)", "非空", "用户姓名或昵称"),
            ("touxiang", "varchar(200)", "可空", "用户头像路径"),
            ("xingbie", "varchar(200)", "可空", "性别"),
            ("nianling", "varchar(200)", "可空", "年龄"),
            ("lianxidianhua", "varchar(200)", "可空", "联系电话"),
        ]),
        ("表3.3 登录令牌表（token）", [
            ("id", "bigint", "主键，自增", "令牌记录编号"),
            ("userid", "bigint", "非空", "登录用户编号"),
            ("username", "varchar(100)", "非空", "登录账号"),
            ("tablename", "varchar(100)", "可空", "用户来源表，区分 users 与 yonghu"),
            ("role", "varchar(100)", "可空", "登录角色"),
            ("token", "varchar(200)", "非空", "随机生成的访问令牌"),
            ("addtime", "timestamp", "默认当前时间", "令牌生成时间"),
            ("expiratedtime", "timestamp", "非空", "令牌过期时间"),
        ]),
        ("表3.4 音乐分类表（yinlefenlei）", [
            ("id", "bigint", "主键，自增", "分类编号"),
            ("addtime", "timestamp", "默认当前时间", "创建时间"),
            ("yinlefenlei", "varchar(200)", "可空", "分类名称，如摇滚、民族、曲风、古典"),
        ]),
        ("表3.5 音乐分享表（yinlefenxiang）", [
            ("id", "bigint", "主键，自增", "作品编号"),
            ("addtime", "timestamp", "默认当前时间", "创建时间"),
            ("yinlefenlei", "varchar(200)", "可空", "音乐分类"),
            ("yinlemingcheng", "varchar(200)", "可空", "音乐名称"),
            ("yinleshipin", "varchar(200)", "可空", "歌曲、音频或视频文件路径"),
            ("quyu", "varchar(200)", "可空", "地区来源"),
            ("shipinfengmian", "varchar(200)", "可空", "作品封面路径"),
            ("fabushijian", "date", "可空", "发布时间"),
            ("geci", "varchar(200)", "可空", "歌词文本或歌词文件路径"),
            ("jianjie", "longtext", "可空", "作品简介"),
            ("chuangzuobeijing", "longtext", "可空", "创作背景"),
            ("yonghuzhanghao", "varchar(200)", "可空", "发布用户账号"),
            ("yonghuxingming", "varchar(200)", "可空", "发布用户姓名"),
            ("thumbsupnum", "int", "默认 0", "点赞数量"),
            ("crazilynum", "int", "默认 0", "踩数量，保留字段"),
            ("clicktime", "datetime", "可空", "最近点击时间"),
            ("clicknum", "int", "默认 0", "点击次数"),
            ("userid", "bigint", "可空", "发布用户编号"),
        ]),
        ("表3.6 音乐评论表（discussyinlefenxiang）", [
            ("id", "bigint", "主键，自增", "评论编号"),
            ("addtime", "timestamp", "默认当前时间", "评论时间"),
            ("refid", "bigint", "非空", "关联歌曲编号"),
            ("userid", "bigint", "非空", "评论用户编号"),
            ("nickname", "varchar(200)", "可空", "评论用户昵称"),
            ("content", "longtext", "非空", "评论内容"),
            ("reply", "longtext", "可空", "管理端回复内容，兼容原表结构"),
        ]),
        ("表3.7 收藏点赞表（storeup）", [
            ("id", "bigint", "主键，自增", "收藏或点赞记录编号"),
            ("addtime", "timestamp", "默认当前时间", "行为发生时间"),
            ("userid", "bigint", "非空", "行为用户编号"),
            ("refid", "bigint", "可空", "关联作品编号"),
            ("tablename", "varchar(200)", "可空", "关联表名，歌曲为 yinlefenxiang"),
            ("name", "varchar(200)", "非空", "作品名称快照"),
            ("picture", "varchar(200)", "非空", "作品封面快照"),
            ("type", "varchar(200)", "默认 1", "行为类型，1 为收藏，21 为点赞，22 为踩"),
            ("inteltype", "varchar(200)", "可空", "推荐类型，保留字段"),
        ]),
        ("表3.8 举报表（jubao）", [
            ("id", "bigint", "主键，自增", "举报记录编号"),
            ("addtime", "timestamp", "默认当前时间", "举报提交时间"),
            ("yinlemingcheng", "varchar(200)", "可空", "被举报作品名称"),
            ("fabushijian", "date", "可空", "被举报作品发布时间"),
            ("shipinjianjie", "longtext", "可空", "作品简介或被举报评论内容"),
            ("yonghuzhanghao", "varchar(200)", "可空", "被举报对象所属用户账号"),
            ("yonghuxingming", "varchar(200)", "可空", "被举报对象所属用户姓名"),
            ("jubaoyuanyin", "varchar(200)", "可空", "举报原因"),
            ("liyou", "longtext", "可空", "举报详细说明"),
            ("sfsh", "varchar(200)", "默认 否", "是否审核或审核状态"),
            ("shhf", "longtext", "可空", "审核回复"),
            ("thumbsupnum", "int", "默认 0", "赞，兼容字段"),
            ("crazilynum", "int", "默认 0", "踩，兼容字段"),
            ("clicknum", "int", "默认 0", "点击次数，兼容字段"),
            ("userid", "bigint", "可空", "被举报内容所属用户编号"),
            ("reporterid", "bigint", "运行时补充", "举报人编号"),
            ("reporttype", "varchar(50)", "运行时补充", "举报类型，song 或 comment"),
            ("songid", "bigint", "运行时补充", "关联作品编号"),
            ("commentid", "bigint", "运行时补充", "关联评论编号"),
        ]),
        ("表3.9 音乐资讯表（news）", [
            ("id", "bigint", "主键，自增", "资讯编号"),
            ("addtime", "timestamp", "默认当前时间", "发布时间"),
            ("title", "varchar(200)", "非空", "资讯标题"),
            ("introduction", "longtext", "可空", "资讯简介"),
            ("picture", "varchar(200)", "非空", "资讯图片路径"),
            ("content", "longtext", "非空", "资讯正文"),
        ]),
        ("表3.10 系统配置表（config）", [
            ("id", "bigint", "主键，自增", "配置编号"),
            ("name", "varchar(100)", "非空", "配置参数名称"),
            ("value", "varchar(100)", "可空", "配置参数值，首页轮播等资源可读取该字段"),
        ]),
        ("表3.11 评论点赞表（music_comment_like）", [
            ("id", "bigint", "主键，自增", "评论点赞记录编号"),
            ("comment_id", "bigint", "非空，联合唯一", "被点赞评论编号"),
            ("user_id", "bigint", "非空，联合唯一", "点赞用户编号"),
            ("addtime", "timestamp", "默认当前时间", "点赞时间"),
        ]),
        ("表3.12 评论回复表（music_comment_reply）", [
            ("id", "bigint", "主键，自增", "回复编号"),
            ("comment_id", "bigint", "非空", "被回复评论编号"),
            ("song_id", "bigint", "非空", "评论所属歌曲编号"),
            ("user_id", "bigint", "非空", "回复用户编号"),
            ("nickname", "varchar(200)", "可空", "回复用户昵称"),
            ("content", "longtext", "非空", "回复内容"),
            ("addtime", "timestamp", "默认当前时间", "回复时间"),
        ]),
        ("表3.13 评论举报明细表（music_comment_report）", [
            ("id", "bigint", "主键，自增", "评论举报明细编号"),
            ("comment_id", "bigint", "非空", "被举报评论编号"),
            ("song_id", "bigint", "非空", "评论所属歌曲编号"),
            ("comment_user_id", "bigint", "非空", "评论发布用户编号"),
            ("reporter_id", "bigint", "非空", "举报人编号"),
            ("nickname", "varchar(200)", "可空", "被举报评论用户昵称"),
            ("reason", "varchar(255)", "非空", "举报原因"),
            ("content", "longtext", "可空", "被举报评论内容快照"),
            ("addtime", "timestamp", "默认当前时间", "举报时间"),
        ]),
        ("表3.14 通知已读表（music_notification_read）", [
            ("id", "bigint", "主键，自增", "已读记录编号"),
            ("user_id", "bigint", "非空，联合唯一", "接收通知用户编号"),
            ("notification_key", "varchar(255)", "非空，联合唯一", "通知唯一标识"),
            ("addtime", "timestamp", "默认当前时间", "标记已读时间"),
        ]),
    ]


def add_chapter_3(doc):
    add_heading(doc, "第 3 章 数据库设计", 1, page_break=True)
    add_heading(doc, "3.1 数据库", 2)
    for text in [
        "数据库设计以项目真实 SQL 脚本和服务端运行逻辑为依据。系统数据主要围绕用户、作品、分类、评论、收藏点赞、举报、资讯、配置和登录令牌展开，其中音乐分享表是业务中心表，普通用户表和管理员表提供身份基础，评论表、收藏点赞表和举报表承载用户互动与平台治理。",
        "在设计原则上，系统首先保证业务数据可追踪。作品记录保存发布用户账号、姓名和编号，评论记录保存评论用户编号和昵称，举报记录保存被举报对象和审核结果，使管理员能够定位内容来源。其次，系统采用结构化数据与文件资源分离的方式，数据库保存文件路径，上传目录保存实际文件，降低数据库体积并方便资源访问。再次，系统兼容原有表结构，并通过服务端运行时补充交互明细表和举报扩展字段，使评论点赞、评论回复、评论举报和消息已读功能能够独立维护。",
    ]:
        add_body(doc, text)

    add_heading(doc, "3.2 数据结构", 2)
    for text in [
        "从概念结构看，普通用户可以发布多个音乐作品，也可以对多个作品进行收藏、点赞、评论和举报；一个音乐作品属于一个音乐分类，可以拥有多条评论、收藏点赞记录和举报记录；评论可以被点赞、回复或举报；管理员主要负责维护用户、分类、作品、评论、举报、资讯和配置数据。资讯和配置虽然不直接参与歌曲互动，但为首页内容展示和轮播资源提供数据来源。",
        "系统 E-R 结构以音乐作品为中心展开。用户与作品之间是发布关系，作品与评论之间是一对多关系，用户与作品之间通过收藏点赞表形成多对多行为关系，用户与举报之间形成提交关系，管理员通过管理端对各类数据进行维护。评论点赞、评论回复、评论举报和通知已读等表进一步细化了互动行为，使系统不仅能展示歌曲，还能记录围绕歌曲产生的用户反馈。",
    ]:
        add_body(doc, text)
    add_figure(doc, "fig_4_1_er_formal.png", "图3.1 系统 E-R 图")

    add_heading(doc, "3.2.1 基础表结构", 3)
    add_body(doc, "系统逻辑结构设计主要包含基础业务表和交互扩展表两类。基础业务表来自 db.sql，保证账号、作品、分类、评论、收藏、举报、资讯、配置和 Token 会话能够运行；交互扩展表由服务端在需要时创建，用于支撑评论点赞、评论回复、评论举报和消息已读状态。各表字段说明如下。")
    for caption, rows in schema_tables():
        add_table(doc, caption, ["字段名", "数据类型", "约束", "字段说明"], rows)

    add_heading(doc, "3.2.2 交互扩展表结构", 3)
    for text in [
        "音乐分享表 yinlefenxiang 是系统核心业务表。用户发布作品时，服务端从 Token 中读取用户编号，再从 yonghu 表读取账号和姓名，最终把作品分类、名称、文件路径、封面、歌词、简介、创作背景和用户信息写入 yinlefenxiang 表。歌曲进入公开浏览流程后，首页、列表、歌手聚合和详情页均从该表读取数据。",
        "评论表 discussyinlefenxiang 通过 refid 关联歌曲编号，通过 userid 关联评论用户。评论点赞表 music_comment_like 通过 comment_id 关联评论，通过 user_id 记录点赞用户，并使用 comment_id 与 user_id 的联合唯一约束防止同一用户重复点赞同一评论。评论回复表 music_comment_reply 记录评论、歌曲、回复人和回复内容，使评论区从单层留言扩展为可交流结构。",
        "收藏点赞表 storeup 通过 userid 记录行为用户，通过 refid 记录歌曲编号，通过 tablename 标识关联表，通过 type 区分行为类型。其中 type 为 1 表示收藏，type 为 21 表示点赞。系统在用户点赞或取消点赞后重新统计 type 为 21 的记录数量，并同步改写 yinlefenxiang.thumbsupnum 字段，保证作品详情页和列表页显示的点赞数与行为记录一致。",
        "举报表 jubao 保存作品举报和评论举报的统一审核数据。作品举报直接关联 songid，评论举报同时关联 commentid 和 songid。reporttype 用于区分 song 与 comment，使管理端可以在同一举报页面查看不同来源的举报记录。通知已读表 music_notification_read 不直接保存通知正文，而是保存通知唯一标识；通知内容由服务端从评论、点赞、收藏、回复和举报等表动态聚合生成。",
    ]:
        add_body(doc, text)
    add_figure(doc, "fig_4_2_table_relations_formal.png", "图3.2 核心表关系图")


def add_chapter_4(doc):
    add_heading(doc, "第 4 章 系统开发的相关技术", 1, page_break=True)
    add_heading(doc, "4.1 前端开发技术", 2)
    for text in [
        "前端源代码位于 admin-vue3 目录，采用 Vue3 构建用户界面。Vue3 的组件化和响应式机制适合组织发现页、歌曲卡片、播放器状态、创作者中心标签页、管理端表格和弹窗表单等界面单元。系统将公开访问页面、创作者中心页面和管理端页面分开组织，使不同角色的操作入口更清晰。",
        "Vite 用于前端开发和构建。Vite 在开发阶段具有启动速度快和热更新及时的特点，适合频繁调整页面布局和交互逻辑。Vue Router 用于组织 /discover、/playlists、/artists、/song/:id、/news/:id、/creator 和 /index 等路由，并通过路由守卫限制普通用户访问管理端路径、限制未登录用户进入创作者中心。",
        "Element Plus 主要用于管理端和表单交互。管理端包含大量表格、搜索条件、分页、按钮、弹窗、输入框、日期选择和文件上传组件，使用统一组件库可以提升开发效率并保持界面一致性。Axios 或封装后的 http 工具用于前后端通信，前端在请求受保护接口时自动携带 Token。",
    ]:
        add_body(doc, text)

    add_heading(doc, "4.2 后端开发技术", 2)
    for text in [
        "后端源代码位于 springbooton398-backend-v4 目录，采用 Spring Boot 构建 REST 风格接口。Spring Boot 提供自动配置、控制器映射、请求参数绑定、异常处理、拦截器和文件上传支持，能够快速搭建中小型 Web 系统。项目中控制器按照认证、公开音乐查询、用户音乐互动、通用管理、文件服务和系统统计等职责划分，便于维护。",
        "Token 鉴权由 TokenService 和 AuthorizationInterceptor 共同完成。用户登录成功后，TokenService 生成随机 Token，删除同一用户同一来源表下的旧 Token，并写入 token 表及过期时间。进一步请求进入控制器之前，拦截器读取请求头中的 Token，若接口未标注 IgnoreAuth 且 Token 无效，则返回 401。该方式使公开接口和受保护接口边界明确。",
        "通用管理能力由 ModuleRegistry 与 LegacyCrudService 支撑。ModuleRegistry 限定允许操作的模块和真实数据表，LegacyCrudService 根据表结构动态完成分页、列表、详情、保存、修改、删除、选项查询和提醒统计等操作。对于用户隔离模块，普通用户访问时会自动附加 userid 条件，避免普通用户读取或改写他人数据。",
    ]:
        add_body(doc, text)

    add_heading(doc, "4.3 数据库技术", 2)
    for text in [
        "数据库采用 MySQL。系统数据具有明显关系型特征，用户、作品、评论、收藏、举报和资讯之间关系清晰，适合使用关系型数据库保存。MySQL 对分页查询、条件筛选、聚合统计和事务处理支持较好，也便于使用 Navicat 等工具进行调试和数据查看。",
        "数据访问采用 JdbcTemplate。相比完整 ORM 框架，JdbcTemplate 能够更直接地适配项目既有表结构和字段命名。公开首页聚合、歌曲分页、歌手统计、点赞数量同步、消息通知聚合等场景都需要编写较明确的 SQL，使用 JdbcTemplate 可以直接控制查询字段、连接条件、排序方式和分页参数。",
        "在数据库扩展方面，服务端通过 create table if not exists 和 information_schema.columns 检查方式补齐交互明细表和举报扩展字段。这种处理能够兼容已有 SQL 脚本，同时保证新增互动功能在运行时具备必要的数据结构。",
    ]:
        add_body(doc, text)

    add_heading(doc, "4.4 开发框架", 2)
    for text in [
        "系统开发框架由 Vue3、Vite、Vue Router、Element Plus、Axios、Spring Boot、JdbcTemplate 和 MySQL 共同组成。前端负责路由、组件、状态和交互，后端负责接口、鉴权、文件上传和数据处理，数据库负责保存用户、作品、评论、收藏、举报和资讯等结构化数据。该组合既保留了前端页面开发效率，也保证了服务端接口和数据库访问的可控性。",
        "文件上传是原创歌曲分享平台的重要基础能力。系统通过 MultipartFile 接收上传文件，允许常见图片格式、音频格式、视频格式、歌词文本格式和常见文档格式。上传文件保存前，服务端生成时间戳与 UUID 组合文件名，降低文件重名风险；同时通过 Path 规范化校验目标路径，避免非法文件名导致目录越界。",
        "对于 FLAC 文件，服务端会尝试解析内嵌图片块。如果音频文件包含封面图且图片格式可识别，系统会额外保存封面文件并返回封面文件名。若解析失败，服务端仍保持音频上传成功，避免因为封面元数据异常影响作品发布流程。",
        "安全控制方面，系统首先通过 Token 鉴权保护写操作和个人数据；其次通过上传白名单限制文件类型；再次通过服务端读取当前用户身份而不是完全信任前端传入的用户编号，避免用户伪造作品发布者或操作他人作品。对于评论删除和个人作品修改删除，服务端均会校验当前用户是否为数据拥有者。",
    ]:
        add_body(doc, text)


def add_chapter_5(doc):
    add_heading(doc, "第 5 章 系统界面展示和部分代码", 1, page_break=True)
    add_heading(doc, "5.1 用户首页", 2)
    for text in [
        "前台公开界面面向游客和普通用户，主要包括发现页、歌单页、歌手页、歌曲详情页和资讯详情页。发现页通过 /api/public/home 获取轮播、热门歌曲、分类、资讯和歌手信息，并通过 /api/public/songs 获取分页列表。页面支持关键词搜索、分类筛选、区域筛选和排序切换，使用户可以从不同维度查找原创歌曲。",
        "歌单页根据歌曲分类和作品数据生成不同主题的歌曲集合，支持播放全部和随机播放。歌手页根据发布者姓名聚合作品数量、代表封面和热门作品，使用户可以按创作者维度浏览歌曲。资讯详情页读取 news 表中的标题、简介、图片和正文，为平台公告、创作指南或音乐资讯展示提供入口。",
    ]:
        add_body(doc, text)
    add_figure(doc, "fig_5_1_front_structure.png", "图5.1 前端页面结构图")
    add_figure(doc, "fig_5_1_home.png", "图5.2 首页发现页界面")

    add_heading(doc, "5.1.1 歌曲详情与播放互动界面", 3)
    for text in [
        "歌曲详情页是用户停留时间较长的页面。页面展示歌曲封面、歌曲名称、分类、歌手、发布时间、点击量、点赞数、歌词和创作说明，并提供收藏、点赞、举报和评论入口。用户进入详情页时，服务端会增加 clicknum 并改写 clicktime，使点击量能够作为热门排序依据。",
        "播放相关状态由前端播放器状态管理逻辑维护。用户从发现页、歌单页、歌手页或详情页点击播放时，系统将当前歌曲同步到播放队列，并保持底部播放栏状态。歌词展示支持直接文本和歌词文件路径两种来源，前端会尝试读取歌词文件并识别时间标签；若歌词包含时间信息，页面可以根据播放进度高亮当前歌词。",
        "评论区支持发表评论、评论点赞、评论回复、评论删除和评论举报。评论列表接口会返回评论点赞数量、当前用户是否点赞、回复列表和当前用户是否可删除等信息。该设计使歌曲详情页不仅是作品展示页面，也是用户围绕作品交流和反馈的主要空间。",
    ]:
        add_body(doc, text)
    add_figure(doc, "fig_5_3_1_detail.png", "图5.3 歌曲详情页界面")

    add_heading(doc, "5.2 管理员模块", 2)
    for text in [
        "管理端面向管理员，主要包括首页统计、用户管理、音乐分类管理、音乐分享管理、评论管理、收藏管理、举报管理、资讯管理和配置管理。管理端首页通过 /api/system/dashboard 汇总用户数、作品数、分类数、资讯数、举报数、待处理举报数、评论数、收藏数、点赞数和播放量，并展示趋势、分类分布、热门作品、最新评论、待处理举报和创作者排行。",
        "用户管理维护普通用户账号、姓名、头像、性别、年龄和联系电话等信息，是作品发布、评论显示和举报追踪的基础。音乐分类管理维护作品分类名称，直接影响首页筛选和作品发布下拉选择。音乐分享管理维护平台所有歌曲作品，管理员可以查看作品标题、分类、封面、发布用户、点击量和点赞量等内容。",
        "举报管理是平台治理的核心页面。管理员可以查看被举报对象、举报原因、详细说明、举报类型、举报时间和审核状态，并填写审核状态与审核回复。系统通过 reporttype 区分作品举报和评论举报，使同一页面能够处理不同来源的举报数据。资讯管理维护首页和资讯详情页内容，配置管理维护轮播等展示资源。",
    ]:
        add_body(doc, text)
    add_figure(doc, "fig_5_6_management_formal.png", "图5.4 管理端用户管理界面")
    add_figure(doc, "fig_5_7_management_formal.png", "图5.5 管理端音乐分类管理界面")
    add_figure(doc, "fig_5_8_management_formal.png", "图5.6 管理端音乐资讯管理界面")
    add_figure(doc, "fig_5_9_management_formal.png", "图5.7 管理端举报管理界面")

    add_heading(doc, "5.3 创作者模块", 2)
    for text in [
        "创作者中心是普通用户登录后的个人业务入口。页面采用标签页组织我的收藏、我的作品、我的举报、个人资料和消息通知等内容。我的收藏列表来自 /api/user/music/favorites/songs，我的作品列表来自 /api/user/music/my-songs，我的举报列表来自 /api/user/music/my-reports，消息通知来自 /api/user/music/notifications。",
        "作品发布功能由文件上传和表单提交共同完成。用户先上传封面、歌曲和歌词文件，前端获取返回文件名后，再提交音乐分类、音乐名称、区域、发布时间、简介和创作背景。服务端创建作品时从 Token 对应用户中读取发布者信息，避免用户在前端伪造作者账号。作品发布后会立即进入公开列表和个人作品列表。",
        "消息通知模块聚合他人对当前用户作品或评论产生的行为，包括歌曲评论、歌曲点赞、歌曲收藏、评论点赞、评论回复、作品举报和评论举报。通知内容并不单独冗余保存，而是由服务端根据相关表动态查询生成，已读状态保存在 music_notification_read 表中。",
    ]:
        add_body(doc, text)
    add_figure(doc, "fig_5_3_2_creator.png", "图5.8 创作者中心界面")
    add_figure(doc, "fig_5_5_publish_mock.png", "图5.9 作品发布界面")

    add_heading(doc, "5.4 部分代码", 2)
    add_body(doc, "系统关键代码主要集中在鉴权拦截、公开歌曲查询、用户互动和文件上传四个方面。下面选取核心代码片段进行说明。")
    add_code_block(doc, "代码5.1 Token 鉴权拦截核心逻辑", """
String token = request.getHeader(LOGIN_TOKEN_KEY);
AuthUser authUser = token == null ? null : tokenService.getByToken(token);
if (authUser != null) {
    request.setAttribute(RequestAuthHolder.REQUEST_USER_KEY, authUser);
}
if (handlerMethod.getMethodAnnotation(IgnoreAuth.class) != null) {
    return true;
}
if (authUser != null) {
    return true;
}
response.getWriter().write("{\\"code\\":401,\\"msg\\":\\"请先登录\\"}");
return false;
""")
    add_body(doc, "代码5.1 表明，系统先从请求头读取 Token，并通过 TokenService 查询 token 表。若接口标注 IgnoreAuth，则允许公开访问；若接口需要登录但 Token 无效，则统一返回 401。该处理避免在每个控制器方法中重复编写登录校验逻辑。")

    add_code_block(doc, "代码5.2 歌曲分页查询条件构造逻辑", """
if (hasText(keyword)) {
    where.append("and (yinlemingcheng like ? or jianjie like ? "
        + "or yonghuxingming like ? or yonghuzhanghao like ?)");
}
if (hasText(category)) {
    where.append(" and yinlefenlei = ? ");
}
if (hasText(area)) {
    where.append(" and quyu = ? ");
}
""")
    add_body(doc, "代码5.2 对应公开歌曲列表接口。系统根据关键词、分类和区域动态拼接查询条件，并结合 sort 参数切换热门、推荐和最新排序，使一个分页接口能够支撑首页列表、分类浏览和搜索结果等多种前端场景。")

    add_code_block(doc, "代码5.3 歌曲点赞状态切换逻辑", """
if (likedRows.isEmpty()) {
    jdbcTemplate.update("insert into storeup(userid, refid, tablename, name, picture, type, addtime) "
        + "values(?, ?, ?, ?, ?, ?, now())", user.userId(), id, SONG_TABLE, name, picture, LIKE_TYPE);
    liked = true;
} else {
    jdbcTemplate.update("delete from storeup where userid = ? and refid = ? and tablename = ? and type = ?",
        user.userId(), id, SONG_TABLE, LIKE_TYPE);
    liked = false;
}
long likeCount = syncLikeCount(id);
""")
    add_body(doc, "代码5.3 体现了状态切换思想。用户点赞时，服务端先检查 storeup 表中是否已有点赞记录；若没有则插入，若已有则删除。随后系统重新统计点赞记录并同步到音乐分享表，保证页面展示数量和行为明细一致。")

    add_code_block(doc, "代码5.4 文件上传白名单与路径校验逻辑", """
String extension = normalizeExtension(StringUtils.getFilenameExtension(originalFilename));
if (!ALLOWED_EXTENSIONS.contains(extension)) {
    return R.error(400, "不支持的文件类型");
}
Path dest = uploadPath.resolve(fileName).normalize();
if (!dest.startsWith(uploadPath)) {
    return R.error(400, "非法文件名");
}
file.transferTo(dest);
""")
    add_body(doc, "代码5.4 表明，文件上传并不是简单保存文件。系统先校验扩展名是否在白名单内，再规范化目标路径并确认最终路径仍位于上传目录下，最后才写入文件。该处理能够降低非法文件类型和路径越界带来的风险。")

    add_heading(doc, "5.4.1 系统测试与结果分析", 3)
    test_rows = [
        ("注册登录测试", "普通用户注册、普通用户登录、管理员登录、退出后访问受保护页面", "账号可正常创建；登录成功生成 Token；退出或 Token 无效时受保护接口返回未登录提示", "通过"),
        ("首页浏览测试", "访问发现页、切换分类、输入关键词、切换排序、点击分页", "轮播、热门歌曲、分类、资讯和歌手信息正常展示，列表随筛选条件变化", "通过"),
        ("歌曲详情测试", "点击歌曲卡片进入详情页，查看歌词、点击播放、查看评论", "详情数据展示完整，点击量增加，播放器状态和歌词展示正常", "通过"),
        ("收藏点赞测试", "登录用户收藏、取消收藏、点赞、取消点赞", "storeup 表记录增删正确，点赞数同步变化", "通过"),
        ("评论回复测试", "发表评论、点赞评论、回复评论、删除本人评论", "评论列表刷新正常，点赞数和回复列表正确，非本人评论不可删除", "通过"),
        ("举报测试", "举报歌曲、举报评论、管理员审核举报", "jubao 表生成对应记录，管理端可查看并填写审核状态与回复", "通过"),
        ("作品发布测试", "上传封面、音频、歌词并提交作品信息", "文件保存成功，yinlefenxiang 表新增作品，首页与个人作品列表可查询", "通过"),
        ("管理端测试", "用户、分类、作品、评论、举报、资讯、配置的分页查询和维护", "通用 CRUD 接口可支撑管理端列表、添加、修改和删除", "通过"),
        ("文件上传测试", "上传允许格式文件和不允许格式文件", "允许格式返回文件名，不允许格式返回错误提示", "通过"),
    ]
    add_table(doc, "表5.1 系统测试结果表", ["测试项", "测试内容", "预期结果", "测试结论"], test_rows, weights=(1.6, 3.1, 3.6, 1.0))
    for text in [
        "测试结果表明，系统能够完成原创歌曲分享平台的主要业务流程。游客可以浏览公开歌曲和资讯，普通用户可以完成注册登录、收藏点赞、评论回复、举报反馈和作品发布，管理员可以完成数据维护、统计查看和举报审核。系统在未登录访问、非法表单提交和文件上传类型控制方面具备基本防护能力。",
        "系统仍存在进一步完善空间。例如，作品发布后目前直接进入公开列表，可继续增加发布前审核流程；推荐排序主要依据点击量、点赞量和发布时间，可进一步结合用户收藏、播放和评论行为形成个性化推荐；权限控制主要区分游客、普通用户和管理员，可进一步细化管理端角色和菜单权限；测试方式以功能验证为主，可继续增加自动化接口测试和端到端测试。",
    ]:
        add_body(doc, text)


def add_back_matter(doc):
    add_heading(doc, "结    论", 1, page_break=True)
    for text in [
        "本文围绕原创歌曲分享平台完成了系统设计、数据库设计、相关技术说明以及界面和关键代码展示。系统采用 Vue3 与 Spring Boot 构建前端与服务端分离架构，使用 MySQL 保存核心业务数据，通过 Token 鉴权控制访问边界，并通过文件上传能力支撑封面、音频和歌词等资源管理。",
        "从功能实现效果看，系统已经覆盖原创歌曲分享平台的基础业务闭环。游客能够完成首页浏览、歌曲筛选、歌手查看、歌单浏览和歌曲详情访问；普通用户能够完成注册登录、作品发布、收藏点赞、评论回复、举报反馈、个人作品管理和消息通知查看；管理员能够完成用户、分类、作品、评论、举报、资讯、配置和首页统计等维护工作。",
        "从数据库设计看，系统以音乐分享表为中心，连接用户、分类、评论、收藏点赞和举报等表，同时通过资讯表和配置表丰富首页展示，通过交互明细表完善评论点赞、评论回复、评论举报和通知已读功能。整体表结构能够支撑当前系统运行，也为后续增加审核、推荐、权限细化和统计分析留下扩展空间。",
        "总体而言，该系统结构清晰、功能完整，能够较好体现前端与服务端分离 Web 系统在原创内容平台场景中的应用价值。后续可从作品审核、个性化推荐、移动端适配、自动化测试和更细粒度权限控制等方面继续优化。",
    ]:
        add_body(doc, text)

    add_heading(doc, "参考文献", 1, page_break=True)
    refs = [
        "[1] Spring Team. Spring Boot Reference Documentation[EB/OL]. https://docs.spring.io/spring-boot/.",
        "[2] Vue.js Team. Vue.js Documentation[EB/OL]. https://vuejs.org/.",
        "[3] Vite Team. Vite Guide[EB/OL]. https://vitejs.dev/.",
        "[4] Oracle. MySQL 8.0 Reference Manual[EB/OL]. https://dev.mysql.com/doc/refman/8.0/en/.",
        "[5] Element Plus Team. Element Plus Documentation[EB/OL]. https://element-plus.org/.",
        "[6] Oracle. Java Platform, Standard Edition Documentation[EB/OL]. https://docs.oracle.com/en/java/.",
        "[7] Craig Walls. Spring in Action[M]. 6th ed. Manning Publications, 2022.",
        "[8] Ian Sommerville. Software Engineering[M]. 10th ed. Pearson, 2016.",
        "[9] 王珊, 萨师煊. 数据库系统概论[M]. 北京: 高等教育出版社, 2014.",
        "[10] 张海藩, 牟永敏. 软件工程导论[M]. 北京: 清华大学出版社, 2013.",
        "[11] 黑马程序员. Java Web程序设计任务教程[M]. 北京: 人民邮电出版社, 2021.",
        "[12] 阮一峰. ECMAScript 6 入门[M]. 北京: 电子工业出版社, 2017.",
        "[13] 李刚. 轻量级 Java EE 企业应用实战[M]. 北京: 电子工业出版社, 2018.",
        "[14] W3C. HTML Living Standard[EB/OL]. https://html.spec.whatwg.org/.",
    ]
    for ref in refs:
        paragraph = doc.add_paragraph()
        format_body_paragraph(paragraph, indent=False, align=WD_ALIGN_PARAGRAPH.LEFT)
        run = paragraph.add_run(ref)
        set_run_font(run, size=12)

    add_heading(doc, "致    谢", 1, page_break=True)
    for text in [
        "在本课题实现和论文撰写过程中，指导教师在选题确定、系统设计、功能实现和论文结构调整等方面给予了耐心指导，使本人能够逐步完成从需求分析、系统开发到论文整理的全过程。在此向指导教师表示诚挚感谢。",
        "同时，感谢同学和朋友在项目调试、功能讨论和资料整理过程中给予的帮助。通过本次项目实践，本人对前端与服务端分离开发、数据库设计、接口联调和平台型系统实现有了更深入的理解。",
        "最终，感谢家人在学习和论文写作期间给予的理解与支持。",
    ]:
        add_body(doc, text)
    add_body(doc, "学生签名：")
    add_body(doc, "日    期：       年   月   日")


def main():
    if not SOURCE_DOCX.exists():
        raise FileNotFoundError(SOURCE_DOCX)
    if not BACKUP_DOCX.exists():
        shutil.copy2(SOURCE_DOCX, BACKUP_DOCX)

    doc = Document(SOURCE_DOCX)
    keep_front_matter(doc)
    add_toc(doc)
    add_chapter_1(doc)
    add_chapter_2(doc)
    add_chapter_3(doc)
    add_chapter_4(doc)
    add_chapter_5(doc)
    add_back_matter(doc)

    doc.save(TMP_DOCX)
    TMP_DOCX.replace(DOCX)
    print(f"saved: {DOCX}")
    print(f"backup: {BACKUP_DOCX}")


if __name__ == "__main__":
    main()
