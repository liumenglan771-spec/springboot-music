from pathlib import Path
import textwrap

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
OUT_PNG = ROOT / "fig_3_1_database_flow_clean.png"
OUT_SVG = ROOT / "fig_3_1_database_flow_clean.svg"

W, H = 2300, 1180
BOX_W, BOX_H = 360, 128
BG = "white"
LINE = "#222222"
BOX_FILL = "white"
BOX_STROKE = "#222222"

FONT_PATH = Path(r"C:\Windows\Fonts\simhei.ttf")
FONT = ImageFont.truetype(str(FONT_PATH), 26)
SMALL_FONT = ImageFont.truetype(str(FONT_PATH), 23)
TINY_FONT = ImageFont.truetype(str(FONT_PATH), 20)


nodes = {
    "users": (70, 80, ["users", "（管理员表）", "用于保存管理员账号"]),
    "yonghu": (70, 260, ["yonghu", "（用户表）", "用于记录普通用户资料"]),
    "yinlefenlei": (70, 500, ["yinlefenlei", "（音乐分类表）", "用于输入音乐分类"]),
    "news": (70, 840, ["news", "（音乐资讯表）", "用于发布平台资讯"]),
    "config": (500, 840, ["config", "（配置表）", "用于维护轮播和配置"]),
    "token": (560, 170, ["token", "（登录凭证表）", "用于保存登录会话"]),
    "yinlefenxiang": (560, 500, ["yinlefenxiang", "（音乐分享表）", "用于保存原创歌曲信息"]),
    "discuss": (1050, 280, ["discussyinlefenxiang", "（歌曲评论表）", "用于记录歌曲评论"]),
    "storeup": (1050, 500, ["storeup", "（收藏点赞表）", "用于记录收藏点赞"]),
    "jubao": (1050, 720, ["jubao", "（举报表）", "用于记录作品或评论举报"]),
    "comment_like": (1540, 170, ["music_comment_like", "（评论点赞表）", "用于记录评论点赞"]),
    "comment_reply": (1540, 360, ["music_comment_reply", "（评论回复表）", "用于记录评论回复"]),
    "comment_report": (1540, 550, ["music_comment_report", "（评论举报表）", "用于记录评论举报"]),
    "notice_read": (1880, 720, ["music_notification_read", "（通知已读表）", "用于记录通知已读状态"]),
}

edges = [
    ("users", "token"),
    ("yonghu", "token"),
    ("yonghu", "yinlefenxiang"),
    ("yinlefenlei", "yinlefenxiang"),
    ("yinlefenxiang", "discuss"),
    ("yinlefenxiang", "storeup"),
    ("yinlefenxiang", "jubao"),
    ("discuss", "comment_like"),
    ("discuss", "comment_reply"),
    ("discuss", "comment_report"),
    ("jubao", "notice_read"),
]


def rect(key):
    x, y, _ = nodes[key]
    return x, y, x + BOX_W, y + BOX_H


def center(key):
    x1, y1, x2, y2 = rect(key)
    return (x1 + x2) // 2, (y1 + y2) // 2


def side_point(key, side):
    x1, y1, x2, y2 = rect(key)
    if side == "right":
        return x2, (y1 + y2) // 2
    if side == "left":
        return x1, (y1 + y2) // 2
    raise ValueError(side)


def route(src, dst):
    sx, sy = side_point(src, "right")
    dx, dy = side_point(dst, "left")
    if sx <= dx:
        mx = (sx + dx) // 2
    else:
        mx = sx + 46
    return [(sx, sy), (mx, sy), (mx, dy), (dx, dy)]


def arrow(draw, x, y):
    draw.polygon([(x, y), (x - 13, y - 7), (x - 13, y + 7)], fill=LINE)


def draw_text_center(draw, box, lines):
    x1, y1, x2, y2 = box
    prepared = lines[:]
    heights = []
    widths = []
    fonts = []
    for i, line in enumerate(prepared):
        font = TINY_FONT if len(line) > 18 else (SMALL_FONT if len(line) > 13 else FONT)
        bbox = draw.textbbox((0, 0), line, font=font)
        widths.append(bbox[2] - bbox[0])
        heights.append(bbox[3] - bbox[1])
        fonts.append(font)
    line_gap = 12
    total_h = sum(heights) + line_gap * (len(prepared) - 1)
    y = y1 + (BOX_H - total_h) / 2 - 3
    for line, width, height, font in zip(prepared, widths, heights, fonts):
        draw.text((x1 + (BOX_W - width) / 2, y), line, fill="black", font=font)
        y += height + line_gap


def make_png():
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)
    for src, dst in edges:
        pts = route(src, dst)
        draw.line(pts, fill=LINE, width=3, joint="curve")
        arrow(draw, pts[-1][0], pts[-1][1])
    for key in nodes:
        x1, y1, x2, y2 = rect(key)
        draw.rectangle((x1, y1, x2, y2), fill=BOX_FILL, outline=BOX_STROKE, width=3)
        draw_text_center(draw, (x1, y1, x2, y2), nodes[key][2])
    img.save(OUT_PNG, dpi=(300, 300))


def esc(text):
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def make_svg():
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        '<rect x="0" y="0" width="100%" height="100%" fill="white"/>',
        '<defs><marker id="arrow" markerWidth="12" markerHeight="8" refX="11" refY="4" orient="auto" markerUnits="strokeWidth"><path d="M0,0 L12,4 L0,8 Z" fill="#222222"/></marker></defs>',
    ]
    for src, dst in edges:
        pts = route(src, dst)
        d = " ".join(("M" if i == 0 else "L") + f"{x},{y}" for i, (x, y) in enumerate(pts))
        parts.append(f'<path d="{d}" fill="none" stroke="#222222" stroke-width="3" marker-end="url(#arrow)"/>')
    for key, (x, y, lines) in nodes.items():
        parts.append(f'<rect x="{x}" y="{y}" width="{BOX_W}" height="{BOX_H}" fill="white" stroke="#222222" stroke-width="3"/>')
        prepared = []
        for line in lines:
            prepared.append(line)
        line_h = 33
        total_h = line_h * len(prepared)
        start_y = y + (BOX_H - total_h) / 2 + 20
        for i, line in enumerate(prepared):
            size = 20 if len(line) > 18 else (22 if len(line) > 13 else 25)
            parts.append(
                f'<text x="{x + BOX_W / 2}" y="{start_y + i * line_h}" '
                f'font-family="SimHei, SimSun, sans-serif" font-size="{size}" '
                f'text-anchor="middle" fill="black">{esc(line)}</text>'
            )
    parts.append("</svg>")
    OUT_SVG.write_text("\n".join(parts), encoding="utf-8")


if __name__ == "__main__":
    make_png()
    make_svg()
    print(OUT_PNG)
    print(OUT_SVG)
