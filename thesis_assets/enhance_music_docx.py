from pathlib import Path
import shutil
import math

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


ROOT = Path(r"E:\javaCode\springbooton398")
DOCX = ROOT / "music.docx"
OUTPUT = ROOT / "music.enhanced.docx"
BACKUP = ROOT / "music.before-abstract-onward-enhance.docx"
ASSETS = ROOT / "thesis_assets"


def pick_font(candidates):
    for item in candidates:
        if Path(item).exists():
            return item
    return None


FONT_HEI = pick_font([
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\simsun.ttc",
])
FONT_SONG = pick_font([
    r"C:\Windows\Fonts\simsun.ttc",
    r"C:\Windows\Fonts\msyh.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
])


def font(size, bold=False):
    path = FONT_HEI if bold else FONT_SONG
    return ImageFont.truetype(path, size) if path else ImageFont.load_default()


def text_w(draw, text, fnt):
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0]


def center_text(draw, box, text, fnt, fill):
    x1, y1, x2, y2 = box
    lines = text.split("\n")
    line_h = fnt.size + 8
    top = y1 + (y2 - y1 - line_h * len(lines)) / 2
    for i, line in enumerate(lines):
        draw.text((x1 + (x2 - x1 - text_w(draw, line, fnt)) / 2, top + i * line_h), line, font=fnt, fill=fill)


def box(draw, xy, title, body="", fill=(255, 255, 255), outline=(66, 104, 135)):
    draw.rounded_rectangle(xy, radius=18, fill=fill, outline=outline, width=3)
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle((x1, y1, x2, y1 + 48), radius=18, fill=(43, 114, 178), outline=(43, 114, 178))
    draw.rectangle((x1, y1 + 30, x2, y1 + 48), fill=(43, 114, 178))
    center_text(draw, (x1, y1, x2, y1 + 48), title, font(22, True), "white")
    if body:
        y = y1 + 62
        for line in body.split("\n"):
            draw.text((x1 + 18, y), line, font=font(18), fill=(34, 52, 68))
            y += 28


def arrow(draw, start, end, label=""):
    draw.line((start, end), fill=(55, 80, 101), width=4)
    x1, y1 = start
    x2, y2 = end
    ang = math.atan2(y2 - y1, x2 - x1)
    size = 15
    pts = [
        (x2, y2),
        (x2 - size * math.cos(ang - .45), y2 - size * math.sin(ang - .45)),
        (x2 - size * math.cos(ang + .45), y2 - size * math.sin(ang + .45)),
    ]
    draw.polygon(pts, fill=(55, 80, 101))
    if label:
        draw.text(((x1 + x2) / 2 - text_w(draw, label, font(17)) / 2, (y1 + y2) / 2 - 26), label, font=font(17), fill=(48, 65, 79))


def make_use_case(path):
    img = Image.new("RGB", (1500, 880), (247, 250, 252))
    d = ImageDraw.Draw(img)
    d.text((565, 34), "系统用例图", font=font(36, True), fill=(24, 48, 70))
    d.rounded_rectangle((270, 115, 1225, 760), radius=28, fill=(255, 255, 255), outline=(180, 197, 211), width=3)
    actors = [("游客", 95, 190), ("普通用户", 95, 500), ("管理员", 1290, 360)]
    for name, x, y in actors:
        d.ellipse((x + 35, y, x + 82, y + 47), outline=(45, 86, 120), width=4)
        d.line((x + 58, y + 47, x + 58, y + 130), fill=(45, 86, 120), width=4)
        d.line((x + 18, y + 80, x + 98, y + 80), fill=(45, 86, 120), width=4)
        d.line((x + 58, y + 130, x + 24, y + 185), fill=(45, 86, 120), width=4)
        d.line((x + 58, y + 130, x + 92, y + 185), fill=(45, 86, 120), width=4)
        d.text((x + 16, y + 198), name, font=font(23, True), fill=(24, 48, 70))
    cases = [
        ("浏览首页", 430, 220), ("搜索筛选", 730, 220), ("查看详情", 1030, 220),
        ("注册登录", 430, 380), ("收藏点赞评论", 730, 380), ("举报内容", 1030, 380),
        ("发布作品", 430, 545), ("个人中心", 730, 545), ("消息通知", 1030, 545),
        ("后台管理", 560, 690), ("举报审核", 850, 690),
    ]
    for name, x, y in cases:
        d.ellipse((x - 92, y - 40, x + 92, y + 40), fill=(236, 247, 255), outline=(70, 129, 174), width=3)
        center_text(d, (x - 92, y - 40, x + 92, y + 40), name, font(20), (30, 61, 84))
    for target in [(430, 220), (730, 220), (1030, 220), (430, 380)]:
        arrow(d, (250, 305), target)
    for target in [(430, 380), (730, 380), (1030, 380), (430, 545), (730, 545), (1030, 545)]:
        arrow(d, (250, 615), target)
    for target in [(560, 690), (850, 690), (430, 380)]:
        arrow(d, (1285, 505), target)
    img.save(path)


