from __future__ import annotations

import re
import shutil
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt


ROOT = Path(__file__).resolve().parent
DOCX = ROOT / "music.docx"
BACKUP = ROOT / "music.before-thesis-rewrite.docx"
DB_SQL = ROOT / "db.sql"
ASSET_DIR = ROOT / "thesis_assets"


CORE_TABLES = [
    "users",
    "yonghu",
    "token",
    "yinlefenlei",
    "yinlefenxiang",
    "discussyinlefenxiang",
    "storeup",
    "jubao",
    "news",
    "config",
]


EXTENSION_TABLES = {
    "music_comment_like": [
        ("id", "bigint", "主键"),
        ("comment_id", "bigint", "被点赞评论编号"),
        ("user_id", "bigint", "点赞用户编号"),
        ("addtime", "timestamp", "创建时间"),
    ],
    "music_comment_reply": [
        ("id", "bigint", "主键"),
        ("comment_id", "bigint", "所属评论编号"),
        ("song_id", "bigint", "所属歌曲编号"),
        ("user_id", "bigint", "回复用户编号"),
        ("nickname", "varchar(200)", "回复用户昵称"),
        ("content", "longtext", "回复内容"),
        ("addtime", "timestamp", "创建时间"),
    ],
    "music_comment_report": [
        ("id", "bigint", "主键"),
        ("comment_id", "bigint", "被举报评论编号"),
        ("song_id", "bigint", "所属歌曲编号"),
        ("comment_user_id", "bigint", "评论发布用户编号"),
        ("reporter_id", "bigint", "举报用户编号"),
        ("reason", "varchar(255)", "举报原因"),
        ("content", "longtext", "被举报评论内容"),
        ("addtime", "timestamp", "创建时间"),
    ],
    "music_notification_read": [
        ("id", "bigint", "主键"),
        ("user_id", "bigint", "用户编号"),
        ("notification_key", "varchar(255)", "通知唯一键"),
        ("addtime", "timestamp", "已读时间"),
    ],
}


def parse_db_tables() -> dict[str, list[tuple[str, str, str]]]:
    text = DB_SQL.read_text(encoding="utf-8", errors="replace")
    tables: dict[str, list[tuple[str, str, str]]] = {}
    for match in re.finditer(r"CREATE TABLE `([^`]+)`\s*\((.*?)\) ENGINE", text, re.S):
        table_name = match.group(1)
        fields = []
        for raw in match.group(2).splitlines():
            line = raw.strip().rstrip(",")
            if not line.startswith("`"):
                continue
            parts = line.split("`")
            field_name = parts[1]
            rest = line.split("`", 2)[2].strip()
            data_type = rest.split()[0]
            comment = ""
            comment_match = re.search(r"COMMENT '([^']*)'", line)
            if comment_match:
                comment = comment_match.group(1)
            fields.append((field_name, data_type, comment))
        tables[table_name] = fields
    return tables


def remove_main_body(doc: Document) -> None:
    body = doc._element.body
    children = list(body)
    start_index = None
    for idx, child in enumerate(children):
        text = "".join(node.text or "" for node in child.iter() if node.tag.endswith("}t"))
        if text.strip().replace(" ", "") in {"摘要", "摘要Abstract"} or text.strip() == "摘    要":
            start_index = idx
            break
    if start_index is None:
        raise RuntimeError("未找到摘要起始位置，已停止写入。")

    for child in list(body)[start_index:]:
        if child.tag.endswith("}sectPr"):
            continue
        body.remove(child)


def add_para(doc: Document, text: str = "", style: str | None = None, align=None):
    para = doc.add_paragraph(text, style=style)
    if align is not None:
        para.alignment = align
    return para


def add_heading(doc: Document, text: str, level: int) -> None:
    doc.add_heading(text, level=level)


def add_caption(doc: Document, text: str) -> None:
    para = doc.add_paragraph(text)
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if para.runs:
        para.runs[0].font.size = Pt(10.5)


def add_picture_if_exists(doc: Document, path: Path, width_inches: float = 5.8) -> None:
    if not path.exists():
        return
    para = doc.add_paragraph()
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = para.add_run()
    run.add_picture(str(path), width=Inches(width_inches))


def add_simple_table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    try:
        table.style = "Table Grid"
    except KeyError:
        try:
            table.style = "网格型"
        except KeyError:
            pass
    for idx, header in enumerate(headers):
        table.rows[0].cells[idx].text = header
    for row in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            cells[idx].text = str(value)
    doc.add_paragraph()


def add_database_field_table(doc: Document, table_name: str, fields: list[tuple[str, str, str]], title: str) -> None:
    add_para(doc, title, "Body Text Indent")
    rows = [[name, typ, comment or "-"] for name, typ, comment in fields]
    add_simple_table(doc, ["字段名称", "数据类型", "说明"], rows)


def add_code(doc: Document, text: str) -> None:
    para = doc.add_paragraph()
    run = para.add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(9)


