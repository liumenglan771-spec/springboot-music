from __future__ import annotations

import shutil
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.shared import Pt
from docx.table import Table
from docx.text.paragraph import Paragraph


TARGET = Path("music.enhanced.template-structure.docx")
BACKUP = Path("music.enhanced.template-structure.before-chapter3-revision.docx")
OUTPUT = Path("music.enhanced.template-structure.chapter3-revised.docx")


TABLES = [
    (
        "admins",
        "管理员账号表",
        [
            ("id", "bigint(20)", "主键，自增", "管理员编号。"),
            ("username", "varchar(100)", "非空，唯一索引", "管理员登录账号。"),
            ("password", "varchar(100)", "非空", "管理员登录密码。"),
            ("role", "varchar(100)", "默认 admin", "管理员角色标识。"),
            ("addtime", "timestamp(0)", "默认当前时间", "账号创建时间。"),
        ],
    ),
    (
        "users",
        "普通用户表",
        [
            ("id", "bigint(20)", "主键，自增", "普通用户编号。"),
            ("addtime", "timestamp(0)", "默认当前时间", "用户创建时间。"),
            ("yonghuzhanghao", "varchar(200)", "非空，唯一索引", "用户登录账号。"),
            ("mima", "varchar(200)", "非空", "用户登录密码。"),
            ("yonghuxingming", "varchar(200)", "非空", "用户显示姓名。"),
            ("touxiang", "varchar(200)", "可空", "用户头像文件路径。"),
            ("xingbie", "varchar(200)", "可空", "用户性别。"),
            ("nianling", "varchar(200)", "可空", "用户年龄。"),
            ("lianxidianhua", "varchar(200)", "可空", "联系电话。"),
        ],
    ),
    (
        "auth_tokens",
        "登录令牌表",
        [
            ("id", "bigint(20)", "主键，自增", "令牌记录编号。"),
            ("userid", "bigint(20)", "非空", "登录用户编号。"),
            ("username", "varchar(100)", "非空", "登录账号。"),
            ("tablename", "varchar(100)", "可空", "账号来源表名。"),
            ("role", "varchar(100)", "可空", "用户角色名称。"),
            ("token", "varchar(200)", "非空，唯一索引", "登录访问令牌。"),
            ("addtime", "timestamp(0)", "默认当前时间", "令牌生成时间。"),
            ("expiratedtime", "timestamp(0)", "默认当前时间", "令牌过期时间。"),
        ],
    ),
    (
        "categories",
        "音乐分类表",
        [
            ("id", "bigint(20)", "主键，自增", "分类编号。"),
            ("addtime", "timestamp(0)", "默认当前时间", "分类创建时间。"),
            ("categories", "varchar(200)", "可空，唯一索引", "歌曲分类名称。"),
        ],
    ),
    (
        "songs",
        "歌曲作品表",
        [
            ("id", "bigint(20)", "主键，自增", "歌曲作品编号。"),
            ("addtime", "timestamp(0)", "默认当前时间", "作品创建时间。"),
            ("categories", "varchar(200)", "可空，普通索引", "歌曲分类名称。"),
            ("yinlemingcheng", "varchar(200)", "可空", "歌曲名称。"),
            ("yinleshipin", "varchar(200)", "可空", "歌曲音频或视频文件路径。"),
            ("quyu", "varchar(200)", "可空", "作品所属地区。"),
            ("shipinfengmian", "varchar(200)", "可空", "歌曲封面图片路径。"),
            ("fabushijian", "date", "可空", "作品发布时间。"),
            ("geci", "varchar(200)", "可空", "歌词文件路径。"),
            ("jianjie", "longtext", "可空", "歌曲简介。"),
            ("chuangzuobeijing", "longtext", "可空", "创作背景。"),
            ("yonghuzhanghao", "varchar(200)", "可空", "创作者账号。"),
            ("yonghuxingming", "varchar(200)", "可空", "创作者姓名。"),
            ("thumbsupnum", "int(11)", "默认 0", "歌曲点赞数量。"),
            ("crazilynum", "int(11)", "默认 0", "歌曲点踩数量。"),
            ("clicktime", "datetime(0)", "可空", "最近浏览时间。"),
            ("clicknum", "int(11)", "默认 0", "歌曲浏览数量。"),
            ("userid", "bigint(20)", "可空，普通索引", "创作者用户编号。"),
        ],
    ),
    (
        "articles",
        "音乐资讯表",
        [
            ("id", "bigint(20)", "主键，自增", "资讯编号。"),
            ("addtime", "timestamp(0)", "默认当前时间", "资讯发布时间。"),
            ("title", "varchar(200)", "非空", "资讯标题。"),
            ("introduction", "longtext", "可空", "资讯摘要。"),
            ("picture", "varchar(200)", "非空", "资讯封面图片路径。"),
            ("content", "longtext", "非空", "资讯正文内容。"),
        ],
    ),
    (
        "banners",
        "首页轮播图表",
        [
            ("id", "bigint(20)", "主键，自增", "轮播图编号。"),
            ("name", "varchar(100)", "非空", "轮播图名称或配置键。"),
            ("value", "varchar(255)", "可空", "轮播图资源路径。"),
        ],
    ),
    (
        "comments",
        "歌曲评论表",
        [
            ("id", "bigint(20)", "主键，自增", "评论编号。"),
            ("addtime", "timestamp(0)", "默认当前时间", "评论发表时间。"),
            ("refid", "bigint(20)", "非空，普通索引", "关联歌曲编号。"),
            ("userid", "bigint(20)", "非空，普通索引", "发表评论用户编号。"),
            ("nickname", "varchar(200)", "可空", "评论用户昵称。"),
            ("content", "longtext", "非空", "评论正文内容。"),
            ("reply", "longtext", "可空", "管理端回复内容。"),
        ],
    ),
    (
        "interactions",
        "收藏点赞行为表",
        [
            ("id", "bigint(20)", "主键，自增", "收藏或点赞记录编号。"),
            ("addtime", "timestamp(0)", "默认当前时间", "行为发生时间。"),
            ("userid", "bigint(20)", "非空，联合索引", "行为用户编号。"),
            ("refid", "bigint(20)", "可空，联合索引", "行为目标编号。"),
            ("tablename", "varchar(200)", "可空，联合索引", "行为目标表名。"),
            ("name", "varchar(200)", "非空", "目标名称。"),
            ("picture", "varchar(200)", "非空", "目标图片路径。"),
            ("type", "varchar(200)", "默认 1，联合索引", "行为类型，1 表示收藏，21 表示点赞。"),
            ("inteltype", "varchar(200)", "可空", "推荐类型保留字段。"),
        ],
    ),
    (
        "reports",
        "内容举报表",
        [
            ("id", "bigint(20)", "主键，自增", "举报记录编号。"),
            ("addtime", "timestamp(0)", "默认当前时间", "举报提交时间。"),
            ("yinlemingcheng", "varchar(200)", "可空", "被举报歌曲名称。"),
            ("fabushijian", "date", "可空", "被举报歌曲发布时间。"),
            ("shipinjianjie", "longtext", "可空", "被举报歌曲或评论摘要。"),
            ("yonghuzhanghao", "varchar(200)", "可空", "被举报内容所属用户账号。"),
            ("yonghuxingming", "varchar(200)", "可空", "被举报内容所属用户姓名。"),
            ("jubaoyuanyin", "varchar(200)", "可空", "举报原因。"),
            ("liyou", "longtext", "可空", "举报详细说明。"),
            ("sfsh", "varchar(200)", "默认 pending，普通索引", "审核状态。"),
            ("shhf", "longtext", "可空", "审核回复。"),
            ("thumbsupnum", "int(11)", "默认 0", "保留点赞数量。"),
            ("crazilynum", "int(11)", "默认 0", "保留点踩数量。"),
            ("clicknum", "int(11)", "默认 0", "保留浏览数量。"),
            ("userid", "bigint(20)", "可空", "被举报用户编号。"),
            ("reporterid", "bigint(20)", "可空", "举报人用户编号。"),
            ("reporttype", "varchar(50)", "默认 song", "举报目标类型，song 或 comment。"),
            ("songid", "bigint(20)", "可空，普通索引", "关联歌曲编号。"),
            ("commentid", "bigint(20)", "可空，普通索引", "关联评论编号。"),
        ],
    ),
    (
        "comment_likes",
        "评论点赞表",
        [
            ("id", "bigint(20)", "主键，自增", "评论点赞记录编号。"),
            ("comment_id", "bigint(20)", "非空，联合唯一", "被点赞评论编号。"),
            ("user_id", "bigint(20)", "非空，联合唯一", "点赞用户编号。"),
            ("addtime", "timestamp", "默认当前时间", "点赞时间。"),
        ],
    ),
    (
        "comment_replies",
        "评论回复表",
        [
            ("id", "bigint(20)", "主键，自增", "回复编号。"),
            ("comment_id", "bigint(20)", "非空，普通索引", "被回复评论编号。"),
            ("song_id", "bigint(20)", "非空", "评论所属歌曲编号。"),
            ("user_id", "bigint(20)", "非空", "回复用户编号。"),
            ("nickname", "varchar(200)", "可空", "回复用户昵称。"),
            ("content", "longtext", "非空", "回复正文内容。"),
            ("addtime", "timestamp", "默认当前时间", "回复时间。"),
        ],
    ),
    (
        "comment_reports",
        "评论举报明细表",
        [
            ("id", "bigint(20)", "主键，自增", "评论举报明细编号。"),
            ("comment_id", "bigint(20)", "非空，普通索引", "被举报评论编号。"),
            ("song_id", "bigint(20)", "非空，普通索引", "评论所属歌曲编号。"),
            ("comment_user_id", "bigint(20)", "非空", "被举报评论所属用户编号。"),
            ("reporter_id", "bigint(20)", "非空", "举报人用户编号。"),
            ("nickname", "varchar(200)", "可空", "被举报评论用户昵称。"),
            ("reason", "varchar(255)", "非空", "举报原因。"),
            ("content", "longtext", "可空", "被举报评论正文。"),
            ("addtime", "timestamp", "默认当前时间", "举报时间。"),
        ],
    ),
    (
        "notice_reads",
        "通知已读状态表",
        [
            ("id", "bigint(20)", "主键，自增", "已读记录编号。"),
            ("user_id", "bigint(20)", "非空，联合唯一", "接收通知的用户编号。"),
            ("notification_key", "varchar(255)", "非空，联合唯一", "通知唯一标识。"),
            ("addtime", "timestamp", "默认当前时间", "标记已读时间。"),
        ],
    ),
]


