from __future__ import annotations

from pathlib import Path
from typing import Iterable

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(r"E:\javaCode\springbooton398")
TEMPLATE = ROOT / "template1_work.docx"
WORK_OUTPUT = ROOT / "thesis_work.docx"
FINAL_OUTPUT = ROOT / "原创歌曲分享平台.docx"
FALLBACK_OUTPUT = ROOT / "原创歌曲分享平台-扩写优化版.docx"
ASSET_DIR = ROOT / "thesis_assets"

FULL_TITLE = "基于Spring Boot与Vue的原创歌曲分享平台的设计与实现"
SHORT_TITLE = "基于Spring Boot与Vue的原创歌曲分享平台"
GRAD_YEAR = "2026届"
KEYWORDS_ZH = "Spring Boot；Vue3；原创歌曲分享平台；音乐交互；前后端分离"
KEYWORDS_EN = "Spring Boot; Vue 3; original music sharing platform; music interaction; front-end and back-end separation"


FONT_MAP = {
    "normal": ("宋体", "Times New Roman", 12, False),
    "h1": ("黑体", "Times New Roman", 16, True),
    "h2": ("黑体", "Times New Roman", 14, True),
    "h3": ("黑体", "Times New Roman", 13, True),
    "caption": ("黑体", "Arial", 10, False),
    "table_caption": ("仿宋_GB2312", "仿宋_GB2312", 16, False),
    "code": ("Consolas", "Consolas", 10.5, False),
}


def ensure_assets_dir() -> None:
    ASSET_DIR.mkdir(exist_ok=True)


def pick_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = []
    if bold:
        candidates.extend(
            [
                r"C:\Windows\Fonts\msyhbd.ttc",
                r"C:\Windows\Fonts\simhei.ttf",
            ]
        )
    candidates.extend(
        [
            r"C:\Windows\Fonts\msyh.ttc",
            r"C:\Windows\Fonts\simsun.ttc",
            r"C:\Windows\Fonts\simhei.ttf",
        ]
    )
    for candidate in candidates:
        path = Path(candidate)
        if path.exists():
            return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default()


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font, max_width: int) -> list[str]:
    if not text:
        return [""]
    lines: list[str] = []
    current = ""
    for ch in text:
        test = current + ch
        width = draw.textbbox((0, 0), test, font=font)[2]
        if width <= max_width or not current:
            current = test
        else:
            lines.append(current)
            current = ch
    if current:
        lines.append(current)
    return lines


def draw_round_box(draw, box, title: str, lines: Iterable[str], fill: str, outline: str = "#8bb6d9") -> None:
    draw.rounded_rectangle(box, radius=24, fill=fill, outline=outline, width=3)
    x1, y1, _, _ = box
    title_font = pick_font(34, bold=True)
    body_font = pick_font(22)
    draw.text((x1 + 24, y1 + 20), title, font=title_font, fill="#17384d")
    y = y1 + 74
    for line in lines:
        draw.text((x1 + 24, y), f"• {line}", font=body_font, fill="#2b5167")
        y += 38


def draw_arrow(draw, start, end, fill="#5aa7de", width=8) -> None:
    draw.line([start, end], fill=fill, width=width)
    ex, ey = end
    draw.polygon([(ex, ey), (ex - 18, ey - 10), (ex - 18, ey + 10)], fill=fill)


def save_image(image: Image.Image, name: str) -> Path:
    path = ASSET_DIR / name
    image.save(path)
    return path


def create_function_diagram() -> Path:
    img = Image.new("RGB", (1400, 900), "#f6fbff")
    draw = ImageDraw.Draw(img)
    draw.text((42, 28), "原创歌曲分享平台总体功能结构图", font=pick_font(42, True), fill="#14364a")

    draw_round_box(
        draw,
        (520, 120, 900, 250),
        "系统核心",
        ["公开浏览", "歌曲互动", "创作者中心", "后台管理"],
        "#d9eefb",
    )
    draw_round_box(
        draw,
        (70, 360, 420, 590),
        "游客端",
        ["发现页浏览", "分类筛选", "热门排序", "查看资讯与歌曲详情"],
        "#ffffff",
    )
    draw_round_box(
        draw,
        (525, 330, 885, 650),
        "普通用户端",
        ["注册登录", "收藏/点赞/评论/举报", "发布作品", "维护个人资料与作品"],
        "#ffffff",
    )
    draw_round_box(
        draw,
        (980, 360, 1325, 610),
        "管理员端",
        ["用户管理", "音乐分类管理", "音乐资讯管理", "举报审核与轮播配置"],
        "#ffffff",
    )
    draw_arrow(draw, (710, 250), (245, 360))
    draw_arrow(draw, (710, 250), (705, 330))
    draw_arrow(draw, (710, 250), (1145, 360))
    return save_image(img, "fig_2_1_function.png")


def create_architecture_diagram() -> Path:
    img = Image.new("RGB", (1400, 920), "#f7fbff")
    draw = ImageDraw.Draw(img)
    draw.text((40, 24), "系统技术架构图", font=pick_font(42, True), fill="#14364a")

    draw_round_box(
        draw,
        (90, 120, 1320, 250),
        "表示层",
        ["Vue3 + Vite + Vue Router + Element Plus", "发现页、详情页、创作者中心、后台页面", "Axios 统一发起接口请求"],
        "#dff1ff",
    )
    draw_round_box(
        draw,
        (90, 340, 1320, 500),
        "业务层",
        ["Spring Boot 4 控制器", "登录注册、公共查询、互动操作、后台 CRUD", "Token 鉴权与上传下载"],
        "#ffffff",
    )
    draw_round_box(
        draw,
        (90, 590, 1320, 760),
        "数据层",
        ["JdbcTemplate + MySQL", "用户、音乐、评论、收藏、举报、资讯、配置等数据表", "文件上传目录保存作品与封面资源"],
        "#dff1ff",
    )
    draw.text((220, 800), "浏览器请求经由前端路由进入页面，再调用后端 REST 接口处理业务，并由 MySQL 完成持久化存储。", font=pick_font(28), fill="#30566f")
    draw_arrow(draw, (705, 250), (705, 340))
    draw_arrow(draw, (705, 500), (705, 590))
    return save_image(img, "fig_2_2_architecture.png")


def create_data_flow_diagram() -> Path:
    img = Image.new("RGB", (1400, 860), "#f9fcff")
    draw = ImageDraw.Draw(img)
    draw.text((40, 24), "主要业务数据流程图", font=pick_font(42, True), fill="#14364a")

    draw_round_box(draw, (70, 220, 360, 430), "前端用户行为", ["浏览歌曲", "发布作品", "评论点赞", "举报内容"], "#e8f4fd")
    draw_round_box(draw, (530, 170, 860, 480), "后端处理逻辑", ["公共查询接口", "互动接口与权限校验", "作品保存与上传处理", "审核状态维护"], "#ffffff")
    draw_round_box(draw, (1020, 220, 1320, 510), "数据库存储", ["yinlefenxiang", "discussyinlefenxiang", "storeup", "jubao / news / config"], "#e8f4fd")

    draw_arrow(draw, (360, 320), (530, 320))
    draw_arrow(draw, (860, 320), (1020, 320))
    draw_arrow(draw, (1020, 400), (860, 400))
    draw_arrow(draw, (530, 400), (360, 400))
    draw.text((358, 110), "系统围绕歌曲对象完成查询、互动、持久化与后台治理等核心数据流转。", font=pick_font(28), fill="#2f536a")
    return save_image(img, "fig_3_1_dataflow.png")


