# -*- coding: utf-8 -*-
from __future__ import annotations

import re
import shutil
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from docx.table import Table
from docx.text.paragraph import Paragraph


ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "music.enhanced.template-structure.docx"
TMP = ROOT / "music.enhanced.template-structure.chapter5-code.tmp.docx"
FINAL_COPY = ROOT / "music.enhanced.template-structure.chapter5-code.docx"
FALLBACK_BACKUP = ROOT / "music.enhanced.template-structure.before-chapter5-code.docx"

FONT_SONG = "\u5b8b\u4f53"
FONT_HEI = "\u9ed1\u4f53"
FONT_ROMAN = "Times New Roman"

FRONT_HEADINGS = {
    "\u6458\u8981",
    "abstract",
    "\u76ee\u5f55",
    "\u7ed3\u8bba",
    "\u53c2\u8003\u6587\u732e",
    "\u81f4\u8c22",
}

CODE_LABELS = {
    "\u521b\u4f5c\u8005\u4e2d\u5fc3\u4f5c\u54c1\u7ba1\u7406\u4ee3\u7801\uff1a",
    "\u6d88\u606f\u901a\u77e5\u4ee3\u7801\uff1a",
    "\u97f3\u4e50\u4e92\u52a8\u4ee3\u7801\uff1a",
    "\u7ba1\u7406\u7aef\u5de5\u4f5c\u53f0\u4ee3\u7801\uff1a",
    "\u7ba1\u7406\u7aef\u5217\u8868\u7ba1\u7406\u4ee3\u7801\uff1a",
    "\u6e38\u5ba2\u53d1\u73b0\u97f3\u4e50\u4ee3\u7801\uff1a",
}

PLACEHOLDER_MARKS = [
    "\uff08\u9700\u8981\u4f60\u6765\u8865\u5145\u7684\u90e8\u5206\uff09",
    "\u951b\u5809\u6e36\u7476\u4f60\u6d89\u67e5\u8865\u5157\u7684\u90fd\u3115\u57a9\u951b\u5866",
]