def iter_body_blocks(document):
    for child in document.element.body.iterchildren():
        if isinstance(child, CT_P):
            yield Paragraph(child, document)
        elif isinstance(child, CT_Tbl):
            yield Table(child, document)


def set_run_font(run, size_pt=12, bold=False):
    run.font.name = "宋体"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    run.font.size = Pt(size_pt)
    run.bold = bold


def format_paragraph(paragraph, font_size=12, bold=False, align=None):
    if align is not None:
        paragraph.alignment = align
    for run in paragraph.runs:
        set_run_font(run, font_size, bold)


def add_paragraph_before(anchor, document, text, style=None, align=None, font_size=12, bold=False):
    paragraph = document.add_paragraph(text, style=style)
    format_paragraph(paragraph, font_size=font_size, bold=bold, align=align)
    anchor.addprevious(paragraph._element)
    return paragraph


def set_cell_margins(cell, top=80, start=100, bottom=80, end=100):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin_name, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{margin_name}"))
        if node is None:
            node = OxmlElement(f"w:{margin_name}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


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
        element.set(qn("w:color"), "A6A6A6")


def apply_table_geometry(table, widths):
    table_width = sum(widths)
    tbl = table._tbl
    tbl_pr = tbl.tblPr

    tbl_w = tbl_pr.first_child_found_in("w:tblW")
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:type"), "dxa")
    tbl_w.set(qn("w:w"), str(table_width))

    tbl_layout = tbl_pr.first_child_found_in("w:tblLayout")
    if tbl_layout is None:
        tbl_layout = OxmlElement("w:tblLayout")
        tbl_pr.append(tbl_layout)
    tbl_layout.set(qn("w:type"), "fixed")

    for grid in list(tbl.findall(qn("w:tblGrid"))):
        tbl.remove(grid)
    tbl_grid = OxmlElement("w:tblGrid")
    for width in widths:
        grid_col = OxmlElement("w:gridCol")
        grid_col.set(qn("w:w"), str(width))
        tbl_grid.append(grid_col)
    tbl.insert(1, tbl_grid)

    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.first_child_found_in("w:tcW")
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:type"), "dxa")
            tc_w.set(qn("w:w"), str(widths[idx]))


def shade_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.first_child_found_in("w:shd")
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def mark_header_repeat(row):
    tr_pr = row._tr.get_or_add_trPr()
    header = OxmlElement("w:tblHeader")
    header.set(qn("w:val"), "true")
    tr_pr.append(header)


def format_cell(cell, header=False):
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    set_cell_margins(cell)
    for paragraph in cell.paragraphs:
        paragraph.paragraph_format.space_before = Pt(0)
        paragraph.paragraph_format.space_after = Pt(0)
        paragraph.paragraph_format.line_spacing = 1.0
        if header:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in paragraph.runs:
            set_run_font(run, 9.5, bold=header)
    if header:
        shade_cell(cell, "F2F2F2")


def add_schema_table_before(anchor, document, rows):
    table = document.add_table(rows=1, cols=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    try:
        table.style = "Table Grid"
    except KeyError:
        pass
    headers = ["字段名", "数据类型", "约束", "字段说明"]
    for idx, value in enumerate(headers):
        table.rows[0].cells[idx].text = value
        format_cell(table.rows[0].cells[idx], header=True)
    mark_header_repeat(table.rows[0])
    for row_data in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row_data):
            cells[idx].text = value
            format_cell(cells[idx], header=False)
            if idx in (1, 2):
                for paragraph in cells[idx].paragraphs:
                    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    apply_table_geometry(table, [1900, 1800, 2450, 3034])
    set_table_borders(table)
    anchor.addprevious(table._element)
    return table


def remove_chapter_three(document):
    blocks = list(iter_body_blocks(document))
    ch3 = None
    ch4 = None
    for idx, block in enumerate(blocks):
        if not isinstance(block, Paragraph):
            continue
        text = block.text
        if text.startswith("\u7b2c") and "3" in text and "\u6570\u636e\u5e93" in text:
            ch3 = idx
        elif ch3 is not None and text.startswith("\u7b2c") and "4" in text:
            ch4 = idx
            break
    if ch3 is None or ch4 is None:
        raise RuntimeError("Could not locate Chapter 3 boundaries.")
    anchor = blocks[ch4]._element
    for block in blocks[ch3:ch4]:
        block._element.getparent().remove(block._element)
    return anchor


def insert_new_chapter_three(document, anchor):
    add_paragraph_before(anchor, document, "第 3 章 数据库设计", style="Heading 1")
    add_paragraph_before(anchor, document, "3.1 数据库设计概述", style="Heading 2")
    add_paragraph_before(
        anchor,
        document,
        "本系统采用 MySQL 作为数据持久化存储，数据库设计以项目根目录下的 db.sql 和服务端实际访问逻辑为依据。"
        "当前项目实际使用的数据表共 14 张，分别为 admins、users、auth_tokens、categories、songs、articles、banners、"
        "comments、interactions、reports、comment_likes、comment_replies、comment_reports 和 notice_reads。"
        "这些表共同支撑管理员登录、普通用户注册登录、原创歌曲发布、分类筛选、资讯展示、首页轮播、评论交流、收藏点赞、举报审核以及通知已读状态记录等业务。",
    )
    add_paragraph_before(
        anchor,
        document,
        "数据库结构围绕歌曲作品表 songs 展开。users 表保存前台普通用户资料，admins 表保存后台管理员账号，auth_tokens 表保存登录令牌。"
        "categories 表为歌曲提供分类维度，songs 表保存歌曲文件路径、封面、歌词、简介、创作背景和创作者信息。"
        "comments、interactions、reports 以及 comment_likes、comment_replies、comment_reports、notice_reads 等表则记录用户围绕作品产生的互动行为和平台治理数据。",
    )
    add_paragraph_before(anchor, document, "3.2 数据关系设计", style="Heading 2")
    add_paragraph_before(
        anchor,
        document,
        "从数据关系看，普通用户与歌曲作品之间是一对多关系，一个用户可以发布多首歌曲，songs.userid 记录创作者编号。"
        "音乐分类与歌曲作品之间通过 categories.categories 和 songs.categories 形成分类对应关系。歌曲与评论之间是一对多关系，"
        "comments.refid 指向歌曲编号；评论点赞、评论回复和评论举报分别通过 comment_id 继续关联到 comments 表。"
        "收藏和歌曲点赞统一保存在 interactions 表中，系统通过 userid、refid、tablename 和 type 区分具体行为，其中 type 为 1 表示收藏，type 为 21 表示点赞。",
    )
    add_paragraph_before(
        anchor,
        document,
        "举报业务由 reports 和 comment_reports 共同支撑。reports 表保存管理端需要审核的统一举报记录，reporttype 用于区分歌曲举报和评论举报，"
        "songid、commentid、userid、reporterid 分别记录目标歌曲、目标评论、被举报用户和举报人。notice_reads 表不保存通知正文，而是保存用户已读过的通知标识，"
        "通知内容由服务端根据评论、回复、收藏、点赞和举报等数据动态聚合。当前 SQL 主要通过主键、唯一索引和普通索引保证查询效率与数据唯一性，业务关联由服务端接口逻辑进行约束。",
    )
    add_paragraph_before(anchor, document, "3.3 数据表结构设计", style="Heading 2")
    add_paragraph_before(
        anchor,
        document,
        "本节按照当前项目实际表名列出全部数据表结构。字段名称、数据类型和约束均依据 db.sql 以及服务端运行时访问逻辑整理，确保论文中的数据库设计与项目实现一致。",
    )

    for number, (table_name, title, rows) in enumerate(TABLES, start=1):
        caption = add_paragraph_before(
            anchor,
            document,
            f"表3.{number} {title}（{table_name}）",
            align=WD_ALIGN_PARAGRAPH.CENTER,
            font_size=10.5,
            bold=True,
        )
        caption.paragraph_format.keep_with_next = True
        add_schema_table_before(anchor, document, rows)
        spacer = add_paragraph_before(anchor, document, "")
        spacer.paragraph_format.space_after = Pt(4)

    add_paragraph_before(anchor, document, "3.4 数据完整性与业务一致性说明", style="Heading 2")
    add_paragraph_before(
        anchor,
        document,
        "综上，第三章所列 14 张表覆盖了本项目当前实际使用的全部数据库表。基础账号类数据由 admins、users 和 auth_tokens 维护；"
        "音乐内容类数据由 categories、songs、articles 和 banners 维护；互动治理类数据由 comments、interactions、reports、"
        "comment_likes、comment_replies、comment_reports 和 notice_reads 维护。"
        "各表之间虽然未在 SQL 中大量声明外键，但服务端在发布作品、发表评论、收藏点赞、提交举报、回复评论和标记通知已读时均会按照业务主键进行校验和写入，"
        "能够满足原创歌曲分享平台在数据查询、数据维护和用户互动方面的实际运行需求。",
    )


def main():
    if not TARGET.exists():
        raise FileNotFoundError(TARGET)
    if not BACKUP.exists():
        shutil.copy2(TARGET, BACKUP)

    document = Document(TARGET)
    anchor = remove_chapter_three(document)
    insert_new_chapter_three(document, anchor)
    try:
        document.save(TARGET)
        output_path = TARGET
    except PermissionError:
        document.save(OUTPUT)
        output_path = OUTPUT
        print(f"Target is locked; saved revised copy to {OUTPUT}")
    print(f"Revised Chapter 3 in {output_path}")
    print(f"Backup: {BACKUP}")
    print(f"Tables covered: {', '.join(name for name, _, _ in TABLES)}")


if __name__ == "__main__":
    main()