def create_mockup(name: str, title: str, subtitle: str, left_blocks: list[str], right_blocks: list[str], footer: str) -> Path:
    img = Image.new("RGB", (1400, 860), "#eef5f8")
    draw = ImageDraw.Draw(img)
    header_font = pick_font(36, True)
    body_font = pick_font(24)
    small_font = pick_font(20)

    draw.rounded_rectangle((28, 24, 1372, 836), radius=28, fill="#ffffff", outline="#d7e6ee", width=3)
    draw.rounded_rectangle((28, 24, 1372, 120), radius=28, fill="#dff1ff", outline="#d7e6ee", width=3)
    draw.text((60, 50), title, font=header_font, fill="#18384e")
    draw.text((60, 90), subtitle, font=small_font, fill="#4e7088")

    draw.rounded_rectangle((60, 160, 260, 780), radius=20, fill="#d9e7ee", outline="#c9d8df")
    draw.text((92, 190), "菜单", font=pick_font(28, True), fill="#203d52")
    nav_y = 245
    for label in left_blocks:
        draw.rounded_rectangle((82, nav_y, 238, nav_y + 54), radius=16, fill="#f7fbfd", outline="#c6d8e3")
        draw.text((102, nav_y + 14), label, font=body_font, fill="#2e556e")
        nav_y += 72

    draw.rounded_rectangle((300, 160, 1335, 260), radius=20, fill="#f4fafc", outline="#d3e3ec")
    draw.rounded_rectangle((330, 193, 720, 227), radius=17, fill="#ffffff", outline="#cfe0ea")
    draw.text((352, 198), "搜索 / 筛选 / 关键字", font=small_font, fill="#7a94a6")
    draw.rounded_rectangle((1140, 190, 1290, 232), radius=18, fill="#5aa7de", outline="#5aa7de")
    draw.text((1182, 200), "操作", font=body_font, fill="#ffffff")

    card_y = 292
    for idx, label in enumerate(right_blocks, start=1):
        top = card_y + (idx - 1) * 112
        draw.rounded_rectangle((320, top, 1310, top + 88), radius=18, fill="#ffffff", outline="#d4e4ed")
        draw.rounded_rectangle((340, top + 14, 418, top + 74), radius=16, fill="#dff1ff", outline="#c9ddea")
        draw.text((365, top + 28), f"{idx:02d}", font=pick_font(24, True), fill="#2f86d1")
        draw.text((445, top + 20), label, font=body_font, fill="#244254")
        draw.text((445, top + 52), "依据当前项目代码绘制的页面示意内容", font=small_font, fill="#7a94a6")
        draw.rounded_rectangle((1180, top + 22, 1278, top + 62), radius=16, fill="#eef6fb", outline="#cfdee8")
        draw.text((1210, top + 31), "查看", font=small_font, fill="#35556b")

    draw.text((60, 800), footer, font=small_font, fill="#60798b")
    return save_image(img, name)


def generate_assets() -> dict[str, Path]:
    ensure_assets_dir()
    return {
        "fig_2_1": create_function_diagram(),
        "fig_2_2": create_architecture_diagram(),
        "fig_3_1": create_data_flow_diagram(),
        "fig_5_1": create_mockup(
            "fig_5_1_home.png",
            "平台首页界面示意图",
            "轮播推荐、热门歌曲、分类筛选、资讯区域和入驻歌手区域",
            ["发现页", "歌曲详情", "资讯详情", "创作者中心"],
            ["轮播推荐展示", "热门歌曲列表", "音乐资讯区域", "入驻歌手区域"],
            "该界面主要对应平台公开访问首页的页面结构。",
        ),
        "fig_5_2_1": create_mockup(
            "fig_5_2_1_admin_user.png",
            "后台用户管理界面",
            "管理员可对前台用户信息进行查看、检索、修改和删除",
            ["用户管理", "音乐分类", "音乐资讯", "举报管理"],
            ["用户账号信息", "姓名与联系方式", "资料编辑操作", "删除与查看操作"],
            "该界面对应管理员用户管理列表页。",
        ),
        "fig_5_2_2": create_mockup(
            "fig_5_2_2_admin_category.png",
            "后台音乐分类管理界面",
            "管理员维护平台音乐分类，为前台筛选和作品归类提供基础数据",
            ["用户管理", "音乐分类", "音乐分享", "系统配置"],
            ["分类名称列表", "新增分类", "修改分类", "删除分类"],
            "该界面对应音乐分类管理模块。",
        ),
        "fig_5_2_3": create_mockup(
            "fig_5_2_3_admin_news.png",
            "后台音乐资讯管理界面",
            "管理员维护标题、简介、图片与正文内容",
            ["音乐资讯", "轮播图", "举报管理", "音乐分享"],
            ["资讯标题与简介", "封面图片展示", "内容编辑", "新增删除操作"],
            "该界面对应音乐资讯维护模块。",
        ),
        "fig_5_3_1": create_mockup(
            "fig_5_3_1_detail.png",
            "歌曲详情与互动界面",
            "包含唱片式播放区、歌词区、评论区和举报区",
            ["播放", "收藏", "点赞", "评论", "举报"],
            ["歌曲封面与基本信息", "歌词滚动显示", "评论列表加载", "举报信息提交"],
            "该界面用于展示单曲详情和用户互动能力。",
        ),
        "fig_5_3_2": create_mockup(
            "fig_5_3_2_creator.png",
            "创作者中心界面",
            "统一管理我的喜欢、我的作品、我的举报和个人资料",
            ["我的喜欢", "我的作品", "我的举报", "个人资料"],
            ["收藏歌曲表格", "作品发布与编辑", "举报记录查看", "资料维护与头像上传"],
            "该界面是普通用户进入内容创作和资料管理的主要入口。",
        ),
    }


def ensure_rfonts(run, east: str, ascii_font: str) -> None:
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    rfonts.set(qn("w:eastAsia"), east)
    rfonts.set(qn("w:ascii"), ascii_font)
    rfonts.set(qn("w:hAnsi"), ascii_font)


def apply_run_style(run, role: str) -> None:
    east, ascii_font, size, bold = FONT_MAP[role]
    run.font.name = ascii_font
    run.font.size = Pt(size)
    run.bold = bold
    ensure_rfonts(run, east, ascii_font)


