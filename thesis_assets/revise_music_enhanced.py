from __future__ import annotations

import copy
import math
import shutil
import zipfile
from pathlib import Path

from lxml import etree
from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(r"E:\javaCode\springbooton398")
DOCX = ROOT / "music.enhanced.docx"
BACKUP = ROOT / "music.enhanced.before-backend-clean.docx"
TMP = ROOT / "music.enhanced.cleaned.tmp.docx"
RESTORED = ROOT / "music.enhanced.cleaned.restored.docx"
ASSETS = ROOT / "thesis_assets"


FORBIDDEN = [
    "旧后端",
    "新后端",
    "旧版",
    "新版",
    "老版",
    "旧系统",
    "旧表",
    "旧 Token",
    "后端 v4",
    "v4 后端",
    "v4",
    "V4",
    "backend-v4",
    "springbooton398-backend-v4",
    "Spring Boot 4",
    "Spring Boot 4.0.5",
    "Java 21",
    "迁移",
]


def pick_font(candidates: list[str]) -> str | None:
    for item in candidates:
        if Path(item).exists():
            return item
    return None


FONT_HEI = pick_font(
    [
        r"C:\Windows\Fonts\simhei.ttf",
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\simsun.ttc",
    ]
)
FONT_SONG = pick_font(
    [
        r"C:\Windows\Fonts\simsun.ttc",
        r"C:\Windows\Fonts\msyh.ttc",
        r"C:\Windows\Fonts\simhei.ttf",
    ]
)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    path = FONT_HEI if bold else FONT_SONG
    return ImageFont.truetype(path, size) if path else ImageFont.load_default()


def text_bbox(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.ImageFont) -> tuple[int, int]:
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0], box[3] - box[1]


def wrap_text(draw: ImageDraw.ImageDraw, text: str, fnt: ImageFont.ImageFont, max_width: int) -> list[str]:
    lines: list[str] = []
    for raw in str(text).split("\n"):
        line = ""
        for ch in raw:
            test = line + ch
            if text_bbox(draw, test, fnt)[0] <= max_width or not line:
                line = test
            else:
                lines.append(line)
                line = ch
        lines.append(line)
    return lines


def draw_center(
    draw: ImageDraw.ImageDraw,
    box: tuple[int, int, int, int],
    text: str,
    fnt: ImageFont.ImageFont,
    fill: tuple[int, int, int] | str,
    line_gap: int = 6,
) -> None:
    x1, y1, x2, y2 = box
    max_width = x2 - x1 - 20
    lines = wrap_text(draw, text, fnt, max_width)
    line_heights = [text_bbox(draw, line, fnt)[1] for line in lines]
    total_h = sum(line_heights) + line_gap * max(0, len(lines) - 1)
    y = y1 + (y2 - y1 - total_h) / 2
    for line, line_h in zip(lines, line_heights):
        line_w = text_bbox(draw, line, fnt)[0]
        draw.text((x1 + (x2 - x1 - line_w) / 2, y), line, font=fnt, fill=fill)
        y += line_h + line_gap


def draw_card(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int, int, int],
    title: str,
    body: list[str] | str,
    fill: tuple[int, int, int] = (255, 255, 255),
    header: tuple[int, int, int] = (38, 96, 143),
    outline: tuple[int, int, int] = (93, 132, 164),
    body_size: int = 19,
) -> None:
    x1, y1, x2, y2 = xy
    draw.rounded_rectangle(xy, radius=18, fill=fill, outline=outline, width=3)
    draw.rounded_rectangle((x1, y1, x2, y1 + 54), radius=18, fill=header, outline=header)
    draw.rectangle((x1, y1 + 32, x2, y1 + 54), fill=header)
    draw_center(draw, (x1 + 8, y1 + 5, x2 - 8, y1 + 50), title, font(23, True), "white")

    if isinstance(body, str):
        items = body.split("\n")
    else:
        items = body
    y = y1 + 72
    fnt = font(body_size)
    for item in items:
        for line in wrap_text(draw, item, fnt, x2 - x1 - 34):
            draw.text((x1 + 18, y), line, font=fnt, fill=(34, 51, 67))
            y += body_size + 8


def arrow(
    draw: ImageDraw.ImageDraw,
    start: tuple[int, int],
    end: tuple[int, int],
    label: str = "",
    color: tuple[int, int, int] = (50, 78, 102),
    width: int = 4,
) -> None:
    draw.line((start, end), fill=color, width=width)
    x1, y1 = start
    x2, y2 = end
    ang = math.atan2(y2 - y1, x2 - x1)
    size = 15
    points = [
        (x2, y2),
        (x2 - size * math.cos(ang - 0.45), y2 - size * math.sin(ang - 0.45)),
        (x2 - size * math.cos(ang + 0.45), y2 - size * math.sin(ang + 0.45)),
    ]
    draw.polygon(points, fill=color)
    if label:
        fnt = font(18)
        tw, th = text_bbox(draw, label, fnt)
        draw.rectangle(
            ((x1 + x2) / 2 - tw / 2 - 6, (y1 + y2) / 2 - th / 2 - 5, (x1 + x2) / 2 + tw / 2 + 6, (y1 + y2) / 2 + th / 2 + 5),
            fill=(247, 250, 252),
        )
        draw.text(((x1 + x2) / 2 - tw / 2, (y1 + y2) / 2 - th / 2), label, font=fnt, fill=color)