def make_arch(path):
    img = Image.new("RGB", (1500, 820), (247, 250, 252))
    d = ImageDraw.Draw(img)
    d.text((580, 34), "系统总体架构图", font=font(34, True), fill=(24, 48, 70))
    box(d, (70, 270, 320, 430), "浏览器用户层", "游客\n普通用户\n管理员", (240, 248, 255))
    box(d, (420, 170, 760, 460), "Vue3 前端", "PublicLayout / Discover\nSongDetail / CreatorCenter\n后台 modules 列表页\nAxios 调用接口", (255, 250, 237))
    box(d, (870, 150, 1285, 470), "Spring Boot 4 后端", "认证与 Token 拦截\n公开音乐查询\n用户互动与作品发布\n通用 CRUD / 文件上传", (239, 250, 245))
    box(d, (445, 580, 760, 735), "MySQL 数据库", "用户、作品、评论\n收藏、举报、资讯、配置", (249, 244, 255))
    box(d, (925, 585, 1240, 735), "upload 资源目录", "音频/视频\n封面图片\n歌词文件", (255, 246, 246))
    arrow(d, (320, 350), (420, 315), "HTTP")
    arrow(d, (760, 315), (870, 315), "REST JSON")
    arrow(d, (1030, 470), (700, 580), "SQL")
    arrow(d, (1070, 470), (1080, 585), "文件读写")
    d.text((115, 760), "前端开发端口 8081，后端端口 8088，构建后静态资源输出到后端 static/app。", font=font(19), fill=(76, 91, 105))
    img.save(path)


def make_flow(path, title="核心业务流程图"):
    img = Image.new("RGB", (1500, 780), (247, 250, 252))
    d = ImageDraw.Draw(img)
    d.text((600, 35), title, font=font(34, True), fill=(24, 48, 70))
    steps = [
        ("访问首页", "读取轮播、热门歌曲、分类和资讯", 90, 170),
        ("筛选歌曲", "关键词、分类、区域和排序", 395, 170),
        ("查看详情", "查询歌曲并更新点击量", 700, 170),
        ("登录判断", "互动操作需要 Token", 1005, 170),
        ("互动/发布", "收藏、点赞、评论、举报、发布作品", 395, 470),
        ("数据入库", "写入 storeup、discuss、jubao 等表", 700, 470),
        ("后台治理", "管理员审核举报并维护数据", 1005, 470),
    ]
    for name, desc, x, y in steps:
        box(d, (x, y, x + 235, y + 130), name, desc, (255, 255, 255))
    arrow(d, (325, 235), (395, 235))
    arrow(d, (630, 235), (700, 235))
    arrow(d, (935, 235), (1005, 235))
    arrow(d, (1120, 300), (515, 470), "已登录")
    arrow(d, (630, 535), (700, 535))
    arrow(d, (935, 535), (1005, 535))
    img.save(path)