def clear_text(paragraph) -> None:
    p = paragraph._p
    for child in list(p):
        if child.tag != qn("w:pPr"):
            p.remove(child)


def set_paragraph_text(paragraph, text: str, role: str = "normal") -> None:
    clear_text(paragraph)
    run = paragraph.add_run(text)
    apply_run_style(run, role)


def set_keyword_paragraph(paragraph, label: str, content: str) -> None:
    clear_text(paragraph)
    run1 = paragraph.add_run(label)
    apply_run_style(run1, "normal")
    ensure_rfonts(run1, "黑体", "黑体")
    run1.font.name = "黑体"
    run2 = paragraph.add_run(content)
    apply_run_style(run2, "normal")


def remove_from_first_heading(doc: Document) -> None:
    body = doc._body._body
    start_elem = None
    for p in doc.paragraphs:
        if p.style and p.style.name == "Heading 1" and p.text.strip() == "第1章 绪论":
            start_elem = p._element
            break
    if start_elem is None:
        return

    removing = False
    for child in list(body):
        if child == start_elem:
            removing = True
        if removing:
            body.remove(child)


def append_paragraph(doc: Document, text: str = "", style: str = "Normal", align=None, role: str = "normal"):
    p = doc.add_paragraph(style=style)
    if text:
        run = p.add_run(text)
        apply_run_style(run, role)
    if align is not None:
        p.alignment = align
    return p


def append_code_paragraph(doc: Document, text: str):
    return append_paragraph(doc, text, style="Normal", role="code")


def set_cell_text(cell, text: str, bold: bool = False) -> None:
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    apply_run_style(run, "normal")
    run.bold = bold


def add_picture_with_caption(doc: Document, image_path: Path, caption: str, width_cm: float = 14.8) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(image_path), width=Cm(width_cm))
    append_paragraph(doc, caption, style="Caption", align=WD_ALIGN_PARAGRAPH.CENTER, role="caption")


def add_table_caption(doc: Document, text: str) -> None:
    append_paragraph(doc, text, style="Body Text Indent", align=WD_ALIGN_PARAGRAPH.CENTER, role="table_caption")


def add_db_table(doc: Document, title: str, rows: list[tuple[str, str, str]]) -> None:
    add_table_caption(doc, title)
    table = doc.add_table(rows=len(rows) + 1, cols=3)
    headers = ["字段名称", "数据类型", "说明"]
    for idx, header in enumerate(headers):
        set_cell_text(table.cell(0, idx), header, bold=True)
    for r_idx, row in enumerate(rows, start=1):
        for c_idx, value in enumerate(row):
            set_cell_text(table.cell(r_idx, c_idx), value)
    append_paragraph(doc, "")


def add_code_block(doc: Document, title: str, code: str) -> None:
    append_paragraph(doc, title)
    for line in code.strip("\n").splitlines():
        append_code_paragraph(doc, line.rstrip())


def add_reference(doc: Document, index: int, text: str) -> None:
    append_paragraph(doc, f"[{index}] {text}")


def set_update_fields(doc: Document) -> None:
    settings = doc.settings.element
    update = settings.find(qn("w:updateFields"))
    if update is None:
        update = OxmlElement("w:updateFields")
        settings.append(update)
    update.set(qn("w:val"), "true")


def update_toc_preview(doc: Document) -> None:
    toc_entries = [
        ("toc 1", "第1章 绪论\t1"),
        ("toc 2", "1.1 研究背景和价值\t1"),
        ("toc 3", "1.1.1 研究背景\t1"),
        ("toc 3", "1.1.2 研究价值\t2"),
        ("toc 2", "1.2 研究现状\t2"),
        ("toc 2", "1.3 研究内容\t3"),
        ("toc 1", "第2章 系统设计\t4"),
        ("toc 2", "2.1 系统功能设计\t4"),
        ("toc 2", "2.2 前端\t5"),
        ("toc 3", "2.2.1 用户界面\t5"),
        ("toc 3", "2.2.2 交互逻辑\t5"),
        ("toc 2", "2.3 后端\t6"),
        ("toc 2", "2.4 数据交互\t7"),
        ("toc 1", "第3章 数据库设计\t8"),
        ("toc 2", "3.1 数据库\t8"),
        ("toc 2", "3.2 数据结构\t8"),
        ("toc 3", "3.2.1 用户角色表\t9"),
        ("toc 3", "3.2.2 用户信息表\t9"),
        ("toc 3", "3.2.3 音乐分类表\t10"),
        ("toc 3", "3.2.4 音乐分享表\t10"),
        ("toc 3", "3.2.5 互动业务表\t11"),
        ("toc 1", "第4章 系统开发的相关技术\t12"),
        ("toc 2", "4.1 前端开发技术\t12"),
        ("toc 2", "4.2 后端开发技术\t13"),
        ("toc 2", "4.3 数据库技术\t13"),
        ("toc 2", "4.4 开发框架\t14"),
        ("toc 1", "第5章 系统界面展示和部分代码\t15"),
        ("toc 2", "5.1 用户首页\t15"),
        ("toc 2", "5.2 管理员模块\t16"),
        ("toc 3", "5.2.1 用户管理\t16"),
        ("toc 3", "5.2.2 音乐分类管理\t17"),
        ("toc 3", "5.2.3 音乐资讯管理\t18"),
        ("toc 2", "5.3 用户模块\t19"),
        ("toc 3", "5.3.1 歌曲详情与互动\t19"),
        ("toc 3", "5.3.2 创作者中心\t20"),
        ("toc 2", "5.4 关键代码说明\t21"),
        ("toc 1", "结    论\t22"),
        ("toc 1", "参考文献\t23"),
        ("toc 1", "致    谢\t24"),
    ]
    start = 31
    end = 72
    for offset, (style, text) in enumerate(toc_entries):
        para = doc.paragraphs[start + offset]
        para.style = doc.styles[style]
        set_paragraph_text(para, text)
    for idx in range(start + len(toc_entries), end + 1):
        set_paragraph_text(doc.paragraphs[idx], "")


def sync_cover_years(doc: Document) -> None:
    for idx in (2, 5, 10):
        if idx - 1 < len(doc.paragraphs):
            set_paragraph_text(doc.paragraphs[idx - 1], GRAD_YEAR, "normal")