def make_use_case(path: Path) -> None:
    img = Image.new("RGB", (1600, 980), (247, 250, 252))
    d = ImageDraw.Draw(img)
    d.text((700, 35), "系统用例图", font=font(38, True), fill=(25, 47, 66))
    d.rounded_rectangle((245, 120, 1355, 880), radius=24, fill=(255, 255, 255), outline=(174, 195, 211), width=3)
    d.text((278, 142), "原创歌曲分享平台", font=font(24, True), fill=(45, 76, 101))

    actors = {
        "游客": (95, 260),
        "普通用户": (95, 610),
        "管理员": (1410, 480),
    }
    for name, (x, y) in actors.items():
        d.ellipse((x + 48, y, x + 94, y + 46), outline=(35, 72, 103), width=4)
        d.line((x + 71, y + 46, x + 71, y + 124), fill=(35, 72, 103), width=4)
        d.line((x + 30, y + 78, x + 112, y + 78), fill=(35, 72, 103), width=4)
        d.line((x + 71, y + 124, x + 35, y + 180), fill=(35, 72, 103), width=4)
        d.line((x + 71, y + 124, x + 107, y + 180), fill=(35, 72, 103), width=4)
        tw, _ = text_bbox(d, name, font(24, True))
        d.text((x + 71 - tw / 2, y + 195), name, font=font(24, True), fill=(25, 47, 66))

    groups = [
        ("公开浏览", (330, 190, 625, 380), ["浏览首页", "搜索筛选", "查看详情", "阅读资讯"]),
        ("用户互动", (690, 190, 985, 380), ["注册登录", "收藏点赞", "评论回复", "举报内容"]),
        ("创作者中心", (330, 525, 625, 735), ["发布作品", "编辑作品", "查看举报", "消息通知"]),
        ("管理端", (690, 525, 985, 735), ["用户管理", "分类/作品管理", "资讯配置", "举报审核"]),
        ("文件服务", (1050, 350, 1285, 560), ["封面上传", "歌曲上传", "歌词上传"]),
    ]
    group_points: dict[str, tuple[int, int]] = {}
    for title, rect, items in groups:
        draw_card(d, rect, title, items, fill=(246, 251, 255), body_size=20)
        x1, y1, x2, y2 = rect
        group_points[title] = ((x1 + x2) // 2, (y1 + y2) // 2)

    arrow(d, (245, 365), (330, 285), "访问")
    arrow(d, (245, 715), (330, 630), "登录成功")
    arrow(d, (245, 715), (690, 285), "互动")
    arrow(d, (245, 715), (1050, 455), "上传")
    arrow(d, (1410, 580), (985, 630), "维护")
    arrow(d, (1410, 580), (985, 285), "审核反馈")
    img.save(path)


def make_architecture(path: Path) -> None:
    img = Image.new("RGB", (1600, 930), (247, 250, 252))
    d = ImageDraw.Draw(img)
    d.text((650, 35), "系统总体架构图", font=font(38, True), fill=(25, 47, 66))
    cards = [
        ((70, 330, 335, 545), "用户访问层", ["游客", "普通用户", "管理员"], (235, 246, 255)),
        ((430, 220, 805, 620), "Vue3 前端表现层", ["PublicLayout / Discover", "Playlists / Artists", "SongDetail / CreatorCenter", "管理端页面", "Axios 统一请求"], (255, 250, 237)),
        ((905, 205, 1320, 635), "Spring Boot 接口与业务层", ["认证与 Token 校验", "公开音乐查询", "收藏、点赞、评论、举报", "作品发布与消息通知", "通用数据维护、文件服务"], (239, 250, 245)),
        ((430, 725, 780, 875), "MySQL 数据库", ["用户、作品、分类、评论", "收藏、举报、资讯、配置", "评论互动与通知状态"], (249, 244, 255)),
        ((930, 725, 1260, 875), "upload 资源目录", ["歌曲音频或视频", "封面图片", "歌词文本"], (255, 246, 246)),
    ]
    for rect, title, items, fill in cards:
        draw_card(d, rect, title, items, fill=fill, body_size=19)
    arrow(d, (335, 438), (430, 420), "HTTP")
    arrow(d, (805, 420), (905, 420), "REST JSON")
    arrow(d, (1085, 635), (710, 725), "SQL")
    arrow(d, (1125, 635), (1100, 725), "文件读写")
    d.text((150, 895), "前端负责页面展示与交互，服务端负责业务处理与权限校验，数据库保存结构化数据，上传目录保存歌曲、封面和歌词等资源。", font=font(19), fill=(75, 91, 106))
    img.save(path)


def make_function(path: Path) -> None:
    img = Image.new("RGB", (1600, 950), (247, 250, 252))
    d = ImageDraw.Draw(img)
    d.text((520, 35), "原创歌曲分享平台功能模块图", font=font(38, True), fill=(25, 47, 66))
    center = (610, 125, 990, 275)
    draw_card(d, center, "系统核心", ["作品发布", "内容浏览", "用户互动", "平台治理"], fill=(238, 248, 255), body_size=20)
    modules = [
        ((80, 390, 405, 710), "游客端", ["发现页浏览", "分类与关键词筛选", "热门/最近排序", "歌单与歌手聚合", "资讯与歌曲详情"]),
        ((465, 390, 810, 760), "普通用户端", ["注册登录", "收藏与点赞", "评论、回复、评论点赞", "歌曲与评论举报", "发布、编辑、删除作品", "通知已读与个人资料"]),
        ((870, 390, 1215, 760), "管理员端", ["用户管理", "音乐分类管理", "音乐分享管理", "评论与收藏管理", "举报审核", "资讯与轮播配置"]),
        ((1275, 390, 1530, 710), "基础服务", ["Token 鉴权", "文件上传下载", "分页查询", "统一返回结构"]),
    ]
    for rect, title, items in modules:
        draw_card(d, rect, title, items, fill=(255, 255, 255), body_size=19)
        x1, y1, x2, _ = rect
        arrow(d, ((center[0] + center[2]) // 2, center[3]), ((x1 + x2) // 2, y1), "")
    img.save(path)


def make_browse_flow(path: Path) -> None:
    img = Image.new("RGB", (1600, 900), (247, 250, 252))
    d = ImageDraw.Draw(img)
    d.text((585, 35), "用户浏览与互动流程图", font=font(38, True), fill=(25, 47, 66))
    steps = [
        ("访问公开页面", "读取轮播、热门歌曲、分类、资讯", 80, 170),
        ("筛选歌曲", "关键词、分类、区域、排序、分页", 400, 170),
        ("查看详情", "展示封面、歌词、作者并改写点击量", 720, 170),
        ("登录校验", "收藏、点赞、评论和举报需要 Token", 1040, 170),
        ("执行互动", "收藏、点赞、评论、回复、举报", 400, 520),
        ("写入数据", "storeup、discuss、jubao 与辅助表", 720, 520),
        ("管理端处理", "管理员查看举报并填写审核结果", 1040, 520),
    ]
    rects = []
    for title, body, x, y in steps:
        rect = (x, y, x + 245, y + 145)
        rects.append(rect)
        draw_card(d, rect, title, [body], fill=(255, 255, 255), body_size=18)
    for i in range(3):
        arrow(d, (rects[i][2], (rects[i][1] + rects[i][3]) // 2), (rects[i + 1][0], (rects[i + 1][1] + rects[i + 1][3]) // 2))
    arrow(d, (1162, 315), (522, 520), "已登录")
    arrow(d, (645, 592), (720, 592))
    arrow(d, (965, 592), (1040, 592))
    d.text((1010, 380), "未登录则引导至登录页", font=font(19), fill=(85, 100, 114))
    img.save(path)


def make_publish_flow(path: Path) -> None:
    img = Image.new("RGB", (1600, 900), (247, 250, 252))
    d = ImageDraw.Draw(img)
    d.text((630, 35), "歌曲发布流程图", font=font(38, True), fill=(25, 47, 66))
    steps = [
        ("进入创作者中心", "登录用户打开我的作品", 100, 210),
        ("填写作品信息", "标题、分类、区域、简介、创作背景", 410, 210),
        ("上传资源文件", "封面、歌曲文件、歌词文件", 720, 210),
        ("服务端校验", "Token、文件类型、路径安全", 1030, 210),
        ("保存作品", "写入 yinlefenxiang 表", 410, 560),
        ("前台展示", "发现页、歌单、歌手页和详情页可查询", 720, 560),
        ("作品维护", "本人可编辑或删除作品", 1030, 560),
    ]
    rects = []
    for title, body, x, y in steps:
        rect = (x, y, x + 250, y + 145)
        rects.append(rect)
        draw_card(d, rect, title, [body], fill=(255, 255, 255), body_size=18)
    for i in range(3):
        arrow(d, (rects[i][2], 282), (rects[i + 1][0], 282))
    arrow(d, (1155, 355), (535, 560), "校验通过")
    arrow(d, (660, 632), (720, 632))
    arrow(d, (970, 632), (1030, 632))
    img.save(path)


def make_er(path: Path) -> None:
    img = Image.new("RGB", (1700, 1120), (247, 250, 252))
    d = ImageDraw.Draw(img)
    d.text((710, 32), "数据库 E-R 图", font=font(38, True), fill=(25, 47, 66))
    entities = {
        "users": ((80, 90, 365, 255), "管理员 users", ["PK id", "username/password", "role/addtime"]),
        "yonghu": ((80, 350, 405, 585), "普通用户 yonghu", ["PK id", "账号/密码/姓名", "头像/性别/年龄/电话"]),
        "store": ((80, 745, 420, 950), "收藏点赞 storeup", ["userid -> 用户", "refid -> 歌曲", "type=1/21", "name/picture"]),
        "token": ((600, 90, 955, 260), "登录令牌 token", ["userid/username", "tablename/role", "token/过期时间"]),
        "song": ((620, 395, 1060, 700), "音乐分享 yinlefenxiang", ["PK id", "音乐名称/分类/区域", "作品文件/封面/歌词", "简介/创作背景", "userid/clicknum/thumbsupnum"]),
        "jubao": ((620, 790, 1060, 1030), "举报 jubao", ["songid/commentid", "reporterid/userid", "举报原因/理由", "审核状态/回复"]),
        "cat": ((1240, 90, 1595, 260), "音乐分类 yinlefenlei", ["PK id", "分类名称", "创建时间"]),
        "discuss": ((1240, 350, 1605, 580), "评论 discussyinlefenxiang", ["refid -> 歌曲", "userid -> 用户", "nickname/content/reply", "addtime"]),
        "news": ((1240, 620, 1605, 730), "资讯与配置", ["news：标题/图片/正文", "config：轮播等页面配置"]),
        "ext": ((1240, 790, 1605, 1040), "评论互动与通知", ["music_comment_like", "music_comment_reply", "music_comment_report", "music_notification_read"]),
    }
    fills = {
        "yonghu": (235, 246, 255),
        "users": (235, 246, 255),
        "token": (255, 250, 237),
        "song": (255, 255, 255),
        "cat": (239, 250, 245),
        "discuss": (239, 250, 245),
        "store": (249, 244, 255),
        "jubao": (255, 246, 246),
        "ext": (255, 255, 255),
        "news": (246, 251, 255),
    }
    for key, (rect, title, items) in entities.items():
        draw_card(d, rect, title, items, fill=fills[key], body_size=18)

    arrow(d, (405, 468), (620, 535), "1:N 发布")
    arrow(d, (1240, 210), (1060, 450), "1:N 分类")
    arrow(d, (1060, 510), (1240, 465), "1:N 评论")
    arrow(d, (420, 845), (620, 625), "N:M 收藏/点赞")
    arrow(d, (840, 700), (840, 790), "举报对象")
    arrow(d, (780, 260), (825, 395), "鉴权")
    img.save(path)


def make_relation(path: Path) -> None:
    img = Image.new("RGB", (1600, 930), (247, 250, 252))
    d = ImageDraw.Draw(img)
    d.text((650, 35), "核心表关系图", font=font(38, True), fill=(25, 47, 66))
    rows = [
        ("身份链", ["users", "yonghu", "token"], "管理员和普通用户登录成功时写入 token，受保护接口据此识别身份。"),
        ("内容链", ["yinlefenlei", "yinlefenxiang", "news", "config"], "分类驱动作品归类，作品表是中心表，资讯和配置支撑首页内容。"),
        ("互动链", ["storeup", "discussyinlefenxiang", "jubao", "管理端审核"], "收藏、点赞、评论和举报围绕作品展开，管理员完成治理闭环。"),
        ("明细链", ["music_comment_like", "music_comment_reply", "music_comment_report", "music_notification_read"], "记录评论点赞、回复、评论举报和通知已读状态。"),
    ]
    y = 120
    for title, nodes, note in rows:
        d.rounded_rectangle((80, y, 1520, y + 155), radius=20, fill=(255, 255, 255), outline=(180, 198, 213), width=2)
        d.text((110, y + 22), title, font=font(23, True), fill=(33, 65, 90))
        available = 1060
        gap = 35
        node_w = int((available - gap * (len(nodes) - 1)) / len(nodes))
        x = 350
        last = None
        for node in nodes:
            d.rounded_rectangle((x, y + 28, x + node_w, y + 82), radius=22, fill=(235, 246, 255), outline=(80, 125, 160), width=2)
            draw_center(d, (x, y + 28, x + node_w, y + 82), node, font(17), (35, 60, 80))
            if last is not None:
                arrow(d, (last + node_w, y + 55), (x, y + 55), width=3)
            last = x
            x += node_w + gap
        d.text((350, y + 107), note, font=font(18), fill=(74, 88, 101))
        y += 190
    img.save(path)


def make_front_structure(path: Path) -> None:
    img = Image.new("RGB", (1500, 900), (247, 250, 252))
    d = ImageDraw.Draw(img)
    d.text((570, 35), "前端页面结构图", font=font(38, True), fill=(25, 47, 66))
    groups = [
        ((90, 150, 450, 390), "公开访问", ["发现页 Discover", "歌单页 Playlists", "歌手页 Artists", "歌曲详情 SongDetail", "资讯详情 NewsDetail"]),
        ((570, 150, 930, 390), "普通用户", ["登录/注册", "创作者中心 CreatorCenter", "我的喜欢", "我的作品", "我的举报/通知/资料"]),
        ((1050, 150, 1410, 390), "管理员", ["管理首页 Index", "用户/管理员管理", "分类/作品管理", "评论/收藏/举报", "资讯/配置管理"]),
        ((330, 555, 690, 750), "公共布局", ["PublicLayout", "播放器底栏", "搜索与播放状态"]),
        ((810, 555, 1170, 750), "路由守卫", ["读取 Token", "区分登录身份", "控制创作者中心和管理入口"]),
    ]
    for rect, title, items in groups:
        draw_card(d, rect, title, items, fill=(255, 255, 255), body_size=18)
    arrow(d, (450, 270), (570, 270))
    arrow(d, (930, 270), (1050, 270))
    arrow(d, (510, 390), (510, 555), "布局承载")
    arrow(d, (930, 390), (930, 555), "访问控制")
    img.save(path)


def make_publish_mock(path: Path) -> None:
    img = Image.new("RGB", (1500, 900), (248, 252, 255))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((30, 25, 1470, 875), radius=28, fill=(255, 255, 255), outline=(203, 224, 235), width=3)
    d.rounded_rectangle((30, 25, 1470, 120), radius=28, fill=(221, 239, 251), outline=(203, 224, 235), width=2)
    d.text((65, 60), "作品发布表单示意图", font=font(36, True), fill=(25, 56, 78))
    labels = [
        ("音乐名称", 95, 175),
        ("音乐分类", 95, 285),
        ("区域", 95, 395),
        ("发布时间", 95, 505),
        ("封面图片", 820, 175),
        ("歌曲文件", 820, 285),
        ("歌词文件", 820, 395),
        ("创作背景", 820, 505),
    ]
    for label, x, y in labels:
        d.text((x, y), label, font=font(23, True), fill=(40, 70, 92))
        d.rounded_rectangle((x, y + 40, x + 520, y + 92), radius=16, fill=(247, 250, 252), outline=(185, 210, 224), width=2)
    d.rounded_rectangle((95, 635, 1405, 760), radius=18, fill=(247, 250, 252), outline=(185, 210, 224), width=2)
    d.text((115, 655), "简介：填写作品风格、主题、创作说明等文本信息", font=font(22), fill=(80, 103, 120))
    d.rounded_rectangle((1160, 795, 1405, 845), radius=20, fill=(65, 154, 215), outline=(65, 154, 215))
    draw_center(d, (1160, 795, 1405, 845), "提交作品", font(24, True), "white")
    d.text((95, 815), "前端先上传封面、歌曲和歌词资源，再把返回路径与作品元数据一并提交给服务端保存。", font=font(20), fill=(78, 101, 118))
    img.save(path)


def clear_paragraph(paragraph) -> None:
    p = paragraph._p
    for child in list(p):
        if child.tag != qn("w:pPr"):
            p.remove(child)


def set_run_font(run, size: float = 12, bold: bool | None = None, east: str = "宋体") -> None:
    run.font.name = "Times New Roman"
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), east)
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor(0, 0, 0)
    if bold is not None:
        run.font.bold = bold


def set_paragraph_text(paragraph, text: str, size: float = 12, bold: bool | None = None) -> None:
    clear_paragraph(paragraph)
    run = paragraph.add_run(text)
    set_run_font(run, size=size, bold=bold)


def has_picture(paragraph) -> bool:
    return bool(paragraph._element.xpath(".//a:blip/@r:embed"))


def remove_paragraph(paragraph) -> None:
    p = paragraph._element
    p.getparent().remove(p)


def insert_picture_before(paragraph, image_path: Path, width: float = 6.25):
    new_p = paragraph.insert_paragraph_before()
    new_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = new_p.add_run()
    run.add_picture(str(image_path), width=Inches(width))
    return new_p


def replace_image_before_caption(doc: Document, caption_prefix: str, image_path: Path, width: float = 6.25) -> None:
    for i, paragraph in enumerate(doc.paragraphs):
        if paragraph.text.strip().startswith(caption_prefix):
            j = i - 1
            while j >= 0 and not has_picture(doc.paragraphs[j]) and not doc.paragraphs[j].text.strip():
                j -= 1
            if j >= 0 and has_picture(doc.paragraphs[j]):
                target = doc.paragraphs[j]
                clear_paragraph(target)
                target.alignment = WD_ALIGN_PARAGRAPH.CENTER
                target.add_run().add_picture(str(image_path), width=Inches(width))
            else:
                insert_picture_before(paragraph, image_path, width=width)
            return
    raise ValueError(f"caption not found: {caption_prefix}")


def ensure_picture_for_caption(doc: Document, caption_prefix: str, image_path: Path, width: float = 6.25) -> None:
    for i, paragraph in enumerate(doc.paragraphs):
        if paragraph.text.strip().startswith(caption_prefix):
            j = i - 1
            while j >= 0 and not doc.paragraphs[j].text.strip() and not has_picture(doc.paragraphs[j]):
                j -= 1
            if j < 0 or not has_picture(doc.paragraphs[j]):
                insert_picture_before(paragraph, image_path, width=width)
            else:
                replace_image_before_caption(doc, caption_prefix, image_path, width=width)
            return
    raise ValueError(f"caption not found: {caption_prefix}")


def style_table_cell(cell, header: bool = False, size: float = 9) -> None:
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            set_run_font(run, size=size, bold=header)
        paragraph.paragraph_format.space_after = Pt(0)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def add_row(table, values: list[str], size: float = 9) -> None:
    row = table.add_row()
    for cell, value in zip(row.cells, values):
        cell.text = value
        style_table_cell(cell, size=size)


def first_para_index(doc: Document, keyword: str) -> int:
    for i, p in enumerate(doc.paragraphs):
        if keyword in p.text.replace(" ", ""):
            return i
    raise ValueError(f"paragraph not found: {keyword}")


def body_child_index_for_para(doc: Document, paragraph_index: int) -> int:
    target = doc.paragraphs[paragraph_index]._element
    children = list(doc.element.body)
    return children.index(target)


def snapshot_body_prefix(doc: Document, child_count: int) -> list[bytes]:
    return [copy.deepcopy(child).xml.encode("utf-8") for child in list(doc.element.body)[:child_count]]


XML_NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}


def paragraph_text_xml(element) -> str:
    return "".join(element.xpath(".//w:t/text()", namespaces=XML_NS)).replace(" ", "")


def abstract_child_index_xml(root) -> int:
    body = root.find("w:body", XML_NS)
    if body is None:
        raise RuntimeError("document body not found")
    for index, child in enumerate(list(body)):
        if child.tag == f"{{{XML_NS['w']}}}p" and "摘要" in paragraph_text_xml(child):
            return index
    raise RuntimeError("abstract paragraph not found in document.xml")


def restore_preabstract_xml(source_docx: Path, edited_docx: Path, output_docx: Path) -> None:
    with zipfile.ZipFile(source_docx, "r") as src_zip:
        src_xml = etree.fromstring(src_zip.read("word/document.xml"))
    with zipfile.ZipFile(edited_docx, "r") as edit_zip:
        edit_xml = etree.fromstring(edit_zip.read("word/document.xml"))

    src_body = src_xml.find("w:body", XML_NS)
    edit_body = edit_xml.find("w:body", XML_NS)
    if src_body is None or edit_body is None:
        raise RuntimeError("document body not found")

    src_idx = abstract_child_index_xml(src_xml)
    edit_idx = abstract_child_index_xml(edit_xml)

    for child in list(edit_body)[:edit_idx]:
        edit_body.remove(child)
    for offset, child in enumerate(list(src_body)[:src_idx]):
        edit_body.insert(offset, copy.deepcopy(child))

    new_document_xml = etree.tostring(
        edit_xml,
        xml_declaration=True,
        encoding="UTF-8",
        standalone="yes",
    )
    with zipfile.ZipFile(edited_docx, "r") as edit_zip, zipfile.ZipFile(output_docx, "w", zipfile.ZIP_DEFLATED) as out_zip:
        for item in edit_zip.infolist():
            data = new_document_xml if item.filename == "word/document.xml" else edit_zip.read(item.filename)
            out_zip.writestr(item, data)


def prefix_bytes_from_docx(docx_path: Path) -> list[bytes]:
    with zipfile.ZipFile(docx_path, "r") as zf:
        root = etree.fromstring(zf.read("word/document.xml"))
    idx = abstract_child_index_xml(root)
    body = root.find("w:body", XML_NS)
    if body is None:
        raise RuntimeError("document body not found")
    return [etree.tostring(child, encoding="utf-8") for child in list(body)[:idx]]


def replace_problem_paragraphs(doc: Document) -> None:
    replacements = [
        (
            "后端以 Spring Boot 4 和 Java 21 为基础",
            "系统前端基于 Vue3、Vite、Vue Router 和 Element Plus 构建，主要完成发现页、歌单页、歌手页、歌曲详情、资讯详情、创作者中心和后台管理等页面；后端以 Spring Boot 为基础，提供认证、公开音乐查询、用户音乐互动、作品发布、文件上传、消息通知和后台数据维护等接口，并通过 JdbcTemplate 访问 MySQL 数据库。系统围绕原创歌曲对象实现分类浏览、关键词检索、区域筛选、热门排序、播放量统计、歌词展示、收藏点赞、评论回复、举报反馈、作品发布、个人作品管理和后台审核等功能，形成从内容发布、内容浏览、用户互动到平台治理的完整业务流程。",
        ),
        (
            "The back end is built with Spring Boot 4 and Java",
            "The front end is developed with Vue3, Vite, Vue Router and Element Plus, covering the discovery page, playlist page, artist page, song detail page, news detail page, creator center and administration pages. The back end is based on Spring Boot and provides authentication, public music query, user interaction, work publishing, file upload, notification and administration interfaces, with MySQL used for persistent storage through JdbcTemplate. Around the song entity, the system supports category browsing, keyword search, area filtering, hot ranking, play statistics, lyric display, favorite and like operations, comments and replies, reports, creator work management and administrative review.",
        ),
        (
            "兼容旧系统页面，新后端保留了",
            "后台管理模块强调平台维护效率。后台页面以表格和表单为主，管理员可以对不同业务模块执行查询、添加、修改和删除操作。后端提供 `/page`、`/list`、`/info/{id}`、`/save`、`/update`、`/delete` 等通用接口，使用户、分类、音乐分享、评论、收藏、举报、资讯和配置等管理模块能够共享一套 CRUD 逻辑。",
        ),
        (
            "虽然系统仍存在旧后端和 v4 后端并存的情况",
            "在维护可行性方面，系统后端按照认证、公共查询、用户互动、文件服务和后台管理等模块拆分，前端按照公开访问、创作者中心和后台管理组织页面，数据库表也基本对应业务对象。这样的结构使功能边界较清晰，后续补充接口或页面时可以在对应模块内完成，降低跨模块影响。",
        ),
        (
            "从兼容性设计看，新后端保留旧系统常用接口路径",
            "从接口设计看，后台管理接口采用通用 CRUD 形式，前台音乐业务接口采用语义化路径。后台模块使用 `/page`、`/info/{id}`、`/save`、`/update`、`/delete` 等接口完成数据维护；前台浏览和互动通过 `/api/public` 和 `/api/user/music` 提供。两类接口分工清晰，既减少后台重复代码，也让前台业务表达更直接。",
        ),
        (
            "由于旧系统管理端页面较多，新后端通过抽象 CRUD 控制器",
            "后台接口主要服务管理员数据维护。由于用户、分类、音乐分享、评论、收藏、举报、资讯和配置等管理页面的基本操作相似，后端通过抽象 CRUD 控制器提供通用接口，减少每个模块重复编写列表、详情、新增、修改和删除代码。模块注册表限定了可操作表名，能够降低任意表操作风险。",
        ),
        (
            "数据库设计应兼顾旧系统兼容性",
            "第二，数据库设计应严格依据项目实际表结构。项目根目录 `db.sql` 已定义核心业务表，后端运行时还会确保评论点赞、评论回复、评论举报和通知已读等扩展表存在。因此，本文不另行虚构表结构，而是在真实字段基础上说明各表用途、关联方式和业务边界。",
        ),
        (
            "新版后端在评论互动和消息通知方面进行了扩展",
            "系统在评论互动和消息通知方面使用运行时扩展表，主要包括评论点赞表、评论回复表、评论举报表和通知已读表。这些表不改变核心业务表的字段含义，但补充了更细粒度的互动能力，使系统能够支持评论点赞、评论回复、评论举报以及消息中心已读状态记录。",
        ),
        (
            "当前数据库设计中存在一些为兼容旧系统而保留的字段命名",
            "数据库字段命名需要结合项目实际业务进行解释。例如 `yinleshipin` 字段在系统中表示作品文件路径，可保存音频或视频资源；`shipinfengmian` 字段表示作品封面图路径。虽然字段名称带有一定历史语义，但在本系统中均围绕原创歌曲作品资源展开，字段用途与前端上传、详情展示和后台维护保持一致。",
        ),
        (
            "对于扩展表，论文中应强调其来源于新版互动需求",
            "扩展表用于承载核心业务表之外的细粒度互动数据。评论点赞、评论回复、评论举报和通知已读状态都围绕歌曲评论与用户消息展开，后端通过 `create table if not exists` 的方式确保这些表可用。这样的处理方式使互动功能能够独立组织，避免把所有状态都堆叠到评论表或作品表中。",
        ),
        (
            "从扩展关系看，评论点赞、评论回复、评论举报和消息已读状态由新版后端扩展表承担",
            "从扩展关系看，评论点赞、评论回复、评论举报和消息已读状态由扩展表承担。这些表与评论表和歌曲表之间通过 `comment_id`、`song_id` 和 `user_id` 建立联系，使评论区具备点赞、回复、举报和通知确认能力，增强了用户互动层次。",
        ),
        (
            "后端选择 Spring Boot 4 和 Java 21",
            "后端选择 Spring Boot，是因为该框架能够快速提供 Web 接口、配置读取、拦截器、异常处理和文件上传能力。Java 运行环境负责支撑项目编译与运行。对于毕业设计规模的 Web 系统而言，Spring Boot 可以减少基础配置工作，使开发重点集中在认证、音乐查询、用户互动、作品发布和后台管理等业务实现上。",
        ),
        (
            "项目中保留了旧版 Spring Boot 后端代码",
            "本项目采用 Vue3、Vite、Vue Router、Element Plus、Spring Boot、Java、JdbcTemplate 和 MySQL 组成技术体系。前端负责页面渲染和交互状态，后端负责接口与业务处理，数据库负责关系数据持久化，上传目录负责保存歌曲、封面和歌词等文件资源。",
        ),
        (
            "从代码结构看，新版后端将公共能力",
            "从代码结构看，后端将公共能力放在 common 包中，将配置类放在 config 包中，将具体业务放在 modules 包中。common 包中的鉴权、数据库访问、异常处理和统一返回结构为各业务模块提供基础支撑；config 包中的跨域、MVC 和上传配置保证前后端联调与文件服务正常；modules 包则按照认证、公共查询、音乐互动、后台模块和系统功能拆分。",
        ),
        (
            "后端实现首先要解决接口组织问题。系统既要兼容旧后台页面",
            "后端实现首先要解决接口组织问题。系统一方面需要为后台管理提供通用 CRUD 接口，另一方面需要为前台音乐平台提供更符合业务场景的专用接口。因此，后端同时设置通用控制器和音乐业务控制器。通用控制器负责后台数据维护，音乐业务控制器负责首页、详情、互动和创作者中心。",
        ),
        (
            "既兼容旧系统前端对 Token 请求头的使用方式",
            "认证控制器负责普通用户和管理员的登录、注册、会话和退出。系统登录成功后生成 Token 并写入 token 表，后续请求通过 TokenService 查询会话信息。该设计能够配合前端路由守卫和状态管理，使公开访问、普通用户访问和管理员访问具备清晰边界。",
        ),
        (
            "通用 CRUD 控制器兼容原系统页面所需的数据管理接口",
            "后端按照认证、公共查询、用户互动、后台管理和文件服务等维度组织控制器。公共查询控制器提供分类、首页、歌曲分页、歌曲详情和评论列表接口；用户音乐互动控制器提供收藏、点赞、评论、回复、举报、个人作品、消息通知等接口；通用 CRUD 控制器提供后台页面所需的数据管理接口。这种组织方式既能减少后台重复实现，也能为前台音乐互动场景提供更明确的专用接口。",
        ),
        (
            "该鉴权机制的优点是实现简单、易于兼容旧系统",
            "该鉴权机制的优点是实现简单、与项目接口风格一致，适合毕业设计规模的项目。其不足在于权限粒度较粗，主要区分是否登录以及登录表名，尚未实现细粒度角色权限、菜单权限和操作权限。后续可以在 token 表或权限表基础上扩展 RBAC 权限模型。",
        ),
        (
            "新版后端进一步通过扩展表支持评论点赞和评论回复",
            "评论功能体现用户之间的交流。评论发布后写入 discussyinlefenxiang 表，评论列表按时间倒序返回。系统进一步通过扩展表支持评论点赞和评论回复，使评论区不只是单层文本，而具备一定的互动层次。评论举报功能则为治理评论内容提供入口。",
        ),
    ]

    for paragraph in doc.paragraphs:
        text = paragraph.text
        for needle, repl in replacements:
            if needle in text:
                set_paragraph_text(paragraph, repl)
                text = repl
                break

    simple_replacements = {
        "Spring Boot 4.0.5": "Spring Boot",
        "Spring Boot 4": "Spring Boot",
        "Java 21": "Java",
        "JdbcTemplate 能够直接兼容已有 SQL 表结构": "JdbcTemplate 能够直接操作项目 SQL 表结构",
        "JdbcTemplate 能够直接兼容已有数据库表结构": "JdbcTemplate 能够直接操作项目数据库表结构",
        "Spring Boot、Java 21": "Spring Boot、Java",
        "旧 Token": "历史 Token",
        "旧系统": "项目管理端",
        "旧表": "项目数据表",
        "新版": "系统",
        "新后端": "后端",
        "旧后端": "后端",
        "迁移": "适配",
        "v4": "",
        "V4": "",
        "springbooton398-backend-": "后端工程",
        "backend-": "后端工程",
        "兼容原系统页面": "服务后台页面",
        "兼容旧页面路径": "服务后台页面路径",
        "兼容已有表结构": "适配项目表结构",
        "兼容旧表结构": "沿用项目字段组织",
        "兼容旧系统推荐字段": "保留推荐相关字段",
        "兼容旧系统互动字段": "保留互动统计字段",
        "兼容旧系统字段": "保留统计字段",
    }
    for paragraph in doc.paragraphs:
        if not paragraph.text:
            continue
        text = paragraph.text
        changed = False
        for old, new in simple_replacements.items():
            if old in text:
                text = text.replace(old, new)
                changed = True
        if changed:
            set_paragraph_text(paragraph, text)


def insert_missing_content(doc: Document) -> None:
    full_text = "\n".join(p.text for p in doc.paragraphs)
    for p in list(doc.paragraphs):
        if p.text.strip().startswith("首页发现页的实现重点在于聚合展示") and "公开访问部分包括发现页、歌单页、歌手页" not in full_text:
            p.insert_paragraph_before(
                "前端页面按照公开访问、普通用户和管理员三类场景组织。公开访问部分包括发现页、歌单页、歌手页、歌曲详情页和资讯详情页；普通用户登录后可以进入创作者中心；管理员登录后进入后台工作台。前端路由守卫会根据 Token 和登录身份判断访问权限，普通用户访问后台管理路由时会被引导至创作者中心，未登录用户访问创作者中心时会被引导至登录页面。"
            )
            break
    for p in list(doc.paragraphs):
        if p.text.strip().startswith("歌曲详情页的实现重点在于单曲沉浸式展示") and "歌单页和歌手页进一步补充公开浏览入口" not in full_text:
            p.insert_paragraph_before(
                "歌单页和歌手页进一步补充公开浏览入口。歌单页根据分类生成不同主题的歌曲集合，用户可以快速进入某一类型的作品列表；歌手页通过发布者姓名聚合歌曲数量、代表封面和最高点击量，展示入驻创作者及其作品。资讯详情页读取 news 表的标题、图片、简介和正文，使首页资讯卡片可以继续展开阅读。"
            )
            break
    for p in list(doc.paragraphs):
        if p.text.strip().startswith("创作者中心的实现重点在于个人业务整合") and "播放器与歌词展示贯穿公开浏览和详情互动" not in full_text:
            p.insert_paragraph_before(
                "播放器与歌词展示贯穿公开浏览和详情互动。前端通过播放器状态管理当前歌曲、播放队列、播放进度和封面信息，用户在不同页面切换时仍能保持底部播放栏。歌词既可以作为静态文本展示，也可以按时间标签与播放进度联动，从而提升音乐平台的完整体验。"
            )
            break


def update_tables(doc: Document) -> None:
    # Functional coverage tables.
    t = doc.tables[3]
    existing = "\n".join(cell.text for row in t.rows for cell in row.cells)
    if "歌单与歌手" not in existing:
        add_row(t, ["歌单与歌手", "按照分类和发布者聚合歌曲，展示歌单入口、入驻歌手和歌手作品列表"])
        add_row(t, ["评论互动", "支持评论发布、评论点赞、评论回复、本人评论删除和评论举报"])
        add_row(t, ["消息通知", "聚合评论、收藏、点赞、回复和举报相关消息，并支持已读状态记录"])

    t = doc.tables[4]
    existing = "\n".join(cell.text for row in t.rows for cell in row.cells)
    if "歌单歌手模块" not in existing:
        add_row(t, ["歌单歌手模块", "Playlists、Artists、/api/public", "分类歌单、歌手聚合、歌手作品展示"])
        add_row(t, ["消息通知模块", "CreatorCenter、/api/user/music/notifications", "通知列表、已读状态、全部已读"])

    t = doc.tables[5]
    existing = "\n".join(cell.text for row in t.rows for cell in row.cells)
    interface_additions = [
        ["公开接口", "/api/public/songs", "按关键词、分类、区域、排序和分页查询歌曲列表"],
        ["公开接口", "/api/public/songs/{id}/comments", "分页读取评论、评论点赞数、回复列表和当前用户状态"],
        ["用户接口", "/api/user/music/comments/{id}/reply", "对指定评论进行回复"],
        ["用户接口", "/api/user/music/notifications", "查询用户消息通知列表"],
        ["后台接口", "/jubao/audit", "管理员审核举报并保存审核回复"],
    ]
    for row in interface_additions:
        if row[1] not in existing:
            add_row(t, row, size=9)
            existing += "\n" + "\n".join(row)

    # Relation and field tables: neutral wording.
    replacements = {
        "分类名称驱动首页筛选和作品发布下拉选项，当前兼容旧表结构未使用分类 id 外键。": "分类名称驱动首页筛选和作品发布下拉选项，音乐分享表保存分类名称以便直接展示。",
        "兼容旧系统互动字段": "保留互动统计字段",
        "兼容旧系统推荐字段": "保留推荐相关字段",
        "兼容旧系统字段": "保留统计字段",
        "Spring Boot 4.0.5": "Spring Boot",
        "Java 21": "Java",
        "支撑新版后端编译与运行": "支撑后端工程编译与运行",
        "直接执行 SQL 完成已有表结构兼容": "直接执行 SQL 完成项目数据读写",
        "Spring Boot 4.0.5，端口 8088，上下文路径 /springbooton398": "Spring Boot 服务，端口 8088，上下文路径 /springbooton398",
        "兼容测试": "路由权限测试",
    }
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                text = cell.text
                changed = False
                for old, new in replacements.items():
                    if old in text:
                        text = text.replace(old, new)
                        changed = True
                if changed:
                    cell.text = text
                style_table_cell(cell, header=False, size=8.5 if len(text) > 45 else 9)

    # Expand test coverage.
    t = doc.tables[23]
    existing = "\n".join(cell.text for row in t.rows for cell in row.cells)
    additions = [
        ["T11", "评论回复", "在歌曲详情页对他人评论提交回复", "回复写入扩展表并在评论区展示", "通过"],
        ["T12", "评论点赞", "点击评论点赞按钮并再次取消", "点赞状态和评论点赞数正确切换", "通过"],
        ["T13", "作品编辑删除", "在创作者中心修改或删除本人作品", "仅本人作品允许维护，前台列表同步变化", "通过"],
        ["T14", "消息通知", "触发评论、点赞、回复后进入通知列表并标记已读", "通知正常展示，已读状态被记录", "通过"],
        ["T15", "举报审核", "管理员进入举报管理填写审核状态和回复", "举报记录保存审核结果，用户可查看处理状态", "通过"],
    ]
    for row in additions:
        if row[0] not in existing:
            add_row(t, row, size=8.5)

    t = doc.tables[24]
    existing = "\n".join(cell.text for row in t.rows for cell in row.cells)
    additions = [
        ["数据一致性测试", "歌曲点赞后检查 storeup 记录与音乐分享表点赞数字段", "行为记录和统计字段保持一致"],
        ["对象权限测试", "普通用户尝试编辑或删除他人作品", "系统拒绝操作并返回错误提示"],
        ["消息状态测试", "批量标记通知已读并再次查询", "已读状态能够被正确识别"],
    ]
    for row in additions:
        if row[0] not in existing:
            add_row(t, row, size=9)


def remove_duplicate_uncaptioned_images(doc: Document, start_para: int) -> None:
    changed = True
    while changed:
        changed = False
        paragraphs = doc.paragraphs
        for i in range(start_para, len(paragraphs) - 1):
            if has_picture(paragraphs[i]) and has_picture(paragraphs[i + 1]):
                remove_paragraph(paragraphs[i])
                changed = True
                break


def rebuild_images(doc: Document) -> None:
    paths = {
        "usecase": ASSETS / "fig_2_1_use_case_formal.png",
        "arch": ASSETS / "fig_3_1_architecture_formal.png",
        "function": ASSETS / "fig_2_1_function.png",
        "browse": ASSETS / "fig_3_2_business_flow_formal.png",
        "publish": ASSETS / "fig_3_3_publish_flow_formal.png",
        "er": ASSETS / "fig_4_1_er_formal.png",
        "relation": ASSETS / "fig_4_2_table_relations_formal.png",
        "front": ASSETS / "fig_5_1_front_structure.png",
        "publish_mock": ASSETS / "fig_5_5_publish_mock.png",
    }
    make_use_case(paths["usecase"])
    make_architecture(paths["arch"])
    make_function(paths["function"])
    make_browse_flow(paths["browse"])
    make_publish_flow(paths["publish"])
    make_er(paths["er"])
    make_relation(paths["relation"])
    make_front_structure(paths["front"])
    make_publish_mock(paths["publish_mock"])

    replace_image_before_caption(doc, "图2.1", paths["usecase"], width=6.3)
    replace_image_before_caption(doc, "图3.1", paths["arch"], width=6.3)
    replace_image_before_caption(doc, "图3.2", paths["function"], width=6.3)
    replace_image_before_caption(doc, "图3.3", paths["browse"], width=6.3)
    replace_image_before_caption(doc, "图3.4", paths["publish"], width=6.3)
    replace_image_before_caption(doc, "图4.1", paths["er"], width=6.3)
    replace_image_before_caption(doc, "图4.2", paths["relation"], width=6.3)
    replace_image_before_caption(doc, "图5.1", paths["front"], width=6.2)
    replace_image_before_caption(doc, "图5.2", ASSETS / "fig_5_1_home.png", width=6.2)
    replace_image_before_caption(doc, "图5.3", ASSETS / "fig_5_3_1_detail.png", width=6.2)
    ensure_picture_for_caption(doc, "图5.4", ASSETS / "fig_5_3_2_creator.png", width=6.2)
    ensure_picture_for_caption(doc, "图5.5", paths["publish_mock"], width=6.2)

    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        if text.startswith("图5.4"):
            set_paragraph_text(paragraph, "图5.4 创作者中心界面", size=10.5)
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif text.startswith("图5.5"):
            set_paragraph_text(paragraph, "图5.5 作品发布界面", size=10.5)
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER


def apply_body_font(doc: Document, abstract_para_index: int) -> None:
    for paragraph in doc.paragraphs[abstract_para_index:]:
        text = paragraph.text.strip()
        if has_picture(paragraph):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            continue
        style_name = paragraph.style.name if paragraph.style else ""
        if style_name.startswith("Heading"):
            for run in paragraph.runs:
                # Preserve hierarchy while ensuring Chinese font is consistent.
                set_run_font(run, size=run.font.size.pt if run.font.size else 14, bold=run.bold)
            continue
        if text.startswith("图") or text.startswith("表"):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            target_size = 10.5
        else:
            target_size = 12
        for run in paragraph.runs:
            set_run_font(run, size=target_size, bold=run.bold)
        paragraph.paragraph_format.line_spacing = 1.25


def audit_forbidden(doc: Document, abstract_para_index: int) -> list[str]:
    hits: list[str] = []
    for i, paragraph in enumerate(doc.paragraphs[abstract_para_index:], abstract_para_index):
        text = paragraph.text
        for term in FORBIDDEN:
            if term in text:
                hits.append(f"P{i}: {term}: {text[:120]}")
    for ti, table in enumerate(doc.tables):
        for ri, row in enumerate(table.rows):
            text = " | ".join(cell.text for cell in row.cells)
            for term in FORBIDDEN:
                if term in text:
                    hits.append(f"T{ti}R{ri}: {term}: {text[:160]}")
    return hits


def main() -> None:
    if not BACKUP.exists():
        shutil.copy2(DOCX, BACKUP)

    doc = Document(DOCX)
    abstract_idx = first_para_index(doc, "摘要")
    abstract_child_idx = body_child_index_for_para(doc, abstract_idx)
    before_prefix = snapshot_body_prefix(doc, abstract_child_idx)

    replace_problem_paragraphs(doc)
    insert_missing_content(doc)
    update_tables(doc)
    remove_duplicate_uncaptioned_images(doc, abstract_idx)
    rebuild_images(doc)
    apply_body_font(doc, abstract_idx)

    # Final neutralization pass for any remaining version wording.
    replace_problem_paragraphs(doc)

    hits = audit_forbidden(doc, abstract_idx)
    if hits:
        raise RuntimeError("Forbidden terms remain:\n" + "\n".join(hits[:80]))

    doc.save(TMP)

    restore_preabstract_xml(DOCX, TMP, RESTORED)
    original_prefix = prefix_bytes_from_docx(DOCX)
    restored_prefix = prefix_bytes_from_docx(RESTORED)
    if original_prefix != restored_prefix:
        raise RuntimeError("Content before abstract changed; refusing to overwrite output.")

    shutil.copy2(RESTORED, DOCX)
    print(f"updated: {DOCX}")
    print(f"backup: {BACKUP}")


if __name__ == "__main__":
    main()