def make_er(path):
    img = Image.new("RGB", (1650, 1080), (247, 250, 252))
    d = ImageDraw.Draw(img)
    d.text((690, 30), "数据库 E-R 图", font=font(34, True), fill=(24, 48, 70))
    box(d, (650, 380, 990, 620), "音乐分享 yinlefenxiang", "PK id\n音乐名称/分类/区域\n作品文件/封面/歌词\n简介/创作背景\nuserid/clicknum/thumbsupnum", (255, 255, 255))
    box(d, (80, 350, 370, 560), "普通用户 yonghu", "PK id\n账号/密码/姓名\n头像/性别/年龄/电话", (240, 248, 255))
    box(d, (80, 90, 350, 250), "管理员 users", "PK id\nusername/password\nrole/addtime", (240, 248, 255))
    box(d, (635, 90, 940, 250), "登录令牌 token", "userid/username\ntablename/role\ntoken/过期时间", (255, 250, 237))
    box(d, (1210, 115, 1510, 275), "音乐分类 yinlefenlei", "PK id\n分类名称\n创建时间", (239, 250, 245))
    box(d, (1210, 365, 1535, 575), "评论 discussyinlefenxiang", "refid -> 歌曲\nuserid -> 用户\ncontent/reply/addtime", (239, 250, 245))
    box(d, (80, 730, 395, 925), "收藏点赞 storeup", "userid -> 用户\nrefid -> 歌曲\ntype=1/21/22\nname/picture", (249, 244, 255))
    box(d, (650, 745, 990, 970), "举报 jubao", "songid/commentid\nreporterid/userid\n原因/理由\n审核状态/回复", (255, 246, 246))
    box(d, (1190, 720, 1540, 990), "评论扩展与通知", "music_comment_like\nmusic_comment_reply\nmusic_comment_report\nmusic_notification_read", (255, 255, 255))
    arrow(d, (370, 455), (650, 485), "1:N 发布")
    arrow(d, (1210, 205), (990, 435), "1:N 分类")
    arrow(d, (990, 485), (1210, 470), "1:N 评论")
    arrow(d, (370, 815), (650, 600), "N:M 收藏/点赞")
    arrow(d, (370, 525), (650, 840), "举报")
    arrow(d, (990, 870), (1190, 850), "扩展互动")
    arrow(d, (790, 250), (815, 380), "鉴权")
    img.save(path)


def make_rel(path):
    img = Image.new("RGB", (1500, 820), (247, 250, 252))
    d = ImageDraw.Draw(img)
    d.text((575, 35), "核心表关系图", font=font(34, True), fill=(24, 48, 70))
    rows = [
        ("身份链", ["users", "yonghu", "token", "Token 拦截器"], "管理员和普通用户登录后写入 token，受保护接口据此识别身份。"),
        ("内容链", ["yinlefenlei", "yinlefenxiang", "news", "config"], "分类驱动作品归类，作品表是中心表，资讯和配置支撑首页内容。"),
        ("互动链", ["storeup", "discussyinlefenxiang", "jubao", "后台审核"], "收藏、点赞、评论和举报围绕作品展开，管理员完成治理闭环。"),
        ("扩展链", ["comment_like", "comment_reply", "comment_report", "notification_read"], "扩展表补充评论点赞、回复、评论举报和通知已读状态。"),
    ]
    y = 120
    for title, nodes, note in rows:
        d.rounded_rectangle((80, y, 1420, y + 140), radius=20, fill=(255, 255, 255), outline=(185, 200, 212), width=2)
        d.text((110, y + 20), title, font=font(22, True), fill=(30, 62, 86))
        x = 320
        last = None
        for node in nodes:
            d.rounded_rectangle((x, y + 28, x + 190, y + 78), radius=22, fill=(235, 246, 255), outline=(80, 125, 160), width=2)
            center_text(d, (x, y + 28, x + 190, y + 78), node, font(17), (35, 60, 80))
            if last:
                arrow(d, (last + 190, y + 53), (x, y + 53))
            last = x
            x += 245
        d.text((320, y + 98), note, font=font(17), fill=(74, 88, 101))
        y += 170
    img.save(path)


