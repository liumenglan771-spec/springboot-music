from __future__ import annotations

import copy
import shutil
import sys
import zipfile
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from lxml import etree
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(r"E:\javaCode\springbooton398")
DOCX = ROOT / "music.enhanced.docx"
BACKUP = ROOT / "music.enhanced.before-formal-wording.docx"
TMP = ROOT / "music.enhanced.formal.tmp.docx"
RESTORED = ROOT / "music.enhanced.formal.restored.docx"
ASSETS = ROOT / "thesis_assets"

NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}


def pick_font(candidates: list[str]) -> str | None:
    for item in candidates:
        if Path(item).exists():
            return item
    return None


FONT_HEI = pick_font([r"C:\Windows\Fonts\simhei.ttf", r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simsun.ttc"])
FONT_SONG = pick_font([r"C:\Windows\Fonts\simsun.ttc", r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\simhei.ttf"])


def font(size: int, bold: bool = False):
    path = FONT_HEI if bold else FONT_SONG
    return ImageFont.truetype(path, size) if path else ImageFont.load_default()


def text_w(draw: ImageDraw.ImageDraw, text: str, fnt) -> int:
    box = draw.textbbox((0, 0), text, font=fnt)
    return box[2] - box[0]


def wrap(draw: ImageDraw.ImageDraw, text: str, fnt, max_width: int) -> list[str]:
    lines: list[str] = []
    for raw in str(text).split("\n"):
        line = ""
        for ch in raw:
            trial = line + ch
            if text_w(draw, trial, fnt) <= max_width or not line:
                line = trial
            else:
                lines.append(line)
                line = ch
        lines.append(line)
    return lines


def center(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], text: str, fnt, fill) -> None:
    x1, y1, x2, y2 = box
    lines = wrap(draw, text, fnt, x2 - x1 - 20)
    line_h = getattr(fnt, "size", 18) + 8
    top = y1 + (y2 - y1 - line_h * len(lines)) / 2
    for i, line in enumerate(lines):
        draw.text((x1 + (x2 - x1 - text_w(draw, line, fnt)) / 2, top + i * line_h), line, font=fnt, fill=fill)


def make_management_mock(path: Path, title: str, menu: list[str], rows: list[str]) -> None:
    img = Image.new("RGB", (1500, 900), (248, 252, 255))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((30, 25, 1470, 875), radius=28, fill=(255, 255, 255), outline=(203, 224, 235), width=3)
    d.rounded_rectangle((30, 25, 1470, 118), radius=28, fill=(221, 239, 251), outline=(203, 224, 235), width=2)
    d.text((65, 58), title, font=font(36, True), fill=(25, 56, 78))
    d.text((65, 98), "管理员通过统一列表、检索条件和表单弹窗维护平台数据", font=font(20), fill=(70, 98, 118))

    d.rounded_rectangle((65, 160, 280, 785), radius=18, fill=(220, 235, 244), outline=(200, 220, 232), width=1)
    d.text((95, 198), "菜单", font=font(28, True), fill=(35, 66, 88))
    y = 250
    for item in menu:
        d.rounded_rectangle((90, y, 255, y + 56), radius=18, fill=(248, 252, 255), outline=(195, 215, 228), width=1)
        center(d, (90, y, 255, y + 56), item, font(22), (38, 78, 105))
        y += 78

    d.rounded_rectangle((330, 160, 1420, 260), radius=18, fill=(248, 252, 255), outline=(195, 215, 228), width=1)
    d.rounded_rectangle((365, 195, 785, 232), radius=18, fill=(255, 255, 255), outline=(195, 215, 228), width=1)
    d.text((395, 202), "搜索 / 筛选 / 关键字", font=font(19), fill=(100, 130, 150))
    d.rounded_rectangle((1240, 190, 1370, 236), radius=20, fill=(83, 166, 222), outline=(83, 166, 222))
    center(d, (1240, 190, 1370, 236), "查询", font(22, True), "white")

    y = 300
    for idx, item in enumerate(rows, 1):
        d.rounded_rectangle((360, y, 1390, y + 90), radius=16, fill=(255, 255, 255), outline=(210, 226, 236), width=1)
        d.rounded_rectangle((385, y + 15, 465, y + 75), radius=16, fill=(220, 239, 252), outline=(190, 216, 232), width=1)
        center(d, (385, y + 15, 465, y + 75), f"{idx:02d}", font(24, True), (38, 132, 203))
        d.text((500, y + 22), item, font=font(24, True), fill=(35, 66, 88))
        d.text((500, y + 54), "列表查询、查看、编辑、删除与审核记录维护", font=font(18), fill=(96, 126, 146))
        d.rounded_rectangle((1260, y + 28, 1358, y + 62), radius=16, fill=(239, 247, 252), outline=(198, 217, 230), width=1)
        center(d, (1260, y + 28, 1358, y + 62), "查看", font(17), (50, 86, 110))
        y += 112

    d.text((65, 820), "页面对应管理端通用列表结构，适用于分页检索、数据维护与审核处理。", font=font(20), fill=(78, 101, 118))
    img.save(path)


def paragraph_text_xml(element) -> str:
    return "".join(element.xpath(".//w:t/text()", namespaces=NS)).replace(" ", "")


def abstract_child_index_xml(root) -> int:
    body = root.find("w:body", NS)
    if body is None:
        raise RuntimeError("document body not found")
    for index, child in enumerate(list(body)):
        if child.tag == f"{{{NS['w']}}}p" and "摘要" in paragraph_text_xml(child):
            return index
    raise RuntimeError("abstract paragraph not found")


def prefix_bytes(docx_path: Path) -> list[bytes]:
    with zipfile.ZipFile(docx_path) as zf:
        root = etree.fromstring(zf.read("word/document.xml"))
    body = root.find("w:body", NS)
    if body is None:
        raise RuntimeError("document body not found")
    idx = abstract_child_index_xml(root)
    return [etree.tostring(child, encoding="utf-8") for child in list(body)[:idx]]


def restore_preabstract(source_docx: Path, edited_docx: Path, output_docx: Path) -> None:
    with zipfile.ZipFile(source_docx, "r") as source_zip:
        source_xml = etree.fromstring(source_zip.read("word/document.xml"))
    with zipfile.ZipFile(edited_docx, "r") as edited_zip:
        edited_xml = etree.fromstring(edited_zip.read("word/document.xml"))

    source_body = source_xml.find("w:body", NS)
    edited_body = edited_xml.find("w:body", NS)
    if source_body is None or edited_body is None:
        raise RuntimeError("document body not found")

    source_idx = abstract_child_index_xml(source_xml)
    edited_idx = abstract_child_index_xml(edited_xml)
    for child in list(edited_body)[:edited_idx]:
        edited_body.remove(child)
    for offset, child in enumerate(list(source_body)[:source_idx]):
        edited_body.insert(offset, copy.deepcopy(child))

    new_xml = etree.tostring(edited_xml, xml_declaration=True, encoding="UTF-8", standalone="yes")
    with zipfile.ZipFile(edited_docx, "r") as edited_zip, zipfile.ZipFile(output_docx, "w", zipfile.ZIP_DEFLATED) as out_zip:
        for item in edited_zip.infolist():
            out_zip.writestr(item, new_xml if item.filename == "word/document.xml" else edited_zip.read(item.filename))


def clear_paragraph(paragraph) -> None:
    p = paragraph._p
    for child in list(p):
        if child.tag != qn("w:pPr"):
            p.remove(child)


def set_run_font(run, size: float | None = 12, bold: bool | None = None) -> None:
    run.font.name = "Times New Roman"
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "宋体")
    if size is not None:
        run.font.size = Pt(size)
    run.font.color.rgb = RGBColor(0, 0, 0)
    if bold is not None:
        run.font.bold = bold


def replace_paragraph_text(paragraph, text: str) -> None:
    is_heading = paragraph.style.name.startswith("Heading") if paragraph.style else False
    is_caption = text.strip().startswith(("图", "表"))
    clear_paragraph(paragraph)
    run = paragraph.add_run(text)
    if is_heading:
        set_run_font(run, size=None, bold=True)
    elif is_caption:
        set_run_font(run, size=10.5, bold=True)
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    else:
        set_run_font(run, size=12)


def has_picture(paragraph) -> bool:
    return bool(paragraph._element.xpath(".//a:blip/@r:embed"))


ORDERED_REPLACEMENTS = [
    ("前后端分离", "前端与服务端分离"),
    ("前后端代码", "前端与服务端代码"),
    ("前后端交互", "前端与服务端交互"),
    ("前后端联调", "前端与服务端联调"),
    ("后端工程", "服务端工程"),
    ("后端接口", "服务端接口"),
    ("后端处理", "服务端处理"),
    ("后端控制器", "服务端控制器"),
    ("后端服务", "服务端服务"),
    ("后端逻辑", "服务端逻辑"),
    ("后端按照", "服务端按照"),
    ("后端采用", "服务端采用"),
    ("后端以", "服务端以"),
    ("后端将", "服务端将"),
    ("后端会", "服务端会"),
    ("后端先", "服务端先"),
    ("后端根据", "服务端根据"),
    ("后端读取", "服务端读取"),
    ("后端重新统计", "服务端再次统计"),
    ("后端通过", "服务端通过"),
    ("后端选择", "服务端选择"),
    ("后端", "服务端"),
    ("后台管理端", "管理端"),
    ("后台管理页面", "管理端页面"),
    ("后台管理模块", "管理端模块"),
    ("后台管理功能", "管理端功能"),
    ("后台管理需求", "管理端需求"),
    ("后台管理", "管理端"),
    ("后台页面", "管理端页面"),
    ("后台接口", "管理端接口"),
    ("后台模块", "管理端模块"),
    ("后台首页", "管理首页"),
    ("后台入口", "管理入口"),
    ("后台维护", "管理端维护"),
    ("后台审核", "管理端审核"),
    ("后台治理", "管理端治理"),
    ("后台", "管理端"),
    ("后续可以", "可以进一步"),
    ("后续可", "可进一步"),
    ("后续如果", "若进一步"),
    ("后续答辩前", "答辩前"),
    ("后续维护", "维护阶段"),
    ("后续", "进一步"),
    ("最后", "最终"),
    ("然后", "接着"),
    ("随后", "接着"),
    ("之后", "完成时"),
    ("以后", "未来"),
    ("发布后", "发布完成时"),
    ("首页后", "首页时"),
    ("登录后", "登录成功时"),
    ("登录成功后", "登录成功时"),
    ("注册后", "注册成功时"),
    ("提交后", "提交完成时"),
    ("查询后", "查询完成时"),
    ("上传后", "上传完成时"),
    ("创建后", "创建完成时"),
    ("删除后", "删除完成时"),
    ("点击后", "点击完成时"),
    ("保存后", "保存完成时"),
    ("保存文件后", "保存文件完成时"),
    ("审核后", "审核完成时"),
    ("测试后", "测试完成时"),
    ("修改后", "修改完成时"),
    ("完成后", "完成时"),
    ("访问后", "访问完成时"),
    ("进入后", "进入时"),
    ("进入系统后", "进入系统时"),
    ("验证成功后", "验证通过时"),
    ("编辑后", "编辑完成时"),
    ("Token 后访问", "Token 并访问"),
    ("目录后", "目录并"),
    ("模块后", "模块时"),
    ("MultipartFile 后", "MultipartFile 对象时"),
    ("身份后提交", "身份并提交"),
    ("校验成功后", "校验通过时"),
    ("构建后的", "构建形成的"),
    ("添加后", "添加完成时"),
    ("点赞后", "点赞完成时"),
    ("回复后", "回复完成时"),
    ("统计后", "统计完成时"),
    ("增长后的", "增长时的"),
    ("一方面", "一方面"),
    ("另一方面", "另一角度"),
    ("后，", "完成时，"),
    ("后。", "完成时。"),
    ("后；", "完成时；"),
    ("后、", "完成时、"),
    ("补充功能", "完善内容"),
    ("补充扩展图", "关系示意图"),
    ("补充扩展", "细化说明"),
    ("补充说明", "详细说明"),
    ("补充理由", "详细理由"),
    ("补充字段", "辅助字段"),
    ("补充展示", "呈现"),
    ("补充公开浏览入口", "丰富公开浏览入口"),
    ("补充接口", "添加接口"),
    ("补充了", "承载了"),
    ("补充", "完善"),
    ("扩展名", "文件类型"),
    ("扩展表结构设计", "交互明细表结构设计"),
    ("扩展表", "交互明细表"),
    ("扩展逻辑", "运行逻辑"),
    ("扩展能力", "发展能力"),
    ("扩展价值", "发展价值"),
    ("扩展方向", "发展方向"),
    ("扩展关系", "交互明细关系"),
    ("扩展链", "明细链"),
    ("扩展", "延展"),
    ("新增时间", "创建时间"),
    ("新增分类", "添加分类"),
    ("新增资讯", "添加资讯"),
    ("新增作品", "添加作品"),
    ("新增、", "添加、"),
    ("新增和", "添加和"),
    ("新增", "添加"),
    ("更新整个目录", "重建整个目录"),
    ("更新域", "重建域"),
    ("更新点击量", "改写点击量"),
    ("更新最近点击时间", "改写最近点击时间"),
    ("更新接口", "修改接口"),
    ("更新按钮文本", "改写按钮文本"),
    ("更新页面", "改写页面"),
    ("更新到", "同步到"),
    ("同步更新", "同步改写"),
    ("重新统计", "再次统计"),
    ("重新请求", "再次请求"),
    ("刷新列表", "重载列表"),
    ("列表刷新", "列表重载"),
    ("不刷新", "未重载"),
    ("重新加载", "再次加载"),
    ("重新选择", "再次选择"),
    ("更新", "改写"),
    ("最新歌曲", "最近歌曲"),
    ("最新评论", "最近评论"),
    ("最新", "最近"),
    ("新的", "对应的"),
    ("新 Token", "有效 Token"),
    ("新记录", "创建记录"),
    ("新功能", "该能力"),
    ("新作品", "作品"),
    ("创新", "创作"),
    ("旧 Token", "历史 Token"),
    ("旧系统", "项目管理端"),
    ("旧表", "项目数据表"),
    ("旧", "原"),
]


def formalize(text: str) -> str:
    for old, new in ORDERED_REPLACEMENTS:
        text = text.replace(old, new)
    return text


def replace_image_before_caption(doc: Document, caption_prefix: str, image_path: Path, width: float = 6.2) -> None:
    for i, paragraph in enumerate(doc.paragraphs):
        if paragraph.text.strip().startswith(caption_prefix):
            j = i - 1
            while j >= 0 and not has_picture(doc.paragraphs[j]) and not doc.paragraphs[j].text.strip():
                j -= 1
            if j >= 0 and has_picture(doc.paragraphs[j]):
                clear_paragraph(doc.paragraphs[j])
                doc.paragraphs[j].alignment = WD_ALIGN_PARAGRAPH.CENTER
                doc.paragraphs[j].add_run().add_picture(str(image_path), width=Inches(width))
            return


def make_management_images(doc: Document) -> None:
    specs = [
        ("图5.6", "管理端用户管理界面", ["用户管理", "音乐分类", "音乐分享", "举报管理"], ["用户账号信息", "头像与联系方式", "作品关联记录", "账户状态维护"]),
        ("图5.7", "管理端音乐分类管理界面", ["用户管理", "音乐分类", "音乐分享", "举报管理"], ["分类名称维护", "分类检索", "排序展示", "发布选项支撑"]),
        ("图5.8", "管理端音乐资讯管理界面", ["音乐资讯", "轮播配置", "评论管理", "系统配置"], ["资讯标题与图片", "正文内容维护", "首页展示支撑", "详情页面读取"]),
        ("图5.9", "管理端举报管理界面", ["举报管理", "用户管理", "音乐分享", "评论管理"], ["举报原因查看", "详细理由查看", "审核状态填写", "审核回复记录"]),
    ]
    for prefix, title, menu, rows in specs:
        path = ASSETS / f"{prefix.replace('图', 'fig_').replace('.', '_')}_management_formal.png"
        make_management_mock(path, title, menu, rows)
        replace_image_before_caption(doc, prefix, path, width=6.2)


def apply_body_font(doc: Document, start: int) -> None:
    for paragraph in doc.paragraphs[start:]:
        if has_picture(paragraph):
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            continue
        text = paragraph.text.strip()
        if not text:
            continue
        is_heading = paragraph.style.name.startswith("Heading") if paragraph.style else False
        is_caption = text.startswith(("图", "表"))
        for run in paragraph.runs:
            if is_heading:
                set_run_font(run, size=None, bold=run.bold)
            elif is_caption:
                set_run_font(run, size=10.5, bold=True)
            else:
                set_run_font(run, size=12, bold=run.bold)
        if not is_heading and not is_caption:
            paragraph.paragraph_format.line_spacing = 1.25


def main() -> None:
    if not BACKUP.exists():
        shutil.copy2(DOCX, BACKUP)

    # Regenerate the primary diagrams with already-patched formal wording.
    sys.path.insert(0, str(ASSETS))
    import revise_music_enhanced as revise

    revise.main()

    doc = Document(DOCX)
    start = 0
    for i, p in enumerate(doc.paragraphs):
        if "摘要" in p.text.replace(" ", ""):
            start = i
            break

    for paragraph in doc.paragraphs[start:]:
        if has_picture(paragraph):
            continue
        text = paragraph.text
        fixed = formalize(text)
        if fixed != text:
            replace_paragraph_text(paragraph, fixed)

    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                text = cell.text
                fixed = formalize(text)
                if fixed != text:
                    cell.text = fixed
                for p in cell.paragraphs:
                    for run in p.runs:
                        set_run_font(run, size=8.5 if len(cell.text) > 45 else 9, bold=run.bold)

    make_management_images(doc)
    apply_body_font(doc, start)
    doc.save(TMP)

    restore_preabstract(DOCX, TMP, RESTORED)
    if prefix_bytes(DOCX) != prefix_bytes(RESTORED):
        raise RuntimeError("pre-abstract content changed")
    shutil.copy2(RESTORED, DOCX)

    forbidden = ["旧", "新", "后", "补充", "扩展", "新版", "新后端", "旧后端", "补充功能", "补充扩展图"]
    check_doc = Document(DOCX)
    hits: list[str] = []
    for i, paragraph in enumerate(check_doc.paragraphs[start:], start):
        if has_picture(paragraph):
            continue
        for term in forbidden:
            if term in paragraph.text:
                hits.append(f"P{i}: {term}: {paragraph.text[:120]}")
    for ti, table in enumerate(check_doc.tables):
        for ri, row in enumerate(table.rows):
            text = " | ".join(cell.text for cell in row.cells)
            for term in forbidden:
                if term in text:
                    hits.append(f"T{ti}R{ri}: {term}: {text[:120]}")
    if hits:
        raise RuntimeError("forbidden wording remains:\n" + "\n".join(hits[:100]))
    print(f"updated: {DOCX}")
    print(f"backup: {BACKUP}")


if __name__ == "__main__":
    main()