CODE_SECTIONS = [
    {
        "anchor": "\u56fe5.5 \u7528\u6237\u7aef\u4e2a\u4eba\u8d44\u6599\u754c\u9762",
        "label": "\u521b\u4f5c\u8005\u4e2d\u5fc3\u4f5c\u54c1\u7ba1\u7406\u4ee3\u7801\uff1a",
        "file": "CreatorCenter.vue:",
        "code": [
            "async function loadFavorites() {",
            '  const { data } = await http({ url: "/api/user/music/favorites/songs", method: "get" });',
            "  favoriteRows.value = data?.data || [];",
            "  await hydrateDurations(favoriteRows.value);",
            "}",
            "async function loadMySongs() {",
            '  const { data } = await http({ url: "/api/user/music/my-songs", method: "get" });',
            "  workRows.value = data?.data || [];",
            "  await hydrateDurations(workRows.value);",
            "}",
            "async function submitPublish() {",
            "  if (!publishForm.yinlemingcheng || !publishForm.categories || !publishForm.yinleshipin) {",
            "    ElMessage.warning(T.publishMissing);",
            "    return;",
            "  }",
            "  publishing.value = true;",
            "  try {",
            "    if (editingSongId.value) {",
            "      await http({",
            "        url: `/api/user/music/my-songs/${editingSongId.value}/update`,",
            '        method: "post",',
            "        data: { ...publishForm },",
            "      });",
            "    } else {",
            '      await http({ url: "/api/user/music/my-songs", method: "post", data: { ...publishForm } });',
            "    }",
            "    publishDialogVisible.value = false;",
            "    await loadMySongs();",
            "  } finally {",
            "    publishing.value = false;",
            "  }",
            "}",
        ],
    },
    {
        "anchor": "\u56fe5.5 \u7528\u6237\u7aef\u6d88\u606f\u901a\u77e5\u754c\u9762",
        "label": "\u6d88\u606f\u901a\u77e5\u4ee3\u7801\uff1a",
        "file": "CreatorCenter.vue:",
        "code": [
            "async function loadNotifications() {",
            "  notificationLoading.value = true;",
            "  try {",
            "    const [{ data: notificationResp }, { data: readStateResp }] = await Promise.all([",
            '      http({ url: "/api/user/music/notifications", method: "get" }),',
            '      http({ url: "/api/user/music/notifications/read-state", method: "get" }),',
            "    ]);",
            "    const payload = notificationResp?.data || {};",
            "    const readKeys = readStateResp?.data?.keys || [];",
            "    notifications.value = applyNotificationReadState((payload.list || []).map(formatNotification), readKeys);",
            "    syncNotificationCount();",
            "  } finally {",
            "    notificationLoading.value = false;",
            "  }",
            "}",
            "async function markNotificationRead(item) {",
            "  if (!item || item.read) return;",
            "  const { data } = await http({",
            '    url: "/api/user/music/notifications/read",',
            '    method: "post",',
            "    data: { notificationKey: item.notificationKey },",
            "  });",
            "  if (data?.code !== 0) return;",
            "  item.read = true;",
            "  syncNotificationCount();",
            "}",
        ],
    },
    {
        "anchor": "\u56fe5.5 \u7528\u6237\u7aef\u97f3\u4e50\u4e92\u52a8\u754c\u9762",
        "label": "\u97f3\u4e50\u4e92\u52a8\u4ee3\u7801\uff1a",
        "file": "SongDetail.vue:",
        "code": [
            "async function toggleFavorite() {",
            "  if (!ensureLogin()) return;",
            "  const { data } = await http({ url: `/api/user/music/songs/${songId.value}/favorite`, method: \"post\" });",
            "  favorited.value = !!data?.data?.favorited;",
            "  ElMessage.success(favorited.value ? T.msgFavorited : T.msgUnfavorited);",
            "}",
            "async function likeSong() {",
            "  if (!ensureLogin()) return;",
            "  const { data } = await http({ url: `/api/user/music/songs/${songId.value}/like`, method: \"post\" });",
            "  liked.value = !!data?.data?.liked;",
            "  if (song.value && data?.data?.likeCount != null) {",
            "    song.value.thumbsupnum = Number(data.data.likeCount || 0);",
            "  }",
            "  ElMessage.success(T.msgLiked);",
            "}",
            "async function submitSongReport() {",
            "  if (!ensureLogin()) return;",
            "  if (!songReportReason.value) {",
            "    ElMessage.warning(T.reportSongPlaceholder);",
            "    return;",
            "  }",
            "  const { data } = await http({",
            "    url: `/api/user/music/songs/${songId.value}/report`,",
            '    method: "post",',
            "    data: { reason: songReportReason.value, detail: songReportReason.value },",
            "  });",
            "  if (data?.code === 0) closeSongReportDialog();",
            "}",
        ],
    },
    {
        "anchor": "\u56fe5.4 \u7ba1\u7406\u7aef\u5de5\u4f5c\u53f0\u754c\u9762",
        "label": "\u7ba1\u7406\u7aef\u5de5\u4f5c\u53f0\u4ee3\u7801\uff1a",
        "file": "DashboardController.java:",
        "code": [
            '@GetMapping("/dashboard")',
            "public R dashboard(HttpServletRequest request) {",
            "    AuthUser authUser = RequestAuthHolder.getRequiredUser(request);",
            "    Map<String, Object> data = new LinkedHashMap<>();",
            '    data.put("viewer", Map.of(',
            '            "role", authUser.role(),',
            '            "username", authUser.username(),',
            '            "tableName", authUser.tableName()',
            "    ));",
            '    data.put("summary", summary());',
            '    data.put("trend", trend());',
            '    data.put("categoryDistribution", categoryDistribution());',
            '    data.put("recentSongs", recentSongs());',
            '    data.put("pendingReports", pendingReports());',
            '    data.put("recentComments", recentComments());',
            "    return R.ok().putValue(\"data\", data);",
            "}",
            "private Map<String, Object> summary() {",
            "    Map<String, Object> summary = new LinkedHashMap<>();",
            '    summary.put("userCount", queryLong("select count(*) from users"));',
            '    summary.put("songCount", queryLong("select count(*) from songs"));',
            '    summary.put("reportCount", queryLong("select count(*) from reports"));',
            '    summary.put("commentCount", queryLong("select count(*) from comments"));',
            "    return summary;",
            "}",
        ],
    },
    {
        "anchor": "\u56fe5.7 \u7ba1\u7406\u7aef\u7ba1\u7406\u5458\u8d26\u53f7\u7ba1\u7406\u754c\u9762",
        "label": "\u7ba1\u7406\u7aef\u5217\u8868\u7ba1\u7406\u4ee3\u7801\uff1a",
        "file": "useAdminListPage.js:",
        "code": [
            "async function getDataList() {",
            "  dataListLoading.value = true;",
            "  try {",
            "    const result = await fetchPageData({",
            "      pageIndex: pageIndex.value,",
            "      pageSize: pageSize.value,",
            "      searchForm,",
            "    });",
            "    dataList.value = result?.list || [];",
            "    totalPage.value = result?.total || 0;",
            "  } finally {",
            "    dataListLoading.value = false;",
            "  }",
            "}",
            "function search() {",
            "  pageIndex.value = 1;",
            "  getDataList();",
            "}",
            "function addOrUpdateHandler(id, type) {",
            "  showFlag.value = false;",
            "  addOrUpdateFlag.value = true;",
            '  const currentType = type || (id ? "else" : "");',
            "  nextTick(() => openForm?.(id, currentType));",
            "}",
        ],
    },
    {
        "anchor": "\u56fe5.9\u97f3\u4e50\u8be6\u60c5\u754c\u9762",
        "label": "\u6e38\u5ba2\u53d1\u73b0\u97f3\u4e50\u4ee3\u7801\uff1a",
        "file": "Discover.vue:",
        "code": [
            "async function fetchSongPage(nextPage = 1) {",
            "  const { data } = await http({",
            '    url: "/api/public/songs",',
            '    method: "get",',
            "    params: {",
            "      page: nextPage,",
            "      limit: 8,",
            "      keyword: query.keyword || undefined,",
            "      category: query.category || undefined,",
            "      sort: query.sort,",
            "    },",
            "  });",
            "  const pageData = data?.data || {};",
            "  songs.value = pageData.list || [];",
            "  page.value = Number(pageData.currPage || nextPage || 1);",
            "  totalPage.value = Number(pageData.totalPage || 1);",
            "}",
        ],
    },
]