def set_run(run, size=9, bold=False, east="宋体"):
    run.font.name = "Times New Roman"
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), east)
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor(0, 0, 0)


def cell_text(cell, text, bold=False, size=8, center=False):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run(str(text))
    set_run(run, size=size, bold=bold)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def shade(cell, fill="EAF2F8"):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def margins(cell):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for name, value in [("top", 80), ("bottom", 80), ("start", 100), ("end", 100)]:
        node = tc_mar.find(qn(f"w:{name}"))
        if node is None:
            node = OxmlElement(f"w:{name}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def table_geometry(table, usable_dxa, weights):
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    widths = [int(usable_dxa * w / sum(weights)) for w in weights]
    widths[-1] += usable_dxa - sum(widths)
    tbl = table._tbl
    pr = tbl.tblPr
    tbl_w = pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(sum(widths)))
    tbl_w.set(qn("w:type"), "dxa")
    layout = pr.find(qn("w:tblLayout"))
    if layout is None:
        layout = OxmlElement("w:tblLayout")
        pr.append(layout)
    layout.set(qn("w:type"), "fixed")
    grid = tbl.tblGrid
    if grid is None:
        grid = OxmlElement("w:tblGrid")
        tbl.insert(0, grid)
    for child in list(grid):
        grid.remove(child)
    for w in widths:
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(w))
        grid.append(gc)
    for row in table.rows:
        for i, cell in enumerate(row.cells):
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.find(qn("w:tcW"))
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(widths[i]))
            tc_w.set(qn("w:type"), "dxa")
            margins(cell)


def rebuild_table(table, headers, rows, usable_dxa, weights, font_size=7.6):
    while len(table.columns) < len(headers):
        table.add_column(Inches(1))
    for tr in list(table._tbl.tr_lst)[1:]:
        table._tbl.remove(tr)
    for i, header in enumerate(headers):
        cell_text(table.rows[0].cells[i], header, bold=True, size=font_size, center=True)
        shade(table.rows[0].cells[i])
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cell_text(cells[i], value, size=font_size, center=i < 2 and len(str(value)) < 18)
    table_geometry(table, usable_dxa, weights)


def normalize_existing_table(table, usable_dxa, weights, font_size=8):
    for r_idx, row in enumerate(table.rows):
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(0)
                for run in p.runs:
                    set_run(run, size=font_size, bold=(r_idx == 0))
            if r_idx == 0:
                shade(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            margins(cell)
    table_geometry(table, usable_dxa, weights)


def set_caption(p, text):
    p.text = ""
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    set_run(r, size=10.5, bold=True, east="黑体")


def insert_picture_before(paragraph, image_path, width_inches):
    new_p = OxmlElement("w:p")
    paragraph._p.addprevious(new_p)
    from docx.text.paragraph import Paragraph
    p = Paragraph(new_p, paragraph._parent)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(image_path), width=Inches(width_inches))


def replace_text_after_abstract(doc, old, new):
    after_abstract = False
    for p in doc.paragraphs:
        compact = p.text.strip().replace(" ", "")
        if compact == "摘要":
            after_abstract = True
        if after_abstract and old in p.text:
            p.text = p.text.replace(old, new)
            for run in p.runs:
                set_run(run, size=12)