def generate_rough_diagrams(db_tables: dict[str, list[tuple[str, str, str]]]) -> tuple[Path, Path]:
    from PIL import Image, ImageDraw, ImageFont

    ASSET_DIR.mkdir(exist_ok=True)
    font_path_candidates = [
        Path("C:/Windows/Fonts/simhei.ttf"),
        Path("C:/Windows/Fonts/msyh.ttc"),
        Path("C:/Windows/Fonts/simsun.ttc"),
    ]
    font_path = next((path for path in font_path_candidates if path.exists()), None)
    title_font = ImageFont.truetype(str(font_path), 24) if font_path else ImageFont.load_default()
    font = ImageFont.truetype(str(font_path), 16) if font_path else ImageFont.load_default()
    small_font = ImageFont.truetype(str(font_path), 13) if font_path else ImageFont.load_default()

    def draw_box(draw, xy, title, lines, fill="#f7fbff", outline="#4a86b8"):
        x1, y1, x2, y2 = xy
        draw.rounded_rectangle(xy, radius=10, fill=fill, outline=outline, width=2)
        draw.text((x1 + 10, y1 + 8), title, fill="#12324a", font=font)
        y = y1 + 34
        for line in lines[:6]:
            draw.text((x1 + 10, y), line, fill="#333333", font=small_font)
            y += 20

    def center(xy):
        x1, y1, x2, y2 = xy
        return ((x1 + x2) // 2, (y1 + y2) // 2)

    def connect(draw, a, b, label=""):
        ax, ay = center(a)
        bx, by = center(b)
        draw.line((ax, ay, bx, by), fill="#666666", width=2)
        if label:
            mx, my = (ax + bx) // 2, (ay + by) // 2
            draw.rounded_rectangle((mx - 38, my - 12, mx + 38, my + 12), radius=6, fill="#ffffff", outline="#cccccc")
            draw.text((mx - 28, my - 9), label, fill="#555555", font=small_font)

    def field_lines(table_name, limit=5):
        fields = db_tables.get(table_name, [])
        return [f"{name}: {typ}" for name, typ, _ in fields[:limit]]

    er_path = ASSET_DIR / "fig_4_1_er_rough.png"
    img = Image.new("RGB", (1500, 950), "#ffffff")
    draw = ImageDraw.Draw(img)
    draw.text((40, 28), "原创歌曲分享平台 E-R 图（粗略版，可后续替换）", fill="#12324a", font=title_font)
    boxes = {
        "yonghu": (80, 150, 340, 310),
        "token": (80, 430, 340, 590),
        "yinlefenlei": (455, 90, 715, 230),
        "yinlefenxiang": (455, 330, 755, 545),
        "discussyinlefenxiang": (860, 90, 1160, 250),
        "storeup": (860, 330, 1160, 490),
        "jubao": (860, 620, 1160, 800),
        "news": (1220, 150, 1445, 310),
        "config": (1220, 430, 1445, 590),
        "users": (455, 650, 715, 800),
    }
    titles = {
        "yonghu": "用户 yonghu",
        "token": "登录令牌 token",
        "yinlefenlei": "音乐分类 yinlefenlei",
        "yinlefenxiang": "音乐分享 yinlefenxiang",
        "discussyinlefenxiang": "评论 discussyinlefenxiang",
        "storeup": "收藏/点赞 storeup",
        "jubao": "举报 jubao",
        "news": "资讯 news",
        "config": "配置 config",
        "users": "管理员 users",
    }
    for key, xy in boxes.items():
        fill = "#fff8f0" if key == "yinlefenxiang" else "#f7fbff"
        draw_box(draw, xy, titles[key], field_lines(key), fill=fill)
    connect(draw, boxes["yonghu"], boxes["yinlefenxiang"], "1:N")
    connect(draw, boxes["yinlefenlei"], boxes["yinlefenxiang"], "1:N")
    connect(draw, boxes["yinlefenxiang"], boxes["discussyinlefenxiang"], "1:N")
    connect(draw, boxes["yinlefenxiang"], boxes["storeup"], "1:N")
    connect(draw, boxes["yinlefenxiang"], boxes["jubao"], "1:N")
    connect(draw, boxes["yonghu"], boxes["token"], "1:N")
    connect(draw, boxes["users"], boxes["token"], "1:N")
    draw.text((70, 870), "说明：图中以音乐分享表为中心，展示用户发布、分类归属、评论、收藏点赞和举报等主要实体关系。", fill="#555555", font=font)
    img.save(er_path)

    rel_path = ASSET_DIR / "fig_4_2_table_relations_rough.png"
    img = Image.new("RGB", (1500, 900), "#ffffff")
    draw = ImageDraw.Draw(img)
    draw.text((40, 28), "核心表关系图（粗略版，可后续替换）", fill="#12324a", font=title_font)
    song = (565, 310, 935, 570)
    around = {
        "yonghu": (75, 120, 360, 285),
        "yinlefenlei": (605, 95, 895, 245),
        "discussyinlefenxiang": (1050, 105, 1410, 270),
        "storeup": (75, 585, 360, 750),
        "jubao": (1050, 585, 1410, 750),
        "token": (75, 345, 360, 500),
        "news": (605, 640, 895, 790),
    }
    draw_box(draw, song, "中心表：yinlefenxiang", [
        "id: 歌曲编号",
        "yinlemingcheng: 音乐名称",
        "yinleshipin: 作品文件",
        "shipinfengmian: 封面",
        "userid: 发布用户",
        "thumbsupnum/clicknum: 统计值",
    ], fill="#fff3e5", outline="#d9822b")
    for key, xy in around.items():
        draw_box(draw, xy, titles.get(key, key), field_lines(key), fill="#f7fbff")
        label = {
            "yonghu": "userid",
            "yinlefenlei": "分类名",
            "discussyinlefenxiang": "refid",
            "storeup": "refid/type",
            "jubao": "作品名/userid",
            "token": "userid",
            "news": "首页资讯",
        }[key]
        connect(draw, xy, song, label)
    draw.text((70, 830), "说明：storeup.type=1 表示收藏，type=21 表示点赞；评论通过 refid 关联歌曲；举报表保存被举报作品与审核结果。", fill="#555555", font=font)
    img.save(rel_path)
    return er_path, rel_path


def build_document() -> None:
    if not DOCX.exists():
        raise FileNotFoundError(DOCX)
    if not BACKUP.exists():
        shutil.copy2(DOCX, BACKUP)

    db_tables = parse_db_tables()
    er_path, rel_path = generate_rough_diagrams(db_tables)
    doc = Document(DOCX)
    remove_main_body(doc)

    # 摘要
    add_para(doc, "摘    要", align=WD_ALIGN_PARAGRAPH.CENTER)
    add_para(
        doc,
        "随着数字音乐创作门槛不断降低，原创歌曲的发布、传播和互动逐渐从单纯的文件分享转向平台化、社区化与数据化管理。"
        "传统静态展示型网站难以同时满足创作者作品发布、用户浏览互动以及平台内容治理等综合需求。"
        "针对这一问题，本文以原创歌曲分享平台为研究对象，结合 Spring Boot、Vue3、MySQL 等技术，设计并实现了一套面向游客、普通用户和管理员三类角色的 B/S 架构系统。",
    )
    add_para(
        doc,
        "系统前端基于 Vue3、Vite、Vue Router 和 Element Plus 构建，主要完成首页发现、歌曲详情、资讯展示、创作者中心和后台管理等页面；"
        "后端以 Spring Boot 4 和 Java 21 为基础，通过 JdbcTemplate 访问 MySQL 数据库，并采用 Token 鉴权、统一返回结构、文件上传控制和模块化控制器组织业务逻辑。"
        "系统围绕原创歌曲对象实现了分类浏览、关键词检索、播放量统计、歌词展示、收藏点赞、评论回复、举报反馈、作品发布、个人资料维护和后台数据管理等功能。",
    )
    add_para(
        doc,
        "本文重点从需求分析、总体设计、数据库设计、关键功能实现和系统测试等方面展开论述。"
        "在数据库设计方面，根据项目真实 SQL 脚本与后端扩展逻辑，梳理了用户、歌曲、分类、评论、收藏、举报、资讯、配置、通知等核心数据表及其关系。"
        "在系统实现方面，重点说明了前后端分离交互、Token 鉴权、歌曲发布、用户互动、文件上传和后台管理等关键过程。"
        "测试结果表明，该系统能够较好地完成原创歌曲分享平台的基本业务流程，具有一定的实用价值和后续扩展空间。",
    )
    add_para(doc, "关键词：Spring Boot；Vue3；原创歌曲分享平台；前后端分离；MySQL；Token 鉴权")

    add_para(doc, "ABSTRACT", align=WD_ALIGN_PARAGRAPH.CENTER)
    add_para(
        doc,
        "With the continuous lowering of the threshold for digital music creation, the publishing and dissemination of original songs are gradually shifting from simple file sharing to platform-based, community-oriented and data-driven management. "
        "Traditional static websites are no longer sufficient to meet the comprehensive requirements of song publishing, user interaction and platform governance. "
        "Taking an original song sharing platform as the research object, this thesis designs and implements a B/S architecture system based on Spring Boot, Vue3 and MySQL for visitors, registered users and administrators.",
    )
    add_para(
        doc,
        "The front end is developed with Vue3, Vite, Vue Router and Element Plus, covering the discovery page, song detail page, news page, creator center and administration pages. "
        "The back end is built with Spring Boot 4 and Java 21, uses JdbcTemplate to access the MySQL database, and organizes the business logic through token authentication, unified response structure, file upload control and modular controllers. "
        "The system implements category browsing, keyword search, play-count statistics, lyric display, favorite and like operations, comments and replies, report submission, song publishing, profile maintenance and administrative data management.",
    )
    add_para(
        doc,
        "This thesis discusses the system from the aspects of requirement analysis, overall design, database design, key function implementation and system testing. "
        "Based on the actual SQL script and back-end extension logic, the core tables and relationships of users, songs, categories, comments, favorites, reports, news, configurations and notifications are analyzed. "
        "The testing results show that the system can support the main business process of an original song sharing platform and has practical value as well as room for further improvement.",
    )
    add_para(doc, "Keywords: Spring Boot; Vue3; original song sharing platform; front-end/back-end separation; MySQL; token authentication")

    # 目录占位
    add_para(doc, "目    录", align=WD_ALIGN_PARAGRAPH.CENTER)
    toc_items = [
        "第1章 绪论",
        "第2章 需求分析",
        "第3章 系统总体设计",
        "第4章 数据库设计",
        "第5章 系统详细实现",
        "第6章 系统测试",
        "第7章 总结与展望",
        "参考文献",
        "致谢",
    ]
    for item in toc_items:
        add_para(doc, item)
    add_para(doc, "注：目录页码请在 Word 中右键目录后选择“更新域/更新整个目录”。")

    # 第1章
    add_heading(doc, "第1章 绪论", 1)
    add_heading(doc, "1.1 研究背景", 2)
    add_para(
        doc,
        "互联网平台改变了音乐作品的传播方式。对于独立音乐创作者而言，作品发布不再仅依赖线下演出或大型音乐平台，"
        "通过网络系统即可完成歌曲文件、封面图片、歌词文本、创作背景和作者信息的集中展示。与此同时，用户对音乐平台的使用需求也不再停留在被动浏览，"
        "而是希望能够围绕作品进行收藏、点赞、评论和举报等互动操作。由此可见，原创歌曲分享平台需要同时承担内容发布、作品展示、用户互动和平台治理等职责。",
    )
    add_para(
        doc,
        "从软件工程角度看，此类平台具有较清晰的业务边界和较完整的数据流转过程。系统既涉及用户注册登录、文件上传、歌曲分类、评论互动等前台功能，"
        "也涉及用户管理、音乐分类管理、资讯管理、举报审核和系统配置等后台维护功能，适合作为前后端分离 Web 系统的毕业设计课题。"
        "本文结合当前项目实现，对原创歌曲分享平台的需求分析、系统设计、数据库设计、关键功能实现和系统测试进行系统论述。",
    )
    add_heading(doc, "1.2 研究意义", 2)
    add_para(
        doc,
        "本课题具有一定的应用意义和工程实践意义。应用层面，系统为原创音乐创作者提供了作品发布与展示渠道，"
        "为普通用户提供了浏览、播放、收藏、点赞、评论和举报等操作入口，有助于提升原创音乐内容的传播效率与用户参与度。"
        "工程层面，系统采用 Vue3 前端与 Spring Boot 后端分离的结构，利用 MySQL 存储核心业务数据，体现了 Web 应用开发中模块划分、接口设计、权限控制和数据持久化的基本方法。",
    )
    add_heading(doc, "1.3 国内外研究现状", 2)
    add_para(
        doc,
        "当前主流音乐平台通常已经具备歌曲检索、播放、推荐、评论和用户关系维护等能力，但大型商业平台功能复杂，"
        "其业务目标、版权机制和推荐算法并不完全适合毕业设计规模的系统实现。相较之下，课程设计或中小型原创音乐分享系统更强调基础业务闭环，"
        "即完成作品发布、作品浏览、用户互动和后台管理的完整流程。",
    )
    add_para(
        doc,
        "在技术实现方面，Vue、Spring Boot、MySQL 等技术生态成熟，能够支撑中小型 Web 系统快速开发。"
        "其中 Vue3 适合构建组件化前端页面，Spring Boot 适合构建 REST 风格接口，MySQL 适合保存结构化业务数据。"
        "因此，本课题不以复杂算法为重点，而是围绕原创歌曲分享场景，重点解决功能模块划分、数据表设计、接口协作和用户交互体验等问题。",
    )
    add_heading(doc, "1.4 研究内容", 2)
    add_para(
        doc,
        "本文主要研究内容如下：第一，分析原创歌曲分享平台的业务角色、功能需求和非功能需求；第二，设计系统总体架构、功能模块和业务流程；"
        "第三，根据真实数据库脚本设计用户、歌曲、分类、评论、收藏、举报、资讯和配置等核心数据表；第四，结合前后端代码说明登录鉴权、歌曲发布、歌曲详情、用户互动和后台管理等关键功能实现；"
        "第五，通过功能测试和部分非功能测试验证系统是否满足预期需求。",
    )

    # 第2章
    add_heading(doc, "第2章 需求分析", 1)
    add_heading(doc, "2.1 可行性分析", 2)
    add_para(doc, "2.1.1 技术可行性")
    add_para(
        doc,
        "系统前端采用 Vue3、Vite、Vue Router 和 Element Plus，后端采用 Spring Boot 4、Java 21 和 JdbcTemplate，数据库采用 MySQL。"
        "上述技术均具有较完善的文档和稳定的开发生态，能够支持系统所需的页面渲染、路由跳转、接口请求、数据持久化、文件上传和权限控制功能，因此从技术角度具备可行性。",
    )
    add_para(doc, "2.1.2 经济可行性")
    add_para(
        doc,
        "本系统主要面向毕业设计和教学实践场景，开发环境可基于本地计算机完成，所使用的开发工具、框架和数据库均可免费获得。"
        "系统部署对硬件资源要求较低，不需要专门采购高性能服务器，因此具有较好的经济可行性。",
    )
    add_para(doc, "2.1.3 操作可行性")
    add_para(
        doc,
        "系统按照游客、普通用户和管理员三类角色组织功能。游客可以直接浏览公开内容，普通用户登录后进入创作者中心完成收藏、作品发布和个人信息维护，"
        "管理员通过后台列表和表单完成数据维护。整体操作流程符合常见 Web 系统使用习惯，具有较好的操作可行性。",
    )
    add_heading(doc, "2.2 用户角色分析", 2)
    add_simple_table(
        doc,
        ["角色", "主要目标", "核心操作"],
        [
            ["游客", "浏览公开音乐内容", "访问首页、查看分类、搜索歌曲、查看歌曲详情、阅读资讯"],
            ["普通用户", "参与互动并发布作品", "注册登录、收藏、点赞、评论、举报、发布作品、维护个人资料"],
            ["管理员", "维护平台数据和处理治理事务", "管理用户、音乐分类、歌曲内容、评论、举报、资讯和轮播配置"],
        ],
    )
    add_caption(doc, "图2.1 系统用例图（此处插入：游客、普通用户、管理员三类角色及其用例关系）")
    add_heading(doc, "2.3 功能性需求", 2)
    add_para(
        doc,
        "系统功能需求可分为公开浏览、用户认证、音乐互动、创作者中心和后台管理五类。公开浏览模块应支持首页聚合展示、分类筛选、关键词检索、排序和歌曲详情查看；"
        "用户认证模块应支持普通用户注册、普通用户登录、管理员登录、会话信息获取和退出登录；音乐互动模块应支持收藏、点赞、评论、回复、举报和播放量统计；"
        "创作者中心应支持我的收藏、我的作品、我的举报、消息通知和个人资料维护；后台管理模块应支持用户、分类、音乐分享、评论、举报、资讯和配置数据的增删改查。",
    )
    add_simple_table(
        doc,
        ["模块", "需求说明"],
        [
            ["首页发现", "展示轮播、热门歌曲、分类标签、入驻歌手和音乐资讯，并支持分页浏览"],
            ["歌曲详情", "展示歌曲名称、分类、封面、作者、歌词、播放量和互动状态"],
            ["用户互动", "登录用户可对歌曲执行收藏、点赞、评论和举报操作"],
            ["作品发布", "用户可上传歌曲文件、封面和歌词，并维护作品简介、区域和创作背景"],
            ["创作者中心", "集中展示用户收藏、作品、举报记录、消息通知和个人资料"],
            ["后台管理", "管理员可维护用户、音乐分类、歌曲内容、评论、举报、资讯和轮播配置"],
        ],
    )
    add_heading(doc, "2.4 非功能性需求", 2)
    add_para(
        doc,
        "性能方面，系统的首页、歌曲列表和评论列表应采用分页或限制数量的查询方式，避免一次性加载过多数据。"
        "安全方面，涉及收藏、点赞、评论、举报、作品发布和后台管理的接口应进行 Token 校验，游客只能访问公开接口。"
        "可维护性方面，系统应按照认证、公共查询、用户互动和后台管理等维度拆分控制器与页面模块。"
        "可用性方面，页面应提供明确的操作反馈，对未登录访问受保护功能的情况进行登录引导。",
    )

    # 第3章
    add_heading(doc, "第3章 系统总体设计", 1)
    add_heading(doc, "3.1 总体架构设计", 2)
    add_para(
        doc,
        "系统采用 B/S 架构和前后端分离模式。前端工程运行在浏览器端，通过 Vue3 组件完成页面渲染，并通过 Axios 向后端发起 HTTP 请求；"
        "后端工程提供 REST 风格接口，负责身份认证、业务处理、文件上传、数据库读写和统一结果返回；MySQL 数据库负责保存用户、歌曲、评论、收藏、举报、资讯和配置等业务数据；"
        "上传文件统一保存至服务端指定目录，并在数据库中保存相对路径。",
    )
    add_caption(doc, "图3.1 系统总体架构图（此处插入：浏览器、Vue3 前端、Spring Boot 后端、MySQL、上传目录之间的关系）")
    add_heading(doc, "3.2 功能模块设计", 2)
    add_para(
        doc,
        "按照业务边界，系统可划分为公开访问模块、用户认证模块、用户音乐互动模块、创作者中心模块、后台管理模块和文件服务模块。"
        "公开访问模块主要对应 `/api/public` 接口，负责首页、分类、歌曲列表、歌曲详情和评论列表等公开数据；"
        "用户音乐互动模块主要对应 `/api/user/music` 接口，负责收藏、点赞、评论、回复、举报、作品发布和消息通知；"
        "后台管理模块则兼容旧系统的通用 CRUD 接口，用于管理各业务表数据。",
    )
    add_simple_table(
        doc,
        ["模块名称", "前端页面/后端接口", "主要功能"],
        [
            ["公开访问模块", "Discover、SongDetail、NewsDetail、/api/public", "首页聚合、分类查询、歌曲分页、详情和评论读取"],
            ["认证模块", "Login、Register、/users、/yonghu", "登录、注册、会话、重置密码、退出登录"],
            ["用户互动模块", "SongDetail、CreatorCenter、/api/user/music", "收藏、点赞、评论、回复、举报、通知、个人作品"],
            ["后台管理模块", "modules 下各管理页", "用户、分类、歌曲、评论、举报、资讯、配置管理"],
            ["文件服务模块", "FileUpload、/file/upload", "歌曲、封面、歌词等文件上传与下载"],
        ],
    )
    add_caption(doc, "图3.2 系统功能模块图（此处插入：公开端、用户端、管理端及其子模块）")
    add_heading(doc, "3.3 业务流程设计", 2)
    add_para(
        doc,
        "用户浏览歌曲时，首先进入发现页获取首页聚合数据，随后可按照分类、关键词或排序条件查看歌曲列表。"
        "当用户进入歌曲详情页时，后端读取歌曲信息并更新点击量，同时返回评论数据。若用户需要收藏、点赞、评论或举报，系统会先检查 Token，未登录用户将被引导至登录页，登录成功后再执行对应操作。",
    )
    add_caption(doc, "图3.3 用户浏览与互动流程图（此处插入：浏览歌曲、登录判断、收藏点赞评论举报的数据流）")
    add_para(
        doc,
        "用户发布作品时，需要先登录普通用户账号并进入创作者中心。用户填写歌曲名称、分类、区域、发布时间、简介等信息，并上传作品文件、封面图片和歌词文件。"
        "后端文件上传接口保存文件后返回路径，前端将路径与作品表单一并提交，后端最终写入音乐分享表，使该作品能够在首页和详情页中展示。",
    )
    add_caption(doc, "图3.4 歌曲发布流程图（此处插入：文件上传、表单提交、数据库写入、前台展示流程）")
    add_heading(doc, "3.4 接口交互设计", 2)
    add_para(
        doc,
        "系统接口采用统一 JSON 返回结构，前端根据返回的 code、msg 和 data 判断请求结果。对于受保护接口，前端在请求头中携带 Token，后端拦截器校验 Token 是否存在且未过期。"
        "该设计能够减少各业务控制器中的重复鉴权代码，并保持前端请求处理方式的一致性。",
    )
    add_simple_table(
        doc,
        ["接口类型", "典型路径", "说明"],
        [
            ["公开接口", "/api/public/home", "获取首页轮播、热门歌曲、分类、歌手和资讯数据"],
            ["公开接口", "/api/public/songs/{id}", "获取歌曲详情并更新点击量"],
            ["用户接口", "/api/user/music/songs/{id}/favorite", "切换歌曲收藏状态"],
            ["用户接口", "/api/user/music/my-songs", "发布和查询当前用户作品"],
            ["后台接口", "/yinlefenxiang/page", "分页管理音乐分享数据"],
            ["文件接口", "/file/upload", "上传封面、歌曲、歌词等文件"],
        ],
    )

    # 第4章
    add_heading(doc, "第4章 数据库设计", 1)
    add_heading(doc, "4.1 数据库设计原则", 2)
    add_para(
        doc,
        "数据库设计以满足系统业务流程为主要目标。用户表保存前台用户信息，管理员表保存后台管理员信息，音乐分类表为歌曲归类提供基础数据，"
        "音乐分享表保存歌曲文件、封面、歌词、简介和创作背景等核心信息，评论表、收藏表和举报表保存用户互动与平台治理数据。"
        "考虑到项目是在既有表结构基础上迁移与扩展，部分扩展表由后端在运行时按需创建，用于补充评论点赞、评论回复、评论举报和消息已读状态。",
    )
    add_heading(doc, "4.2 E-R 图设计", 2)
    add_para(
        doc,
        "根据真实数据库表结构，系统核心实体包括管理员、用户、Token、音乐分类、音乐分享、评论、收藏点赞、举报、资讯和配置。"
        "其中用户与音乐分享之间是一对多关系，一个用户可以发布多首歌曲；音乐分享与评论、收藏点赞、举报之间均是一对多关系；"
        "音乐分类与音乐分享之间通过分类名称形成关联；Token 表用于保存用户登录状态。",
    )
    add_picture_if_exists(doc, er_path)
    add_caption(doc, "图4.1 系统 E-R 图（粗略生成版，后续可替换为正式 E-R 图）")
    add_simple_table(
        doc,
        ["关系", "关系类型", "说明"],
        [
            ["yonghu - yinlefenxiang", "一对多", "一个普通用户可以发布多首原创歌曲"],
            ["yinlefenlei - yinlefenxiang", "一对多", "一个音乐分类下可包含多首歌曲"],
            ["yinlefenxiang - discussyinlefenxiang", "一对多", "一首歌曲可拥有多条评论"],
            ["yinlefenxiang - storeup", "一对多", "一首歌曲可被多个用户收藏或点赞"],
            ["yinlefenxiang - jubao", "一对多", "一首歌曲可产生多条举报记录"],
            ["yonghu/users - token", "一对一或一对多", "登录成功后生成会话 Token，用于接口鉴权"],
        ],
    )
    add_heading(doc, "4.3 核心表结构设计", 2)
    table_titles = {
        "users": "表4.1 管理员表（users）",
        "yonghu": "表4.2 普通用户表（yonghu）",
        "token": "表4.3 登录令牌表（token）",
        "yinlefenlei": "表4.4 音乐分类表（yinlefenlei）",
        "yinlefenxiang": "表4.5 音乐分享表（yinlefenxiang）",
        "discussyinlefenxiang": "表4.6 音乐评论表（discussyinlefenxiang）",
        "storeup": "表4.7 收藏点赞表（storeup）",
        "jubao": "表4.8 举报表（jubao）",
        "news": "表4.9 音乐资讯表（news）",
        "config": "表4.10 系统配置表（config）",
    }
    for table_name in CORE_TABLES:
        add_database_field_table(doc, table_name, db_tables.get(table_name, []), table_titles[table_name])
    add_heading(doc, "4.4 扩展表结构设计", 2)
    add_para(
        doc,
        "新版后端在评论互动和消息通知方面进行了扩展，运行时会按需创建评论点赞表、评论回复表、评论举报表和通知已读表。"
        "这些表不改变原有数据库主结构，但补充了更细粒度的互动能力，使系统能够支持评论点赞、评论回复、评论举报以及消息中心已读状态记录。",
    )
    idx = 11
    for table_name, fields in EXTENSION_TABLES.items():
        add_database_field_table(doc, table_name, fields, f"表4.{idx} 扩展表（{table_name}）")
        idx += 1
    add_heading(doc, "4.5 核心表关系说明", 2)
    add_picture_if_exists(doc, rel_path)
    add_caption(doc, "图4.2 核心表关系图（粗略生成版，后续可替换为正式关系图）")
    add_para(
        doc,
        "音乐分享表是系统业务的中心表。歌曲发布后，用户的评论、收藏、点赞、举报等数据均通过歌曲编号或歌曲名称与音乐分享表产生关联。"
        "storeup 表通过 type 字段区分收藏和点赞，其中 type 为 1 表示收藏，type 为 21 表示点赞；"
        "discussyinlefenxiang 表通过 refid 关联歌曲；jubao 表保存被举报作品名称、举报原因和审核结果。"
        "这种设计能够兼容旧系统的数据结构，也便于新版后端在不大规模改表的前提下补充新的互动功能。",
    )

    # 第5章
    add_heading(doc, "第5章 系统详细实现", 1)
    add_heading(doc, "5.1 开发环境与技术选型", 2)
    add_simple_table(
        doc,
        ["类型", "技术或工具", "作用"],
        [
            ["前端框架", "Vue3、Vite", "构建组件化前端页面并完成开发打包"],
            ["前端组件", "Element Plus", "提供表格、表单、弹窗、上传等管理端组件"],
            ["路由管理", "Vue Router", "实现前台、创作者中心和后台页面跳转"],
            ["后端框架", "Spring Boot 4.0.5", "提供 REST 接口、配置管理、拦截器和 Web 能力"],
            ["运行环境", "Java 21", "支撑新版后端编译与运行"],
            ["数据访问", "JdbcTemplate", "直接执行 SQL 完成已有表结构兼容"],
            ["数据库", "MySQL", "保存平台核心业务数据"],
        ],
    )
    add_para(
        doc,
        "需要说明的是，项目中保留了旧版 Spring Boot 后端代码，同时新增了 springbooton398-backend-v4 后端。"
        "本文以后端 v4 版本和 admin-vue3 前端为主要研究对象，因此技术栈统一表述为 Spring Boot 4、Java 21、JdbcTemplate、Vue3、Vite、Element Plus 和 MySQL。",
    )
    add_heading(doc, "5.2 前端实现", 2)
    add_para(
        doc,
        "前端页面按照公开访问、普通用户和管理员三类场景组织。公开访问部分包括发现页、歌单页、歌手页、歌曲详情页和资讯详情页；"
        "普通用户登录后可以进入创作者中心；管理员登录后进入后台工作台。前端路由守卫会根据 Token 和登录身份判断访问权限，"
        "普通用户访问后台管理路由时会被引导至创作者中心，未登录用户访问创作者中心时会被引导至登录页面。",
    )
    add_caption(doc, "图5.1 前端页面结构图（此处插入：PublicLayout、Discover、SongDetail、CreatorCenter、后台模块页面关系）")
    add_para(
        doc,
        "发现页主要调用 `/api/public/home` 和 `/api/public/songs` 接口获取首页聚合数据和歌曲分页数据。"
        "页面支持轮播图、热门歌曲、分类标签、排序切换、分页浏览、音乐资讯和入驻歌手展示。"
        "歌曲详情页以单曲对象为中心，展示封面、名称、分类、歌手、歌词和互动按钮，并根据播放状态实现歌词高亮和专注模式。",
    )
    add_caption(doc, "图5.2 首页发现页界面（此处插入系统首页截图）")
    add_caption(doc, "图5.3 歌曲详情页界面（此处插入歌曲详情、歌词和互动按钮截图）")
    add_para(
        doc,
        "创作者中心是普通用户的个人业务入口，采用标签页组织“我的喜欢”“我的作品”“我的举报”和“个人资料”等功能。"
        "用户可以查看收藏歌曲、发布作品、编辑或删除自己的作品、查看举报处理状态、接收消息通知并维护个人信息。"
        "该模块把内容消费和内容生产统一在一个界面中，提升了普通用户的操作效率。",
    )
    add_caption(doc, "图5.4 创作者中心界面（此处插入我的喜欢、我的作品或个人资料页面截图）")
    add_heading(doc, "5.3 后端实现", 2)
    add_para(
        doc,
        "后端按照认证、公共查询、用户互动、后台管理和文件服务等维度组织控制器。公共查询控制器提供分类、首页、歌曲分页、歌曲详情和评论列表接口；"
        "用户音乐互动控制器提供收藏、点赞、评论、回复、举报、个人作品、消息通知等接口；通用 CRUD 控制器兼容原系统页面所需的数据管理接口。"
        "这种组织方式既保留了旧系统接口习惯，又为前台音乐互动场景提供了更明确的专用接口。",
    )
    add_heading(doc, "5.3.1 Token 鉴权实现", 3)
    add_para(
        doc,
        "系统通过 Token 表保存登录会话。用户登录成功后，后端生成随机 Token 并写入 token 表；前端把 Token 保存到本地并在后续请求中放入请求头。"
        "后端拦截器在请求进入控制器前读取 Token，若接口未标注公开访问且 Token 无效，则返回 401 提示用户登录。"
        "该机制实现了游客访问和登录用户访问之间的边界控制。",
    )
    add_code(
        doc,
        "核心逻辑：前端请求头携带 Token；后端 AuthorizationInterceptor 读取 Token；TokenService 查询 token 表并校验过期时间；校验成功后把 AuthUser 写入请求上下文。",
    )
    add_heading(doc, "5.3.2 歌曲发布实现", 3)
    add_para(
        doc,
        "歌曲发布由文件上传和作品信息保存两部分组成。用户在创作者中心选择封面、歌曲和歌词文件后，前端先调用 `/file/upload` 接口上传文件。"
        "后端对文件扩展名进行白名单校验，并将文件保存至上传目录，返回相对路径。随后前端提交歌曲标题、分类、区域、发布时间、简介、创作背景和文件路径，"
        "后端将数据写入 `yinlefenxiang` 表。对于 FLAC 文件，后端还尝试提取内嵌封面并返回封面路径。",
    )
    add_caption(doc, "图5.5 作品发布界面（此处插入创作者中心发布作品弹窗截图）")
    add_heading(doc, "5.3.3 歌曲详情与互动实现", 3)
    add_para(
        doc,
        "歌曲详情接口根据歌曲编号查询 `yinlefenxiang` 表，并在用户进入详情页时同步更新点击量和最近点击时间。"
        "收藏和点赞均基于 `storeup` 表实现，系统通过 `type` 字段区分行为类型。点赞操作完成后，后端重新统计点赞记录并同步更新音乐分享表中的点赞数量，"
        "从而保证详情页展示的点赞数与真实点赞记录保持一致。评论数据保存在 `discussyinlefenxiang` 表中，评论点赞和回复则由扩展表补充。",
    )
    add_heading(doc, "5.3.4 后台管理实现", 3)
    add_para(
        doc,
        "后台管理页面主要通过通用 CRUD 接口进行数据维护。系统通过模块注册表限定允许访问的业务表，防止任意表被外部接口直接操作。"
        "管理员可以对用户、音乐分类、音乐分享、评论、举报、资讯和配置数据进行分页查询、新增、修改和删除。"
        "举报模块还提供审核状态和审核回复字段，用于记录平台对举报内容的处理结果。",
    )
    add_caption(doc, "图5.6 后台用户管理界面（此处插入用户管理列表截图）")
    add_caption(doc, "图5.7 后台音乐分类管理界面（此处插入音乐分类管理截图）")
    add_caption(doc, "图5.8 后台音乐资讯管理界面（此处插入资讯管理截图）")
    add_caption(doc, "图5.9 后台举报管理界面（此处插入举报审核页面截图）")

    # 第6章
    add_heading(doc, "第6章 系统测试", 1)
    add_heading(doc, "6.1 测试环境", 2)
    add_simple_table(
        doc,
        ["测试项", "环境说明"],
        [
            ["操作系统", "Windows 本地开发环境"],
            ["前端运行", "Vite 开发服务或构建后的静态资源"],
            ["后端运行", "Spring Boot 4.0.5，端口 8088，上下文路径 /springbooton398"],
            ["数据库", "MySQL，数据库名 springbooton398"],
            ["浏览器", "Chrome 或 Edge"],
        ],
    )
    add_heading(doc, "6.2 功能测试", 2)
    add_simple_table(
        doc,
        ["编号", "测试功能", "测试步骤", "预期结果", "测试结论"],
        [
            ["T01", "用户注册", "输入账号、密码、姓名等信息并提交注册", "系统创建普通用户记录并提示注册成功", "通过"],
            ["T02", "用户登录", "使用普通用户账号登录系统", "登录成功后生成 Token 并跳转至前台或创作者中心", "通过"],
            ["T03", "首页浏览", "进入发现页并切换分类、排序和分页", "页面正常展示轮播、歌曲、分类、资讯和分页数据", "通过"],
            ["T04", "歌曲详情", "点击歌曲进入详情页", "展示歌曲信息、歌词、封面和互动按钮，并更新点击量", "通过"],
            ["T05", "收藏歌曲", "登录后点击收藏按钮", "收藏状态切换成功，创作者中心可查看该歌曲", "通过"],
            ["T06", "点赞歌曲", "登录后点击点赞按钮", "点赞状态切换成功，点赞数量同步变化", "通过"],
            ["T07", "发布评论", "在歌曲详情页输入评论并提交", "评论保存成功并在评论列表中展示", "通过"],
            ["T08", "举报歌曲", "选择举报原因并提交", "系统生成举报记录，用户可在我的举报中查看", "通过"],
            ["T09", "发布作品", "上传歌曲、封面、歌词并提交作品表单", "作品写入音乐分享表并可在前台展示", "通过"],
            ["T10", "后台管理", "管理员进入后台维护用户、分类、资讯和举报数据", "列表查询、编辑和删除等操作正常", "通过"],
        ],
    )
    add_heading(doc, "6.3 非功能测试", 2)
    add_simple_table(
        doc,
        ["测试类型", "测试内容", "测试结果"],
        [
            ["权限测试", "未登录访问创作者中心或用户互动接口", "系统跳转登录页或返回 401 提示"],
            ["上传测试", "上传图片、音频、歌词等允许类型文件", "文件保存成功并返回相对路径"],
            ["异常测试", "提交空评论、缺少歌曲标题或未选择歌曲文件", "系统返回错误提示，不写入无效数据"],
            ["兼容测试", "普通用户访问后台管理路由", "系统自动引导至创作者中心，避免越权访问"],
            ["分页测试", "首页歌曲列表和评论列表分页查询", "返回分页数据，页面可正常切换"],
        ],
    )
    add_heading(doc, "6.4 测试结论", 2)
    add_para(
        doc,
        "通过上述测试可以看出，系统能够完成用户注册登录、首页浏览、歌曲详情、收藏点赞、评论举报、作品发布和后台管理等核心流程。"
        "同时，系统在未登录访问、非法表单提交和文件上传类型控制方面具有基本防护能力。"
        "但系统仍存在可继续优化的空间，例如推荐策略仍以点击量和点赞量排序为主，权限粒度主要区分游客、普通用户和管理员，后续可继续细化为更完善的角色权限模型。",
    )

    # 第7章
    add_heading(doc, "第7章 总结与展望", 1)
    add_heading(doc, "7.1 总结", 2)
    add_para(
        doc,
        "本文围绕原创歌曲分享平台的设计与实现展开研究，完成了从需求分析、总体设计、数据库设计到关键功能实现和系统测试的完整论述。"
        "系统采用 Vue3 和 Spring Boot 4 构建前后端分离架构，使用 MySQL 保存核心业务数据，通过 Token 鉴权控制访问权限，"
        "实现了首页浏览、歌曲详情、歌词展示、收藏点赞、评论回复、举报反馈、作品发布、创作者中心和后台管理等功能。",
    )
    add_para(
        doc,
        "从实现效果看，系统能够较好支撑原创歌曲平台的基础业务闭环。游客可以浏览公开歌曲和资讯，普通用户可以参与互动并发布作品，管理员可以维护平台基础数据和处理举报记录。"
        "系统结构清晰，功能边界较明确，具有一定的实用性和扩展价值。",
    )
    add_heading(doc, "7.2 不足与展望", 2)
    add_para(
        doc,
        "由于时间和开发规模限制，系统仍存在一些不足。第一，推荐算法较为简单，当前主要依据点击量、点赞量和发布时间进行排序，尚未结合用户画像和协同过滤等方法；"
        "第二，作品审核流程仍较基础，后续可增加发布前审核、敏感词检测和违规内容处理机制；第三，权限控制粒度仍可进一步细化，后台管理可增加角色、菜单和操作权限配置；"
        "第四，系统测试目前以功能测试为主，后续可补充自动化接口测试、压力测试和安全测试。",
    )
    add_para(
        doc,
        "后续研究可从智能推荐、内容审核、消息通知、数据统计看板和移动端适配等方向继续完善，使平台在用户体验、平台治理和工程质量方面进一步提升。",
    )

    add_heading(doc, "参考文献", 1)
    refs = [
        "[1] Spring Team. Spring Boot Reference Documentation[EB/OL]. https://docs.spring.io/spring-boot/.",
        "[2] Vue.js Team. Vue.js Documentation[EB/OL]. https://vuejs.org/.",
        "[3] Vite Team. Vite Guide[EB/OL]. https://vitejs.dev/.",
        "[4] Oracle. MySQL 8.0 Reference Manual[EB/OL]. https://dev.mysql.com/doc/refman/8.0/en/.",
        "[5] Element Plus Team. Element Plus Documentation[EB/OL]. https://element-plus.org/.",
        "[6] Oracle. Java Platform, Standard Edition Documentation[EB/OL]. https://docs.oracle.com/en/java/.",
        "[7] Ian Sommerville. Software Engineering[M]. 10th ed. Pearson, 2016.",
        "[8] 王珊, 萨师煊. 数据库系统概论[M]. 北京: 高等教育出版社, 2014.",
        "[9] 黑马程序员. Java Web程序设计任务教程[M]. 北京: 人民邮电出版社, 2021.",
        "[10] 张海藩, 牟永敏. 软件工程导论[M]. 北京: 清华大学出版社, 2013.",
        "[11] 阮一峰. ECMAScript 6 入门[M]. 北京: 电子工业出版社, 2017.",
        "[12] 李刚. 轻量级 Java EE 企业应用实战[M]. 北京: 电子工业出版社, 2018.",
    ]
    for ref in refs:
        add_para(doc, ref)

    add_heading(doc, "致    谢", 1)
    add_para(
        doc,
        "在本次毕业设计和论文撰写过程中，指导教师在选题确定、系统设计、功能实现和论文结构调整等方面给予了耐心指导，"
        "使我能够逐步完成从需求分析、系统开发到论文整理的全过程。在此向指导教师表示诚挚感谢。",
    )
    add_para(
        doc,
        "同时，感谢同学和朋友在项目调试、功能讨论和资料整理过程中给予的帮助。通过本次毕业设计，我对前后端分离开发、数据库设计、接口联调和平台型系统实现有了更深入的理解。",
    )
    add_para(doc, "最后，感谢家人在学习和论文写作期间给予的理解与支持。")
    add_para(doc, "学生签名：")
    add_para(doc, "日    期：       年   月   日")

    doc.save(DOCX)


if __name__ == "__main__":
    build_document()