def compact(text: str) -> str:
    return re.sub(r"[\s\u3000]+", "", text or "")


def has_image(paragraph: Paragraph) -> bool:
    return bool(
        paragraph._p.findall(".//" + qn("w:drawing"))
        or paragraph._p.findall(".//" + qn("w:pict"))
    )


def iter_blocks(doc: Document):
    for child in doc.element.body.iterchildren():
        if child.tag == qn("w:p"):
            yield Paragraph(child, doc)
        elif child.tag == qn("w:tbl"):
            yield Table(child, doc)


def paragraph_text(paragraph: Paragraph) -> str:
    return paragraph.text.strip()


def set_rfonts(run, east_asia: str = FONT_SONG, western: str = FONT_ROMAN) -> None:
    r_pr = run._r.get_or_add_rPr()
    r_fonts = r_pr.rFonts
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.insert(0, r_fonts)
    r_fonts.set(qn("w:ascii"), western)
    r_fonts.set(qn("w:hAnsi"), western)
    r_fonts.set(qn("w:cs"), western)
    r_fonts.set(qn("w:eastAsia"), east_asia)


def format_run(run, size_pt: float = 12, east_asia: str = FONT_SONG, bold: bool = False) -> None:
    run.font.name = FONT_ROMAN
    set_rfonts(run, east_asia=east_asia)
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.color.rgb = RGBColor(0, 0, 0)


