from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
OUT_PNG = ROOT / "fig_3_1_current_database_flow.png"
OUT_SVG = ROOT / "fig_3_1_current_database_flow.svg"

W, H = 2400, 1380
BOX_W, BOX_H = 350, 122
BG = "#ffffff"
LINE = "#5a5a5a"
BOX_FILL = "#ffffff"
BOX_STROKE = "#4a4a4a"
TEXT = "#111111"


def font(size):
    candidates = [
        Path(r"C:\Windows\Fonts\simhei.ttf"),
        Path(r"C:\Windows\Fonts\msyh.ttc"),
        Path(r"C:\Windows\Fonts\simsun.ttc"),
    ]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


FONT_NAME = font(26)
FONT_CN = font(24)
FONT_USE = font(22)
FONT_SMALL = font(20)


nodes = {
    "admins": (70, 90, ["admins", "（管理员表）", "用于保存后台管理员账号"]),
    "users": (70, 270, ["users", "（用户信息表）", "用于记录平台注册用户资料"]),
    "categories": (70, 520, ["categories", "（音乐分类表）", "用于维护歌曲分类信息"]),
    "banners": (70, 860, ["banners", "（轮播图表）", "用于保存首页轮播图片"]),
    "articles": (70, 1080, ["articles", "（音乐资讯表）", "用于发布平台资讯内容"]),
    "auth_tokens": (520, 180, ["auth_tokens", "（登录凭证表）", "用于保存用户登录会话"]),
    "songs": (520, 520, ["songs", "（歌曲信息表）", "用于保存原创歌曲资料"]),
    "comments": (990, 330, ["comments", "（歌曲评论表）", "用于记录歌曲评论内容"]),
    "interactions": (990, 560, ["interactions", "（收藏点赞表）", "用于记录收藏与点赞"]),
    "reports": (990, 790, ["reports", "（内容举报表）", "用于记录歌曲或评论举报"]),
    "comment_likes": (1460, 170, ["comment_likes", "（评论点赞表）", "用于记录评论点赞"]),
    "comment_replies": (1460, 380, ["comment_replies", "（评论回复表）", "用于记录评论回复"]),
    "comment_reports": (1460, 590, ["comment_reports", "（评论举报表）", "用于记录评论专项举报"]),
    "notice_reads": (1885, 790, ["notice_reads", "（通知已读表）", "用于记录通知已读状态"]),
}

edges = [
    ("admins", "auth_tokens"),
    ("users", "auth_tokens"),
    ("users", "songs"),
    ("categories", "songs"),
    ("songs", "comments"),
    ("songs", "interactions"),
    ("songs", "reports"),
    ("comments", "comment_likes"),
    ("comments", "comment_replies"),
    ("comments", "comment_reports"),
    ("reports", "notice_reads"),
    ("comment_reports", "notice_reads"),
]


def rect(key):
    x, y, _ = nodes[key]
    return x, y, x + BOX_W, y + BOX_H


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
    mx = (sx + dx) // 2
    return [(sx, sy), (mx, sy), (mx, dy), (dx, dy)]


def top_point(key):
    x1, y1, x2, _ = rect(key)
    return (x1 + x2) // 2, y1


def custom_route(src, dst):
    if (src, dst) == ("comment_reports", "notice_reads"):
        sx, sy = side_point(src, "right")
        dx, dy = top_point(dst)
        return [(sx, sy), (dx, sy), (dx, dy)], "down"
    return route(src, dst), "right"


def arrow(draw, x, y, direction="right"):
    if direction == "down":
        draw.polygon([(x, y), (x - 10, y - 18), (x + 10, y - 18)], fill=LINE)
        return
    draw.polygon([(x, y), (x - 18, y - 10), (x - 18, y + 10)], fill=LINE)


def choose_font(line, index):
    if index == 0:
        return FONT_SMALL if len(line) > 15 else FONT_NAME
    if index == 1:
        return FONT_CN
    return FONT_SMALL if len(line) > 14 else FONT_USE


def draw_text_center(draw, box, lines):
    x1, y1, x2, y2 = box
    prepared = []
    for index, line in enumerate(lines):
        current_font = choose_font(line, index)
        bbox = draw.textbbox((0, 0), line, font=current_font)
        prepared.append((line, current_font, bbox[2] - bbox[0], bbox[3] - bbox[1]))

    line_gap = 10
    total_h = sum(item[3] for item in prepared) + line_gap * (len(prepared) - 1)
    y = y1 + (BOX_H - total_h) / 2 - 2
    for line, current_font, width, height in prepared:
        draw.text((x1 + (BOX_W - width) / 2, y), line, fill=TEXT, font=current_font)
        y += height + line_gap


def make_png():
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    for src, dst in edges:
        pts, direction = custom_route(src, dst)
        draw.line(pts, fill=LINE, width=5, joint="curve")
        arrow(draw, pts[-1][0], pts[-1][1], direction)

    for key in nodes:
        x1, y1, x2, y2 = rect(key)
        draw.rounded_rectangle(
            (x1, y1, x2, y2),
            radius=5,
            fill=BOX_FILL,
            outline=BOX_STROKE,
            width=4,
        )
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
        f'<rect x="0" y="0" width="100%" height="100%" fill="{BG}"/>',
        '<defs><marker id="arrow" markerWidth="13" markerHeight="9" refX="12" refY="4.5" orient="auto" markerUnits="strokeWidth"><path d="M0,0 L13,4.5 L0,9 Z" fill="#333333"/></marker></defs>',
    ]
    for src, dst in edges:
        pts, _ = custom_route(src, dst)
        d = " ".join(("M" if i == 0 else "L") + f"{x},{y}" for i, (x, y) in enumerate(pts))
        parts.append(f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="5" marker-end="url(#arrow)"/>')
    for _, (x, y, lines) in nodes.items():
        parts.append(
            f'<rect x="{x}" y="{y}" width="{BOX_W}" height="{BOX_H}" rx="5" ry="5" '
            f'fill="{BOX_FILL}" stroke="{BOX_STROKE}" stroke-width="4"/>'
        )
        sizes = [24 if len(lines[0]) > 15 else 26, 24, 20 if len(lines[2]) > 14 else 22]
        start_y = y + 35
        for i, (line, size) in enumerate(zip(lines, sizes)):
            parts.append(
                f'<text x="{x + BOX_W / 2}" y="{start_y + i * 34}" '
                f'font-family="SimHei, Microsoft YaHei, SimSun, sans-serif" font-size="{size}" '
                f'text-anchor="middle" fill="{TEXT}">{esc(line)}</text>'
            )
    parts.append("</svg>")
    OUT_SVG.write_text("\n".join(parts), encoding="utf-8")


if __name__ == "__main__":
    make_png()
    make_svg()
    print(OUT_PNG)
    print(OUT_SVG)