def main():
    if not BACKUP.exists():
        shutil.copy2(DOCX, BACKUP)

    figs = {
        "图2.1": ASSETS / "fig_2_1_use_case_formal.png",
        "图3.1": ASSETS / "fig_3_1_architecture_formal.png",
        "图3.2": ASSETS / "fig_2_1_function.png",
        "图3.3": ASSETS / "fig_3_2_business_flow_formal.png",
        "图3.4": ASSETS / "fig_3_2_business_flow_formal.png",
        "图4.1": ASSETS / "fig_4_1_er_formal.png",
        "图4.2": ASSETS / "fig_4_2_table_relations_formal.png",
        "图5.1": ASSETS / "fig_5_1_home.png",
        "图5.2": ASSETS / "fig_5_3_1_detail.png",
        "图5.3": ASSETS / "fig_5_3_2_creator.png",
        "图5.6": ASSETS / "fig_5_2_1_admin_user.png",
        "图5.7": ASSETS / "fig_5_2_2_admin_category.png",
        "图5.8": ASSETS / "fig_5_2_3_admin_news.png",
        "图5.9": ASSETS / "fig_5_4_admin.png",
    }
    make_use_case(figs["图2.1"])
    make_arch(figs["图3.1"])
    make_flow(figs["图3.3"])
    make_er(figs["图4.1"])
    make_rel(figs["图4.2"])

    doc = Document(DOCX)
    body = doc._body._element
    children = list(body)
    abstract_idx = None
    for i, child in enumerate(children):
        if child.tag == qn("w:p"):
            text = "".join(n.text for n in child.iter() if n.tag == qn("w:t") and n.text).strip().replace(" ", "")
            if text == "摘要":
                abstract_idx = i
                break
    if abstract_idx is None:
        raise RuntimeError("未找到摘要，停止处理。")
    before_xml = [c.xml for c in list(body)[:abstract_idx]]

    section = doc.sections[-1]
    usable_dxa = int((section.page_width - section.left_margin - section.right_margin) / 635)
    usable_inches = (section.page_width - section.left_margin - section.right_margin) / 914400
    width_inches = min(usable_inches, 6.1)

    replace_text_after_abstract(doc, "【正文关键重点扩写版】", "")
    replace_text_after_abstract(
        doc,
        "当前文档中的 E-R 图和核心表关系图为粗略生成版，后续可使用 Visio、ProcessOn、draw.io 或 PowerDesigner 重新绘制。",
        "当前文档已依据项目真实表结构重新绘制 E-R 图和核心表关系图，后续如需提交学校最终版，可继续使用 Visio、ProcessOn、draw.io 等工具进行等比例美化。",
    )
    replace_text_after_abstract(
        doc,
        "当前举报表没有直接保存被举报歌曲 id，而是通过作品名称等字段记录快照信息。",
        "当前举报表在原始字段基础上由新版后端补充 reporterid、reporttype、songid、commentid 等字段，既保留作品快照信息，也便于追踪举报对象。",
    )

    for p in doc.paragraphs:
        txt = p.text.strip()
        if not txt.startswith("图"):
            continue
        key = txt[:4]
        image = figs.get(key)
        if image and image.exists() and ("此处插入" in txt or "粗略生成版" in txt or "后续可替换" in txt):
            insert_picture_before(p, image, width_inches)
            clean = txt.split("（", 1)[0]
            set_caption(p, clean)

    relation_rows = [
        ["yonghu - yinlefenxiang", "一对多", "yonghu.id -> yinlefenxiang.userid", "一个普通用户可以发布多首原创歌曲，创作者中心按 userid 查询本人作品。"],
        ["yinlefenlei - yinlefenxiang", "一对多逻辑关系", "yinlefenlei.yinlefenlei -> yinlefenxiang.yinlefenlei", "分类名称驱动首页筛选和作品发布下拉选项，当前兼容旧表结构未使用分类 id 外键。"],
        ["yinlefenxiang - discussyinlefenxiang", "一对多", "yinlefenxiang.id -> discussyinlefenxiang.refid", "一首歌曲可以拥有多条评论，详情页按 refid 倒序读取评论列表。"],
        ["yonghu - discussyinlefenxiang", "一对多", "yonghu.id -> discussyinlefenxiang.userid", "一个用户可以发布多条评论，评论区展示 nickname。"],
        ["yinlefenxiang - storeup", "一对多", "yinlefenxiang.id -> storeup.refid，tablename=yinlefenxiang", "收藏、点赞、点踩共用 storeup 表，通过 type 区分行为类型。"],
        ["yonghu - storeup", "一对多", "yonghu.id -> storeup.userid", "一个用户可以收藏或点赞多首歌曲，创作者中心据此展示我的收藏。"],
        ["yinlefenxiang - jubao", "一对多", "yinlefenxiang.id -> jubao.songid", "用户可以举报歌曲，后台保存审核状态和审核回复。"],
        ["discussyinlefenxiang - 扩展评论表", "一对多", "comment_id / song_id / user_id", "评论点赞、回复、评论举报由扩展表承担，增强评论区互动能力。"],
        ["yonghu - music_notification_read", "一对多", "yonghu.id -> music_notification_read.user_id", "普通用户在创作者中心查看通知后，系统记录已读状态。"],
    ]
    rebuild_table(doc.tables[6], ["关系", "关系类型", "关联字段", "业务说明"], relation_rows, usable_dxa, [2, 1.35, 3.0, 3.65], 7.6)

    headers = ["字段名称", "数据类型", "约束/默认值", "字段说明", "业务用途"]
    schemas = [
        [["id","bigint(20)","主键，自增","管理员编号","标识后台管理员"],["username","varchar(100)","非空","用户名","管理员登录账号"],["password","varchar(100)","非空","密码","管理员登录校验"],["role","varchar(100)","默认“管理员”","角色","写入 Token 并区分后台身份"],["addtime","timestamp(0)","默认当前时间","新增时间","记录账号创建时间"]],
        [["id","bigint(20)","主键，自增","用户编号","关联作品、评论、收藏、举报等数据"],["addtime","timestamp(0)","默认当前时间","创建时间","记录注册时间"],["yonghuzhanghao","varchar(200)","非空，唯一索引","用户账号","普通用户登录名和作品发布者账号"],["mima","varchar(200)","非空","密码","普通用户登录校验"],["yonghuxingming","varchar(200)","非空","用户姓名","歌曲发布者和评论昵称展示"],["touxiang","varchar(200)","可空","头像路径","个人中心头像展示"],["xingbie","varchar(200)","可空","性别","个人资料字段"],["nianling","varchar(200)","可空","年龄","个人资料字段"],["lianxidianhua","varchar(200)","可空","联系电话","个人资料补充字段"]],
        [["id","bigint(20)","主键，自增","令牌编号","标识一次登录会话"],["userid","bigint(20)","非空","用户编号","指向 users 或 yonghu"],["username","varchar(100)","非空","用户名","保存登录账号"],["tablename","varchar(100)","可空","表名","区分 users 与 yonghu"],["role","varchar(100)","可空","角色","保存管理员或用户角色"],["token","varchar(200)","非空","令牌值","前端请求受保护接口时携带"],["addtime","timestamp(0)","默认当前时间","新增时间","记录令牌生成时间"],["expiratedtime","timestamp(0)","默认当前时间","过期时间","控制会话有效期"]],
        [["id","bigint(20)","主键，自增","分类编号","后台维护分类记录"],["addtime","timestamp(0)","默认当前时间","创建时间","记录分类创建时间"],["yinlefenlei","varchar(200)","可空","音乐分类名称","首页筛选和作品发布下拉来源"]],
        [["id","bigint(20)","主键，自增","作品编号","歌曲详情、评论、收藏、举报的核心关联键"],["addtime","timestamp(0)","默认当前时间","创建时间","记录作品入库时间"],["yinlefenlei","varchar(200)","可空","音乐分类","用于筛选和归类"],["yinlemingcheng","varchar(200)","可空","音乐名称","首页、列表、详情和收藏记录显示标题"],["yinleshipin","varchar(200)","可空","作品文件路径","保存音频或音视频资源路径"],["quyu","varchar(200)","可空","区域","支持内地、香港、台湾、日韩、欧美等筛选"],["shipinfengmian","varchar(200)","可空","封面路径","歌曲卡片、详情页和收藏列表展示"],["fabushijian","date","可空","发布时间","作品发布表单和列表展示字段"],["geci","varchar(200)","可空","歌词路径或内容","歌曲详情页加载歌词"],["jianjie","longtext","可空","作品简介","详情页展示作品说明"],["chuangzuobeijing","longtext","可空","创作背景","补充展示创作故事"],["yonghuzhanghao","varchar(200)","可空","发布用户账号","冗余保存发布者账号"],["yonghuxingming","varchar(200)","可空","发布用户姓名","冗余保存发布者姓名或歌手名"],["thumbsupnum","int(11)","默认0","点赞数","由点赞记录统计后同步"],["crazilynum","int(11)","默认0","点踩数","兼容旧系统互动字段"],["clicktime","datetime(0)","可空","最近点击时间","进入详情页时更新"],["clicknum","int(11)","默认0","点击次数","热门排序和播放热度依据"],["userid","bigint(20)","可空","发布用户编号","按用户隔离“我的作品”数据"]],
        [["id","bigint(20)","主键，自增","评论编号","标识一条歌曲评论"],["addtime","timestamp(0)","默认当前时间","创建时间","评论排序依据"],["refid","bigint(20)","非空","关联作品 id","指向 yinlefenxiang.id"],["userid","bigint(20)","非空","评论用户 id","指向 yonghu.id"],["nickname","varchar(200)","可空","评论用户昵称","详情页评论区显示"],["content","longtext","非空","评论内容","保存用户评论文本"],["reply","longtext","可空","后台回复内容","兼容后台评论维护"]],
        [["id","bigint(20)","主键，自增","记录编号","标识收藏、点赞或点踩行为"],["addtime","timestamp(0)","默认当前时间","创建时间","收藏或点赞时间"],["userid","bigint(20)","非空","操作用户 id","指向 yonghu.id"],["refid","bigint(20)","可空","对象 id","当前主要指向 yinlefenxiang.id"],["tablename","varchar(200)","可空","对象表名","歌曲行为使用 yinlefenxiang"],["name","varchar(200)","非空","对象名称","冗余保存歌曲名称"],["picture","varchar(200)","非空","对象图片","冗余保存歌曲封面"],["type","varchar(200)","默认1","行为类型","1 收藏，21 点赞，22 点踩"],["inteltype","varchar(200)","可空","推荐类型","兼容旧系统推荐字段"]],
        [["id","bigint(20)","主键，自增","举报编号","标识一条举报记录"],["addtime","timestamp(0)","默认当前时间","创建时间","记录举报提交时间"],["yinlemingcheng","varchar(200)","可空","音乐名称","冗余保存被举报作品名称"],["fabushijian","date","可空","发布时间","冗余保存被举报作品发布时间"],["shipinjianjie","longtext","可空","作品简介或评论内容","歌曲举报保存简介，评论举报保存评论内容"],["yonghuzhanghao","varchar(200)","可空","被举报用户账号","用于追踪内容发布者"],["yonghuxingming","varchar(200)","可空","被举报用户姓名","用于后台审核显示"],["jubaoyuanyin","varchar(200)","可空","举报原因","用户选择或填写的举报类型"],["liyou","longtext","可空","补充理由","用户填写的详细说明"],["sfsh","varchar(200)","默认“否”","是否审核","后台审核状态"],["shhf","longtext","可空","审核回复","管理员处理说明"],["thumbsupnum","int(11)","默认0","赞","兼容旧系统字段"],["crazilynum","int(11)","默认0","踩","兼容旧系统字段"],["clicknum","int(11)","默认0","点击次数","兼容旧系统字段"],["userid","bigint(20)","可空","被举报用户 id","内容所有者编号"],["reporterid","bigint(20)","运行时补充，可空","举报人 id","记录提交举报的用户"],["reporttype","varchar(50)","运行时补充，默认 song","举报对象类型","区分歌曲举报和评论举报"],["songid","bigint(20)","运行时补充，可空","作品 id","关联被举报作品"],["commentid","bigint(20)","运行时补充，可空","评论 id","关联被举报评论"]],
        [["id","bigint(20)","主键，自增","资讯编号","标识一条资讯内容"],["addtime","timestamp(0)","默认当前时间","创建时间","资讯发布时间或入库时间"],["title","varchar(200)","非空","标题","资讯列表和详情页标题"],["introduction","longtext","可空","简介","首页资讯摘要"],["picture","varchar(200)","非空","图片路径","资讯封面展示"],["content","longtext","非空","正文内容","资讯详情页展示"]],
        [["id","bigint(20)","主键，自增","配置编号","标识配置记录"],["name","varchar(100)","非空","配置名称","区分配置项"],["value","varchar(100)","可空","配置值","当前主要保存首页轮播图资源"]],
        [["id","bigint","主键，自增","记录编号","标识一条评论点赞"],["comment_id","bigint","非空，联合唯一","评论 id","指向 discussyinlefenxiang.id"],["user_id","bigint","非空，联合唯一","点赞用户 id","同一用户对同一评论只能点赞一次"],["addtime","timestamp","默认当前时间","创建时间","记录点赞时间"]],
        [["id","bigint","主键，自增","回复编号","标识一条评论回复"],["comment_id","bigint","非空","评论 id","指向被回复评论"],["song_id","bigint","非空","作品 id","冗余保存评论所属歌曲"],["user_id","bigint","非空","回复用户 id","记录回复发布者"],["nickname","varchar(200)","可空","回复昵称","详情页展示"],["content","longtext","非空","回复内容","保存回复文本"],["addtime","timestamp","默认当前时间","创建时间","回复排序依据"]],
        [["id","bigint","主键，自增","记录编号","标识一条评论举报来源记录"],["comment_id","bigint","非空","评论 id","被举报评论"],["song_id","bigint","非空","作品 id","评论所属作品"],["comment_user_id","bigint","非空","评论作者 id","被举报评论发布者"],["reporter_id","bigint","非空","举报人 id","提交举报的用户"],["nickname","varchar(200)","可空","评论昵称","用于后台展示"],["reason","varchar(255)","非空","举报原因","举报原因文本"],["content","longtext","可空","评论内容","冗余保存被举报评论内容"],["addtime","timestamp","默认当前时间","创建时间","举报提交时间"]],
        [["id","bigint","主键，自增","记录编号","标识已读状态记录"],["user_id","bigint","非空，联合唯一","用户 id","通知接收者"],["notification_key","varchar(255)","非空，联合唯一","通知键","由通知类型、来源 id、时间组合生成"],["addtime","timestamp","默认当前时间","创建时间","记录标记已读时间"]],
    ]
    for offset, rows in enumerate(schemas, start=7):
        rebuild_table(doc.tables[offset], headers, rows, usable_dxa, [1.35, 1.35, 1.75, 2.2, 3.1], 7.1)

    # Normalize the remaining thesis-body tables. Tables 0 and 1 belong to the
    # content before the abstract and are deliberately left untouched.
    normalize_existing_table(doc.tables[2], usable_dxa, [1.2, 2.0, 3.0], 8)
    normalize_existing_table(doc.tables[3], usable_dxa, [1.4, 5.0], 8)
    normalize_existing_table(doc.tables[4], usable_dxa, [1.4, 2.4, 3.0], 8)
    normalize_existing_table(doc.tables[5], usable_dxa, [1.4, 2.6, 3.0], 8)
    normalize_existing_table(doc.tables[21], usable_dxa, [1.2, 2.2, 4.0], 8)
    normalize_existing_table(doc.tables[22], usable_dxa, [1.4, 5.0], 8)
    normalize_existing_table(doc.tables[23], usable_dxa, [0.75, 1.25, 3.2, 3.0, 1.0], 7.4)
    normalize_existing_table(doc.tables[24], usable_dxa, [1.4, 3.6, 2.8], 8)

    assert [c.xml for c in list(body)[:abstract_idx]] == before_xml, "摘要前内容被改变，已停止保存。"
    try:
        doc.save(DOCX)
        saved = DOCX
    except PermissionError:
        doc.save(OUTPUT)
        saved = OUTPUT
    print(f"updated={saved}")
    print(f"backup={BACKUP}")


if __name__ == "__main__":
    main()