def ensure_spacing_at_least_20(paragraph: Paragraph) -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    spacing = p_pr.find(qn("w:spacing"))
    if spacing is None:
        spacing = OxmlElement("w:spacing")
        p_pr.append(spacing)
    spacing.set(qn("w:before"), "0")
    spacing.set(qn("w:after"), "0")
    spacing.set(qn("w:line"), "400")
    spacing.set(qn("w:lineRule"), "atLeast")


def set_body_format(paragraph: Paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p_pr = paragraph._p.get_or_add_pPr()
    ind = p_pr.find(qn("w:ind"))
    if ind is None:
        ind = OxmlElement("w:ind")
        p_pr.append(ind)
    for attr in ("w:firstLine", "w:hanging", "w:firstLineChars", "w:hangingChars"):
        ind.attrib.pop(qn(attr), None)
    ind.set(qn("w:firstLineChars"), "200")
    ensure_spacing_at_least_20(paragraph)
    for run in paragraph.runs:
        format_run(run, size_pt=12)


def set_label_format(paragraph: Paragraph) -> None:
    paragraph.style = "Normal"
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_pr = paragraph._p.get_or_add_pPr()
    ind = p_pr.find(qn("w:ind"))
    if ind is not None:
        p_pr.remove(ind)
    ensure_spacing_at_least_20(paragraph)
    for run in paragraph.runs:
        format_run(run, size_pt=12)


def set_code_format(paragraph: Paragraph) -> None:
    paragraph.style = "Normal"
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_pr = paragraph._p.get_or_add_pPr()
    ind = p_pr.find(qn("w:ind"))
    if ind is None:
        ind = OxmlElement("w:ind")
        p_pr.append(ind)
    for attr in ("w:firstLineChars", "w:hanging", "w:hangingChars"):
        ind.attrib.pop(qn(attr), None)
    ind.set(qn("w:firstLine"), "420")
    ensure_spacing_at_least_20(paragraph)
    for run in paragraph.runs:
        format_run(run, size_pt=12)


def add_paragraph_after(paragraph: Paragraph, text: str = "") -> Paragraph:
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    new_para = Paragraph(new_p, paragraph._parent)
    if text:
        run = new_para.add_run(text)
        format_run(run, size_pt=12)
    return new_para


def find_anchor(doc: Document, anchor_text: str) -> Paragraph:
    matches = [p for p in doc.paragraphs if paragraph_text(p) == anchor_text]
    if len(matches) != 1:
        raise RuntimeError(f"anchor not unique: {anchor_text!r}, matches={len(matches)}")
    return matches[0]


def find_latest_backup() -> Path:
    candidates = sorted(ROOT.glob("music.enhanced.template-structure.before-final-chapter5-code-*.docx"))
    if candidates:
        return candidates[-1]
    if FALLBACK_BACKUP.exists():
        return FALLBACK_BACKUP
    raise FileNotFoundError("no chapter 5 backup found")


def find_abstract_block_index(doc: Document) -> int:
    for idx, block in enumerate(iter_blocks(doc)):
        if isinstance(block, Paragraph) and compact(block.text) == "\u6458\u8981":
            return idx
    raise RuntimeError("abstract heading not found")


def block_text(block) -> str:
    if isinstance(block, Paragraph):
        return block.text
    if isinstance(block, Table):
        return "\n".join("\t".join(cell.text for cell in row.cells) for row in block.rows)
    return ""


def pre_abstract_text_blocks(doc: Document) -> list[str]:
    blocks = list(iter_blocks(doc))
    abstract_idx = find_abstract_block_index(doc)
    return [block_text(block) for block in blocks[:abstract_idx]]


def inline_extents(doc: Document) -> list[tuple[str | None, str | None]]:
    result: list[tuple[str | None, str | None]] = []
    for extent in doc.element.body.xpath(".//*[local-name()='extent' and namespace-uri()='http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing']"):
        result.append((extent.get("cx"), extent.get("cy")))
    return result


def image_paragraph_props(doc: Document) -> list[str]:
    props: list[str] = []
    for paragraph in doc.paragraphs:
        if has_image(paragraph):
            props.append(paragraph._p.pPr.xml if paragraph._p.pPr is not None else "")
    return props


def is_code_display_paragraph(paragraph: Paragraph, code_mode: bool) -> tuple[bool, bool]:
    text = paragraph.text.strip()
    if text in CODE_LABELS:
        return True, True
    if code_mode:
        if not text:
            return True, False
        style_name = paragraph.style.name if paragraph.style is not None else ""
        if style_name.startswith("Heading"):
            return False, False
        return True, True
    return False, False


def is_body_paragraph(paragraph: Paragraph, started: bool, code_mode: bool) -> bool:
    if not started or code_mode:
        return False
    text = paragraph.text.strip()
    if not text or has_image(paragraph):
        return False
    style_name = paragraph.style.name if paragraph.style is not None else ""
    if style_name.startswith("Heading") or style_name in {"Caption", "toc 1", "toc 2", "toc 3"}:
        return False
    c = compact(text)
    if c.lower() in FRONT_HEADINGS:
        return False
    if c.startswith("\u5173\u952e\u8bcd") or text.lower().startswith("keywords"):
        return False
    if text.startswith(("\u56fe", "\u8868")):
        return False
    return True


def normalize_existing_body(doc: Document) -> int:
    started = False
    code_mode = False
    count = 0
    for paragraph in doc.paragraphs:
        if compact(paragraph.text) == "\u6458\u8981":
            started = True
        skip_code, code_mode = is_code_display_paragraph(paragraph, code_mode)
        if skip_code:
            continue
        if is_body_paragraph(paragraph, started, code_mode=False):
            set_body_format(paragraph)
            count += 1
    return count


def insert_code_sections(doc: Document) -> int:
    existing_labels = {p.text.strip() for p in doc.paragraphs if p.text.strip() in CODE_LABELS}
    if existing_labels:
        raise RuntimeError(f"code labels already present: {sorted(existing_labels)}")

    inserted = 0
    for section in CODE_SECTIONS:
        anchor = find_anchor(doc, section["anchor"])
        current = add_paragraph_after(anchor, section["label"])
        set_label_format(current)
        current = add_paragraph_after(current, section["file"])
        set_label_format(current)
        for line in section["code"]:
            current = add_paragraph_after(current, line)
            set_code_format(current)
        current = add_paragraph_after(current, "")
        ensure_spacing_at_least_20(current)
        inserted += 1
    return inserted


def audit_body_format(doc: Document) -> tuple[int, list[str]]:
    started = False
    code_mode = False
    checked = 0
    problems: list[str] = []
    for idx, paragraph in enumerate(doc.paragraphs):
        if compact(paragraph.text) == "\u6458\u8981":
            started = True
        skip_code, code_mode = is_code_display_paragraph(paragraph, code_mode)
        if skip_code:
            continue
        if not is_body_paragraph(paragraph, started, code_mode=False):
            continue
        checked += 1
        p_pr = paragraph._p.pPr
        ind = p_pr.find(qn("w:ind")) if p_pr is not None else None
        spacing = p_pr.find(qn("w:spacing")) if p_pr is not None else None
        first_line_chars = ind.get(qn("w:firstLineChars")) if ind is not None else None
        line = spacing.get(qn("w:line")) if spacing is not None else None
        rule = spacing.get(qn("w:lineRule")) if spacing is not None else None
        if first_line_chars != "200" or line != "400" or rule != "atLeast":
            problems.append(f"paragraph {idx}: {paragraph.text[:40]!r} firstLineChars={first_line_chars} line={line} rule={rule}")
    return checked, problems


def audit_code_format(doc: Document) -> tuple[int, list[str]]:
    code_mode = False
    checked = 0
    problems: list[str] = []
    for idx, paragraph in enumerate(doc.paragraphs):
        text = paragraph.text.strip()
        if text in CODE_LABELS:
            code_mode = True
            checked += 1
            continue
        if not code_mode:
            continue
        if not text:
            code_mode = False
            continue
        checked += 1
        p_pr = paragraph._p.pPr
        spacing = p_pr.find(qn("w:spacing")) if p_pr is not None else None
        line = spacing.get(qn("w:line")) if spacing is not None else None
        rule = spacing.get(qn("w:lineRule")) if spacing is not None else None
        if line != "400" or rule != "atLeast":
            problems.append(f"code paragraph {idx}: line={line} rule={rule}")
    return checked, problems


def count_nonwhite_shading_after_abstract(doc: Document) -> int:
    blocks = list(iter_blocks(doc))
    abstract_idx = find_abstract_block_index(doc)
    count = 0
    for block in blocks[abstract_idx:]:
        element = block._p if isinstance(block, Paragraph) else block._tbl
        for shd in element.xpath(".//*[local-name()='shd']"):
            fill = (shd.get(qn("w:fill")) or "").upper()
            if fill and fill not in {"AUTO", "FFFFFF", "FFFFFF00"}:
                count += 1
    return count


def run_qa(output_path: Path, backup_path: Path) -> dict[str, object]:
    backup_doc = Document(backup_path)
    output_doc = Document(output_path)

    pre_equal = pre_abstract_text_blocks(backup_doc) == pre_abstract_text_blocks(output_doc)
    image_props_equal = image_paragraph_props(backup_doc) == image_paragraph_props(output_doc)
    image_extents_equal = inline_extents(backup_doc) == inline_extents(output_doc)

    all_text = "\n".join(p.text for p in output_doc.paragraphs)
    placeholders = sum(all_text.count(mark) for mark in PLACEHOLDER_MARKS)
    labels = {label: all_text.count(label) for label in CODE_LABELS}
    missing_or_duplicate = {label: count for label, count in labels.items() if count != 1}
    body_checked, body_problems = audit_body_format(output_doc)
    code_checked, code_problems = audit_code_format(output_doc)
    shading_count = count_nonwhite_shading_after_abstract(output_doc)

    failures: list[str] = []
    if not pre_equal:
        failures.append("pre-abstract text changed")
    if not image_props_equal:
        failures.append("image paragraph properties changed")
    if not image_extents_equal:
        failures.append("inline image extents changed")
    if placeholders:
        failures.append(f"placeholder markers remain: {placeholders}")
    if missing_or_duplicate:
        failures.append(f"code labels missing/duplicate: {missing_or_duplicate}")
    if body_problems:
        failures.append(f"body format problems: {len(body_problems)}")
    if code_problems:
        failures.append(f"code format problems: {len(code_problems)}")
    if shading_count:
        failures.append(f"non-white shading after abstract: {shading_count}")

    if failures:
        detail = "\n".join(failures + body_problems[:10] + code_problems[:10])
        raise RuntimeError(detail)

    return {
        "pre_abstract_text_equal": pre_equal,
        "image_paragraph_props_equal": image_props_equal,
        "image_extents_equal": image_extents_equal,
        "body_paragraphs_checked": body_checked,
        "code_paragraphs_checked": code_checked,
        "post_abstract_nonwhite_shading": shading_count,
        "labels": labels,
    }


def main() -> None:
    backup_path = find_latest_backup()
    if not TARGET.exists():
        raise FileNotFoundError(TARGET)
    if not backup_path.exists():
        raise FileNotFoundError(backup_path)

    doc = Document(TARGET)
    normalized = normalize_existing_body(doc)
    inserted = insert_code_sections(doc)
    doc.save(TMP)

    qa = run_qa(TMP, backup_path)
    shutil.copy2(TMP, FINAL_COPY)
    shutil.copy2(TMP, TARGET)

    print(f"backup={backup_path}")
    print(f"target={TARGET}")
    print(f"final_copy={FINAL_COPY}")
    print(f"body_paragraphs_normalized={normalized}")
    print(f"code_sections_inserted={inserted}")
    for key, value in qa.items():
        print(f"{key}={value}")


if __name__ == "__main__":
    main()