def update_cover_and_frontmatter(doc: Document) -> None:
    sync_cover_years(doc)
    for table in doc.tables[:2]:
        for row in table.rows:
            for cell in row.cells:
                if "基于springboot的校园信息系统" in cell.text:
                    cell.text = cell.text.replace("基于springboot的校园信息系统", SHORT_TITLE)

    set_paragraph_text(doc.paragraphs[14], f"本人郑重声明：所呈交的毕业论文（设计），题目《{FULL_TITLE}》是本人在指导教师的指导下，进行研究工作所取得的成果。对本文研究作出重要贡献的个人和集体，均已在文中以明确方式注明。除此之外，本论文（设计）不包含任何其他个人或集体已经发表或撰写过的研究成果。本人完全意识到本声明所承担的责任。")

    set_paragraph_text(doc.paragraphs[18], "摘    要", "h1")
    set_paragraph_text(doc.paragraphs[19], "随着数字音乐创作与网络传播方式的不断普及，原创音乐作品的发布与传播模式已由单纯的文件上传逐步演变为集内容展示、用户互动与平台治理于一体的综合服务模式。对于创作者而言，平台不仅需要支持歌曲文件上传，还应同步展示封面图片、歌词内容、创作背景和作者信息，以提升作品表达的完整性与传播效果；对于普通用户而言，平台除具备基础浏览和播放能力外，还应支持评论、点赞、收藏等互动功能，以增强用户参与度和内容黏性；对于平台管理者而言，则需要具备资讯维护、举报审核、分类管理和内容治理等后台能力。因此，围绕原创歌曲分享场景构建一套集展示、互动与管理于一体的 Web 系统，具有较强的现实意义和应用价值。")
    set_paragraph_text(doc.paragraphs[20], "本文以原创歌曲分享平台为研究对象，结合当前项目代码实现，对系统的需求分析、功能设计、数据库结构与关键技术进行了较为系统的研究。系统采用前后端分离的 B/S 架构，前端基于 Vue3、Vite、Vue Router 和 Element Plus 实现公开发现页、歌曲详情页、创作者中心及后台管理页面；后端基于 Spring Boot 4、JdbcTemplate 与 MySQL 构建登录注册、公共查询、歌曲发布、评论点赞、收藏举报、资讯管理和轮播配置等接口能力。平台围绕游客浏览、普通用户互动和管理员治理三类业务场景展开设计，形成了前台展示、用户参与与后台维护相互衔接的整体结构。")
    set_paragraph_text(doc.paragraphs[21], "在系统实现过程中，本文重点分析了首页推荐、单曲详情互动、创作者作品管理、后台数据维护以及核心数据表之间的关联关系，并对权限控制、接口调用、文件上传和业务数据持久化等关键问题进行了说明。实践结果表明，该系统能够较好地满足原创歌曲平台在作品展示、用户互动和后台管理方面的基本需求，具有结构清晰、功能较完整、扩展性较好和维护成本相对较低等特点，可为同类型原创音乐分享系统的设计与实现提供一定参考。")
    set_keyword_paragraph(doc.paragraphs[22], "关键词：", "Spring Boot；Vue3；原创歌曲分享平台；音乐分享；前后端分离")

    set_paragraph_text(doc.paragraphs[23], "ABSTRACT", "h1")
    set_paragraph_text(doc.paragraphs[25], "With the continuous popularization of digital music creation and online dissemination, the release mode of original music works has gradually evolved from simple file uploading to an integrated service model combining content presentation, user interaction and platform governance. For creators, the platform should not only support song uploading, but also present covers, lyrics, stories and author information in a coordinated manner. For listeners, convenient browsing, playback and interaction are all important. For administrators, effective tools for maintenance, moderation and content management are also necessary. Therefore, it is meaningful to design a web-based platform dedicated to original music sharing.")
    set_paragraph_text(doc.paragraphs[26], "This thesis takes an original music sharing platform as the research object and systematically discusses its requirement analysis, functional design, database schema and key implementation technologies based on the current project code. The system adopts a browser/server architecture with front-end and back-end separation. The front-end is built with Vue 3, Vite, Vue Router and Element Plus, while the back-end is implemented with Spring Boot 4, JdbcTemplate and MySQL. It provides services for login and registration, public queries, song publishing, comments, likes, favorites, reports, news management and banner configuration.")
    set_paragraph_text(doc.paragraphs[27], "The implementation focuses on homepage recommendation, song detail interaction, creator workspace management, administrative maintenance and the relationships among core data tables. Practice shows that the system can effectively support music display, user participation and background management, and has the advantages of clear structure, relatively complete functions, good extensibility and convenient maintenance. It can provide a useful reference for the design and implementation of similar original music sharing systems.")
    set_keyword_paragraph(doc.paragraphs[29], "Keywords: ", KEYWORDS_EN)
    update_toc_preview(doc)


def build_body(doc: Document, assets: dict[str, Path]) -> None:
    append_paragraph(doc, "第1章 绪论", style="Heading 1", role="h1")
    append_paragraph(doc, "1.1 研究背景和价值", style="Heading 2", role="h2")
    append_paragraph(doc, "1.1.1 研究背景", style="Heading 3", role="h3")
    append_paragraph(doc, "截至2026年，数字音乐传播已经从单一的文件共享和播放器分发，进一步发展为依托流媒体推荐、社交传播和内容社区运营的综合性平台模式。原创音乐创作者在发布作品时，不仅关注歌曲是否能够被播放，还更加关注作品的包装表达与持续传播能力，例如封面展示、歌词同步、创作背景说明、发布者身份呈现以及用户反馈沉淀等。与此同时，普通用户对音乐平台的期望也明显提升，除基础播放外，还希望平台能够提供稳定的检索、分类浏览、热门推荐、评论互动和收藏记录等连续性体验。")
    append_paragraph(doc, "从当前 Web 系统的发展趋势来看，音乐平台的建设已经不再是静态资源展示问题，而是一个涉及前端交互、业务逻辑、数据组织和平台治理的综合性工程问题。尤其是在原创歌曲场景中，平台既要满足作品展示和创作者表达需求，又要兼顾用户互动、内容整理和后台管理效率，因此系统设计需要从角色划分、功能边界和数据流转三个层面同步考虑。")
    append_paragraph(doc, "结合本项目代码可以看到，平台已经围绕“公开浏览、作品互动、创作者管理、后台维护”四条主线展开实现。这说明本课题并不是简单的单页面练习或基础增删改查应用，而是面向真实内容发布流程进行的一次较完整的系统开发实践。因此，以当前时间点下原创音乐平台的使用需求为背景，对该系统进行分析和总结，具有较强的现实针对性。")
    append_paragraph(doc, "1.1.2 研究价值", style="Heading 3", role="h3")
    append_paragraph(doc, "本课题的研究价值首先体现在应用层面。对于原创音乐创作者而言，系统提供了一个能够展示作品内容、作者信息和创作背景的统一入口，降低了作品传播的技术门槛；对于普通用户而言，系统提供了浏览、评论、点赞、收藏和举报等交互能力，使平台从“可看”进一步提升为“可参与”；对于管理员而言，系统通过后台管理模块实现用户、分类、资讯、作品和举报信息的统一维护，从而增强了平台治理能力。")
    append_paragraph(doc, "其次，本课题还具有较强的工程实践价值。系统采用前后端分离架构，前端与后端通过 REST 接口协同工作，既体现了现代 Web 开发的典型模式，也有助于后续模块扩展和独立维护；数据库结构围绕音乐对象与互动对象展开，能够较清晰地反映业务之间的关联关系；后台通用 CRUD 与专项业务接口并存的实现方式，也为毕业设计项目在“实现效率”和“业务表达能力”之间的平衡提供了较好的参考[2]。")

    append_paragraph(doc, "1.2 研究现状", style="Heading 2", role="h2")
    append_paragraph(doc, "从目前相关系统的发展情况来看，成熟的音乐类平台通常已经具备检索、推荐、播放和互动等较为完整的功能集合，并且在用户体验层面强调个性化和社区化。但是在教学项目或毕业设计场景中，很多系统仍停留在“作品录入 + 后台管理”的基础实现阶段，虽然能够完成数据存储，却往往缺少围绕作品详情、用户互动和内容治理展开的完整链路，导致系统功能呈现出前台单薄、后台割裂的问题[3]。")
    append_paragraph(doc, "与此同时，随着 Vue、Spring Boot、MySQL 等开发技术逐步成熟，构建一套结构清晰、交互完整的 B/S 架构系统已经具备较高可行性。当前系统设计的重点，已经不再只是“能否做出页面”，而更多转向“功能模块是否清晰、接口边界是否合理、数据库结构是否稳定、不同角色之间的业务流程是否顺畅”这些更具工程性的要求。")
    append_paragraph(doc, "面向原创歌曲分享场景的系统研究还具有一个明显特点，即平台必须同时兼顾内容传播与平台治理。作品上传之后，用户互动会产生评论、点赞、收藏和举报等多类业务数据，后台还需要维护资讯和轮播图等公共展示内容。因此，该类系统若要达到较好的实用性，就必须将前台展示、互动逻辑、数据维护和后台审核作为一个整体来设计，而不能只关注某一端的单独实现。")

    append_paragraph(doc, "1.3 研究内容", style="Heading 2", role="h2")
    append_paragraph(doc, "本文围绕原创歌曲分享平台的设计与实现，重点开展以下几方面工作：")
    append_paragraph(doc, "（1）分析系统的业务场景，明确游客、普通用户和管理员三类角色的功能边界。")
    append_paragraph(doc, "（2）结合当前前后端代码结构，对系统的功能模块、页面组织方式、接口划分方式和数据交互流程进行梳理。")
    append_paragraph(doc, "（3）根据数据库脚本，对用户、音乐、评论、收藏、举报、资讯和配置等核心数据表进行结构说明，并分析表之间的业务关系。")
    append_paragraph(doc, "（4）总结系统实现中采用的前端开发技术、后端框架、数据库访问方式、文件上传方案和鉴权机制。")
    append_paragraph(doc, "（5）结合主要界面和关键代码，说明系统在公开浏览、用户互动、创作者管理和后台治理方面的具体实现效果。")
    append_paragraph(doc, "通过以上几个方面的分析，本文试图较完整地说明该平台从需求提出到系统实现的全过程，并为后续继续优化平台功能提供结构化依据。")

    append_paragraph(doc, "第2章 系统设计", style="Heading 1", role="h1")
    append_paragraph(doc, "2.1 系统功能设计", style="Heading 2", role="h2")
    append_paragraph(doc, "按照业务角色划分，系统整体可分为游客端、普通用户端和管理员端三类入口。游客端主要面向未登录访问者，负责首页发现、分类筛选、热门排序、资讯阅读和歌曲详情查看；普通用户端在游客能力基础上增加注册登录、收藏、点赞、评论、举报、歌曲发布和个人资料维护等能力；管理员端则负责用户信息、音乐分类、音乐资讯、音乐分享内容、举报记录以及轮播配置的统一维护。")
    append_paragraph(doc, "这种功能划分方式的核心在于保证不同角色拥有不同的使用目标和操作边界。游客侧重浏览与了解平台内容，普通用户侧重参与互动与发布作品，管理员则侧重平台内容整理和秩序维护。通过分角色设计，系统能够在结构上保持清晰，也使前后端页面与接口组织更符合实际业务流程。")
    add_picture_with_caption(doc, assets["fig_2_1"], "图2.1 系统总体功能结构图")

    append_paragraph(doc, "2.2 前端", style="Heading 2", role="h2")
    append_paragraph(doc, "2.2.1 用户界面", style="Heading 3", role="h3")
    append_paragraph(doc, "前端工程基于 Vue3 与 Vite 构建，主要页面包括公开访问的发现页、歌曲详情页、资讯详情页，以及登录后可访问的创作者中心和后台管理页面。公开页面重点承担内容展示与互动引导功能，后台页面则强调表单录入、列表检索和数据维护效率。整体界面结构符合模板中“首页展示 + 模块页面”的章节组织方式，也体现了不同用户角色的使用目标差异。")
    append_paragraph(doc, "从页面布局上看，发现页承担平台入口作用，通过轮播推荐、热门歌曲列表、分类筛选和资讯内容，引导用户快速感知平台主要资源；歌曲详情页围绕单曲对象集中展示作品内容与互动入口；创作者中心则将我的喜欢、我的作品、我的举报与个人资料集中到同一工作台中；后台管理页面则通过统一菜单与列表组件维持各业务模块的操作一致性。这种页面组织方式既考虑了视觉层级，也考虑了业务流转路径。")
    append_paragraph(doc, "2.2.2 交互逻辑", style="Heading 3", role="h3")
    append_paragraph(doc, "在交互层面，系统通过路由守卫控制创作者中心等受保护页面的访问权限，通过 Axios 拦截器统一携带 Token，并借助播放列表、关键词筛选和分页加载等机制提升页面使用体验。公开页面与登录页面之间通过跳转参数保持访问路径连续性，从而减少用户在登录前后的上下文丢失。")
    append_paragraph(doc, "以歌曲详情页为例，页面在展示歌曲基础信息和歌词内容的同时，还集成了收藏、点赞、评论和举报入口；当用户未登录时，系统会引导其先完成身份验证，再返回当前详情页继续操作。创作者中心则通过选项卡和弹窗表单组合，实现了作品发布、编辑、删除和资料维护等操作。这种交互逻辑使平台既能保持页面清晰，又能支持较完整的业务闭环。")

    append_paragraph(doc, "2.3 后端", style="Heading 2", role="h2")
    append_paragraph(doc, "后端基于 Spring Boot 4 构建，主要由认证接口、公共查询接口、用户互动接口和后台管理接口四部分组成。认证接口负责普通用户与管理员的登录、注册、会话和密码重置；公共查询接口负责首页聚合数据、歌曲分类、歌曲列表和歌曲详情查询；用户互动接口负责收藏、点赞、评论、举报、作品发布与个人记录查询；后台管理接口则通过统一 CRUD 机制实现用户、分类、资讯、举报等模块的列表维护。")
    append_paragraph(doc, "后端模块划分的重点在于兼顾“共性”和“个性”。对于用户、分类、资讯等结构相对稳定的业务对象，系统通过抽象公共控制器与通用服务，减少重复代码；对于歌曲首页聚合、单曲互动、点赞同步、举报提交等具有较强业务语义的场景，则使用单独控制器进行实现，从而提高代码可读性和业务表达能力。这样的设计能够较好适应当前项目的实际复杂度。")

    append_paragraph(doc, "2.4 数据交互", style="Heading 2", role="h2")
    append_paragraph(doc, "系统采用典型的前后端分离数据交互方式。前端页面通过 Axios 向后端 REST 接口发起请求，请求头自动附带 Token；后端拦截器首先判断接口是否为公开访问接口，若需要登录则校验 Token 并把用户信息写入请求上下文。随后控制器调用数据库访问逻辑读取或更新数据，最后将处理结果统一封装为 JSON 返回前端。")
    append_paragraph(doc, "以首页数据加载为例，前端首先请求公共首页接口，后端再一次性返回轮播图、热门歌曲、分类列表和资讯列表等聚合数据，以减少前端重复请求次数；以点赞操作为例，前端提交歌曲编号后，后端先维护收藏表中的点赞记录，再同步更新歌曲表中的点赞数，最终把最新状态返回页面完成界面刷新。由此可见，系统的数据交互并非简单数据传输，而是与前端页面组织和业务流程紧密关联。")
    add_picture_with_caption(doc, assets["fig_2_2"], "图2.2 系统技术架构图")

    append_paragraph(doc, "第3章 数据库设计", style="Heading 1", role="h1")
    append_paragraph(doc, "3.1 数据库", style="Heading 2", role="h2")
    append_paragraph(doc, "系统数据库采用 MySQL 实现，能够满足原创歌曲平台在用户管理、作品发布、评论互动、收藏点赞和举报审核等方面的持久化需求[4]。结合当前代码实现，系统主要通过 JdbcTemplate 直接执行 SQL 语句完成数据访问，这种方式既保留了 SQL 语义的清晰性，也方便在已有表结构基础上进行兼容和扩展。")
    append_paragraph(doc, "数据库设计的核心目标是保证业务对象之间的关系清晰、字段表达准确、后续扩展可控。对于本系统而言，音乐分享表承担核心业务对象职责，评论、收藏、举报等表则围绕歌曲对象扩展形成互动数据；用户表与管理员表分别对应前台与后台身份主体；资讯表和配置表则承担平台公共展示内容的维护任务。这种数据组织方式能够较清楚地反映系统当前的业务结构。")
    add_picture_with_caption(doc, assets["fig_3_1"], "图3.1 主要业务数据流程图")

    append_paragraph(doc, "3.2 数据结构", style="Heading 2", role="h2")
    append_paragraph(doc, "3.2.1 用户角色表", style="Heading 3", role="h3")
    add_db_table(
        doc,
        "表3.1 用户角色表（users）",
        [
            ("id", "bigint", "主键"),
            ("username", "varchar(100)", "管理员用户名"),
            ("password", "varchar(100)", "管理员密码"),
            ("role", "varchar(100)", "角色名称"),
            ("addtime", "timestamp", "创建时间"),
        ],
    )

    append_paragraph(doc, "3.2.2 用户信息表", style="Heading 3", role="h3")
    add_db_table(
        doc,
        "表3.2 用户信息表（yonghu）",
        [
            ("id", "bigint", "主键"),
            ("yonghuzhanghao", "varchar(200)", "用户账号"),
            ("mima", "varchar(200)", "登录密码"),
            ("yonghuxingming", "varchar(200)", "用户姓名"),
            ("touxiang", "varchar(200)", "头像路径"),
            ("xingbie", "varchar(200)", "性别"),
            ("nianling", "int", "年龄"),
            ("lianxidianhua", "varchar(200)", "联系电话"),
        ],
    )

    append_paragraph(doc, "3.2.3 音乐分类表", style="Heading 3", role="h3")
    add_db_table(
        doc,
        "表3.3 音乐分类表（yinlefenlei）",
        [
            ("id", "bigint", "主键"),
            ("addtime", "timestamp", "创建时间"),
            ("yinlefenlei", "varchar(200)", "音乐分类名称"),
        ],
    )

    append_paragraph(doc, "3.2.4 音乐分享表", style="Heading 3", role="h3")
    add_db_table(
        doc,
        "表3.4 音乐分享表（yinlefenxiang）",
        [
            ("id", "bigint", "主键"),
            ("yinlefenlei", "varchar(200)", "音乐分类"),
            ("yinlemingcheng", "varchar(200)", "音乐名称"),
            ("yinleshipin", "varchar(200)", "作品文件路径"),
            ("shipinfengmian", "varchar(200)", "封面路径"),
            ("fabushijian", "date", "发布时间"),
            ("geci", "varchar(200)", "歌词文件或歌词内容"),
            ("jianjie", "longtext", "作品简介"),
            ("chuangzuobeijing", "longtext", "创作背景"),
            ("yonghuzhanghao", "varchar(200)", "发布用户账号"),
            ("yonghuxingming", "varchar(200)", "发布用户姓名"),
            ("thumbsupnum", "int", "点赞数"),
            ("clicknum", "int", "点击量"),
            ("userid", "bigint", "发布者ID"),
        ],
    )

    append_paragraph(doc, "3.2.5 互动业务表", style="Heading 3", role="h3")
    add_db_table(
        doc,
        "表3.5 互动业务关键字段说明",
        [
            ("discussyinlefenxiang.refid", "bigint", "关联歌曲ID"),
            ("discussyinlefenxiang.content", "longtext", "评论内容"),
            ("storeup.refid", "bigint", "收藏或点赞关联歌曲ID"),
            ("storeup.type", "varchar(200)", "1表示收藏，21表示点赞"),
            ("jubao.yinlemingcheng", "varchar(200)", "被举报作品名称"),
            ("jubao.jubaoyuanyin", "varchar(200)", "举报原因"),
            ("jubao.sfsh", "varchar(200)", "审核状态"),
        ],
    )
    append_paragraph(doc, "从当前数据库结构可以看出，评论、收藏、点赞和举报等互动数据并没有脱离歌曲对象独立存在，而是统一围绕歌曲主表展开关联，这使系统在进行作品详情展示、互动统计和后台审核时能够保持较好的数据一致性。")
    append_paragraph(doc, "除上述核心表外，系统还包含 token、news、config 等辅助数据表，用于保存登录状态、音乐资讯内容和首页轮播配置，从而保证平台整体业务能够正常运行。整体来看，该数据库结构虽然规模不大，但已经能够支持平台从前台浏览到后台管理的完整业务链。")

    append_paragraph(doc, "第4章 系统开发的相关技术", style="Heading 1", role="h1")
    append_paragraph(doc, "4.1 前端开发技术", style="Heading 2", role="h2")
    append_paragraph(doc, "前端部分主要采用 Vue3、Vite、Vue Router 与 Element Plus 完成。Vue3 负责页面组件化开发和状态组织，Vite 负责本地开发与打包构建，Vue Router 负责前台页面和后台页面的路由切换，Element Plus 则主要用于表单、表格、弹窗等后台管理组件的快速搭建[5]。")
    append_paragraph(doc, "在当前系统中，Vue3 的组合式 API 使页面状态与业务逻辑能够按功能组织，例如详情页中的歌词解析、播放状态联动、评论加载和互动状态切换都可以清晰地集中管理；创作者中心中的标签页、表单弹窗和上传流程，也能够在组件层面保持较高可维护性。Vite 则显著提高了本地调试速度，使页面联调和模块迭代更为高效。")

    append_paragraph(doc, "4.2 后端开发技术", style="Heading 2", role="h2")
    append_paragraph(doc, "后端采用 Spring Boot 4 和 Java 21 进行开发。Spring Boot 提供了 Web 开发、配置管理、参数绑定和异常处理等基础能力，使系统能够较快构建起清晰的 REST 接口体系。结合当前项目结构，后端将认证、公共查询、用户互动和后台管理分成不同控制器模块，从而增强了业务边界的清晰度和后期扩展的便利性[6]。")
    append_paragraph(doc, "在实现方式上，系统并未追求复杂的分层抽象，而是围绕当前项目实际需求进行适度封装。公共管理模块通过抽象控制器减少重复代码，互动模块则直接面向业务场景组织 SQL 和数据返回结构。对于毕业设计项目来说，这种实现方式能够在保证系统可理解性的同时，兼顾开发效率和功能表达完整性。")

    append_paragraph(doc, "4.3 数据库技术", style="Heading 2", role="h2")
    append_paragraph(doc, "系统使用 MySQL 作为关系型数据库，并通过 JdbcTemplate 直接执行 SQL 语句完成查询和更新。相较于完全依赖 ORM 映射的方式，当前实现更适合本项目已有表结构的逐步兼容与迁移，也便于在首页聚合查询、点赞数量同步和个性化列表检索等场景下进行精细控制。")
    append_paragraph(doc, "在平台首页、用户喜欢列表、我的作品列表和后台管理页面中，不同查询往往需要按业务含义进行排序、分页和条件筛选。直接使用 SQL 语句能够更方便地表达这些需求，并减少因对象映射产生的额外复杂度。因此，从当前项目阶段来看，JdbcTemplate 与 MySQL 的组合具有较强的适配性。")

    append_paragraph(doc, "4.4 开发框架", style="Heading 2", role="h2")
    append_paragraph(doc, "在系统架构层面，项目采用前后端分离开发模式。前端通过 Axios 向后端发起统一请求，并在请求拦截器中自动附加 Token；后端通过 AuthorizationInterceptor 对受保护接口进行登录校验，并利用 TokenService 管理 token 表中的会话数据。该方式实现简单、结构清晰，能够较好满足毕业设计项目对安全控制、接口复用和开发效率的综合要求。")
    append_paragraph(doc, "此外，系统还通过文件上传接口统一处理封面图、歌曲文件和歌词文件的保存路径，使媒体资源的组织方式与数据库记录保持一致。整体来看，本项目所采用的开发框架和技术路线与当前 Web 应用开发的主流实现方式基本一致，具有较好的现实适应性。")

    append_paragraph(doc, "第5章 系统界面展示和部分代码", style="Heading 1", role="h1")
    append_paragraph(doc, "5.1 用户首页", style="Heading 2", role="h2")
    append_paragraph(doc, "平台首页是公开访问入口，主要承担歌曲推荐和内容分发功能。页面顶部通过轮播图突出重点内容，中部展示热门歌曲及分类筛选区域，下方展示音乐资讯模块，右侧则提供登录引导与入驻歌手区域。首页既能满足游客快速浏览的需求，也为后续进入歌曲详情和创作者中心提供了清晰入口。")
    append_paragraph(doc, "从页面作用来看，首页不仅承担内容展示任务，还承担平台定位说明和访问引导功能。用户可以通过首页快速判断平台有哪些资源、支持哪些操作、是否需要登录才能继续使用某些功能。因此，首页是平台前端结构中最具入口属性的页面。")
    add_picture_with_caption(doc, assets["fig_5_1"], "图5.1 平台首页界面示意图")

    append_paragraph(doc, "5.2 管理员模块", style="Heading 2", role="h2")
    append_paragraph(doc, "管理员模块主要服务于平台治理与数据维护。后台管理页面以列表查询和表单编辑为核心，强调对用户信息、分类数据、资讯内容和举报信息的统一维护。该模块虽然不直接面向普通听众，但其管理质量会直接影响前台页面展示效果和平台运行秩序。")
    append_paragraph(doc, "5.2.1 用户管理", style="Heading 3", role="h3")
    append_paragraph(doc, "在用户管理模块中，管理员可以查看前台用户的账号、姓名和联系方式等基础信息，并可执行检索、查看、修改和删除等操作。该模块为后续作品管理和举报追踪提供了用户基础数据支持。通过该模块，平台能够维持用户资料的规范性，也便于在出现异常内容时快速定位相关发布者。")
    add_picture_with_caption(doc, assets["fig_5_2_1"], "图5.2 用户管理界面示意图")

    append_paragraph(doc, "5.2.2 音乐分类管理", style="Heading 3", role="h3")
    append_paragraph(doc, "音乐分类管理模块用于维护平台歌曲的分类名称。管理员通过新增、修改和删除分类数据，为前台分类筛选与创作者发布作品时的归类选择提供数据来源。分类管理虽然结构简单，但在系统中承担着连接前台检索和后台维护的重要作用，能够直接影响用户浏览效率和作品归档的准确性。")
    add_picture_with_caption(doc, assets["fig_5_2_2"], "图5.3 音乐分类管理界面示意图")

    append_paragraph(doc, "5.2.3 音乐资讯管理", style="Heading 3", role="h3")
    append_paragraph(doc, "音乐资讯管理模块主要维护资讯标题、简介、封面图片和正文内容。前台首页和资讯详情页均依赖该模块提供的数据，因此该模块不仅承担后台录入任务，也直接影响前台内容展示质量。通过资讯内容维护，平台能够在展示歌曲之外增加更丰富的音乐相关信息，从而提升整体内容层次。")
    add_picture_with_caption(doc, assets["fig_5_2_3"], "图5.4 音乐资讯管理界面示意图")

    append_paragraph(doc, "5.3 用户模块", style="Heading 2", role="h2")
    append_paragraph(doc, "5.3.1 歌曲详情与互动", style="Heading 3", role="h3")
    append_paragraph(doc, "歌曲详情页以单曲对象为中心，集中展示歌曲名称、分类、歌手信息、歌词内容和评论列表，并提供播放、收藏、点赞、评论和举报等操作入口。用户进入该页面后，既能够完成作品浏览，也能够围绕歌曲内容进行互动，从而提升平台的参与度和活跃度。")
    append_paragraph(doc, "从功能组合上看，该页面是平台最能体现业务闭环的部分。歌曲信息展示满足了内容阅读需求，播放器满足了试听需求，评论和点赞满足了互动反馈需求，举报入口则补充了内容治理能力。也正因如此，歌曲详情页在整个平台中具有较高的核心地位。")
    add_picture_with_caption(doc, assets["fig_5_3_1"], "图5.5 歌曲详情与互动界面示意图")

    append_paragraph(doc, "5.3.2 创作者中心", style="Heading 3", role="h3")
    append_paragraph(doc, "创作者中心通过“我的喜欢”“我的作品”“我的举报”和“个人资料”等标签页，统一组织普通用户的个人业务。用户不仅可以查看已收藏歌曲，还可以发布新作品、编辑已有作品、查看举报处理情况，以及维护头像、性别、年龄和联系方式等个人资料。该模块体现了系统在内容消费与内容生产之间的衔接能力。")
    append_paragraph(doc, "在用户体验层面，创作者中心的价值在于把多个原本分散的个人操作集中到同一工作台中，使普通用户既能够作为听众管理自己的互动记录，也能够作为创作者完成作品维护。对于原创歌曲平台而言，这种“个人业务集中化”设计有助于增强用户留存与内容持续产出能力。")
    add_picture_with_caption(doc, assets["fig_5_3_2"], "图5.6 创作者中心界面示意图")

    append_paragraph(doc, "5.4 关键代码说明", style="Heading 2", role="h2")
    append_paragraph(doc, "为了保证登录用户与游客的访问边界清晰，系统在前端路由和后端接口两个层面同时进行了权限控制。前端在进入创作者中心前先检查本地 Token，若未登录则自动跳转到登录页；后端则在请求到达控制器之前统一校验请求头中的 Token，从而形成双层访问保护。")
    append_paragraph(doc, "此外，围绕点赞等高频互动业务，系统采用“记录行为 + 同步统计”的方式更新数据，即先维护互动表中的用户操作记录，再同步刷新歌曲主表中的点赞数量。这样既保留了行为明细，也便于前台直接读取统计结果，提高详情页展示效率。")
    add_code_block(
        doc,
        "前端路由守卫核心代码如下：",
        """
router.beforeEach((to, _from, next) => {
  if (!to.meta?.requiresAuth) return next()
  const token = storage.get("Token")
  if (token) return next()
  next({ path: "/login", query: { redirect: to.fullPath } })
})
        """,
    )
    add_code_block(
        doc,
        "歌曲点赞接口核心代码如下：",
        """
@PostMapping("/songs/{id}/like")
public R toggleLike(@PathVariable Long id, HttpServletRequest request) {
    AuthUser user = RequestAuthHolder.getRequiredUser(request);
    long likeCount = syncLikeCount(id);
    return R.ok().putValue("data", Map.of("liked", liked, "likeCount", likeCount));
}
        """,
    )

    append_paragraph(doc, "结    论", style="Heading 1", role="h1")
    append_paragraph(doc, "本文以原创歌曲分享平台为研究对象，围绕系统需求、功能模块、数据库结构、关键技术和界面实现进行了系统分析。通过当前代码实现可以看出，该平台已经较好地完成了公开浏览、用户互动、作品发布和后台管理等核心业务场景，能够满足原创歌曲平台在当前时间点下的基本设计目标。")
    append_paragraph(doc, "从实现效果来看，系统具有以下特点：一是业务边界较为清晰，前台浏览、用户互动和后台治理之间衔接自然；二是前后端分离结构明显，便于后续维护和扩展；三是数据库设计能够支撑作品、评论、收藏、举报和资讯等多类核心数据的组织；四是统一 CRUD 与专项业务接口结合的实现方式提升了整体开发效率。")
    append_paragraph(doc, "同时，本系统也展示出较强的工程完整性。它不仅实现了页面展示，还实现了基于角色的访问控制、围绕歌曲对象的互动闭环、后台基础治理能力以及文件上传与数据库数据之间的协同关系。这说明该项目已经具备作为毕业设计课题进行系统分析与总结的基础。")
    append_paragraph(doc, "当然，系统仍有继续完善的空间，例如可进一步增强权限粒度控制、优化推荐排序策略、补充作品审核流程、增加更细致的统计分析能力以及提升播放器交互体验。总体而言，本系统已经为原创歌曲平台后续的功能扩展与性能优化打下了较好的基础。")

    append_paragraph(doc, "参考文献", style="Heading 1", role="h1")
    refs = [
        "Spring Team. Spring Boot Reference Documentation[EB/OL].",
        "Vue.js Team. Vue.js Documentation[EB/OL].",
        "Vite Team. Vite Guide[EB/OL].",
        "Oracle. MySQL 8.0 Reference Manual[EB/OL].",
        "Element Plus Team. Element Plus Documentation[EB/OL].",
        "Oracle. Java Platform, Standard Edition Documentation[EB/OL].",
        "Ian Sommerville. Software Engineering[M]. Pearson.",
        "王珊，萨师煊. 数据库系统概论[M]. 北京: 高等教育出版社.",
        "陈天，苏奋. Web前端开发技术基础与实践[M]. 北京: 电子工业出版社.",
        "刘伟，张敏. Web系统分析与设计[M]. 北京: 清华大学出版社.",
    ]
    for idx, ref in enumerate(refs, start=1):
        add_reference(doc, idx, ref)

    append_paragraph(doc, "致    谢", style="Heading 1", role="h1")
    append_paragraph(doc, "在本次毕业论文与系统实现过程中，指导教师在选题确定、论文结构梳理和系统实现思路上给予了我耐心细致的指导，使我能够较为顺利地完成从需求分析、系统设计到论文整理的全过程。在此谨向老师表示诚挚感谢。")
    append_paragraph(doc, "同时，也感谢在学习和项目实践过程中给予我帮助的同学与朋友，他们在功能讨论、系统调试和资料整理等方面提供了许多支持。正是在不断修改与交流的过程中，我对前后端分离开发、数据库设计以及平台型系统实现有了更深入的理解。")
    append_paragraph(doc, "最后，感谢家人在学习期间给予的理解与鼓励，使我能够顺利完成本次毕业设计与论文写作。")
    append_paragraph(doc, "学生签名：")
    append_paragraph(doc, "日    期：       年   月   日")


def generate_document() -> Path:
    assets = generate_assets()
    doc = Document(str(TEMPLATE))
    update_cover_and_frontmatter(doc)
    remove_from_first_heading(doc)
    build_body(doc, assets)
    set_update_fields(doc)
    doc.save(str(WORK_OUTPUT))
    try:
        doc.save(str(FINAL_OUTPUT))
        return FINAL_OUTPUT
    except PermissionError:
        doc.save(str(FALLBACK_OUTPUT))
        return FALLBACK_OUTPUT


if __name__ == "__main__":
    output = generate_document()
    print(output)
