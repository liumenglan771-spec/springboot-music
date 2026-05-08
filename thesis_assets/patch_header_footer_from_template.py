# -*- coding: utf-8 -*-
from __future__ import annotations

import copy
import re
import shutil
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from lxml import etree


ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "music.enhanced.template-structure.docx"
TEMPLATE = Path("D:/\u6bd5\u4e1a\u8bbe\u8ba1/muban1.docx")
BACKUP = ROOT / "music.enhanced.template-structure.before-header-footer-20260507-134511.docx"
TMP = ROOT / "music.enhanced.template-structure.header-footer.tmp.docx"

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL = "http://schemas.openxmlformats.org/package/2006/relationships"
CT = "http://schemas.openxmlformats.org/package/2006/content-types"

NS = {"w": W, "r": R, "rel": REL, "ct": CT}

HEADER_TYPE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/header"
FOOTER_TYPE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer"
HEADER_CT = "application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"
FOOTER_CT = "application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"

HEADER_FOOTER_PARTS = [
    "word/header1.xml",
    "word/header2.xml",
    "word/header3.xml",
    "word/header4.xml",
    "word/header5.xml",
    "word/footer1.xml",
    "word/footer2.xml",
    "word/footer3.xml",
    "word/footer4.xml",
    "word/footer5.xml",
    "word/footer6.xml",
]


def qn(ns: str, tag: str) -> str:
    return f"{{{ns}}}{tag}"


def read_xml(zip_file: ZipFile, name: str) -> etree._Element:
    return etree.fromstring(zip_file.read(name))


def serialize_xml(root: etree._Element) -> bytes:
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=None)


def relationship_map(rels_root: etree._Element) -> dict[str, tuple[str, str]]:
    result: dict[str, tuple[str, str]] = {}
    for rel in rels_root.findall(qn(REL, "Relationship")):
        result[rel.get("Id")] = (rel.get("Type"), rel.get("Target"))
    return result


def next_rid(rels_root: etree._Element) -> str:
    used = {rel.get("Id") for rel in rels_root.findall(qn(REL, "Relationship"))}
    max_num = 0
    for rid in used:
        match = re.fullmatch(r"rId(\d+)", rid or "")
        if match:
            max_num = max(max_num, int(match.group(1)))
    candidate = max_num + 1
    while f"rId{candidate}" in used:
        candidate += 1
    return f"rId{candidate}"


def get_or_add_relationship(rels_root: etree._Element, rel_type: str, target: str) -> str:
    for rel in rels_root.findall(qn(REL, "Relationship")):
        if rel.get("Type") == rel_type and rel.get("Target") == target:
            return rel.get("Id")
    rid = next_rid(rels_root)
    rel = etree.Element(qn(REL, "Relationship"))
    rel.set("Id", rid)
    rel.set("Type", rel_type)
    rel.set("Target", target)
    rels_root.append(rel)
    return rid


def ensure_override(content_types: etree._Element, part_name: str, content_type: str) -> None:
    for override in content_types.findall(qn(CT, "Override")):
        if override.get("PartName") == part_name:
            override.set("ContentType", content_type)
            return
    override = etree.Element(qn(CT, "Override"))
    override.set("PartName", part_name)
    override.set("ContentType", content_type)
    content_types.append(override)


def clear_header_footer_refs(sect_pr: etree._Element) -> None:
    for child in list(sect_pr):
        if child.tag in {qn(W, "headerReference"), qn(W, "footerReference")}:
            sect_pr.remove(child)


def replace_pg_num_type(target_sect: etree._Element, template_sect: etree._Element) -> None:
    existing = target_sect.find(qn(W, "pgNumType"))
    if existing is not None:
        target_sect.remove(existing)
    template_pg = template_sect.find(qn(W, "pgNumType"))
    if template_pg is None:
        return
    pg_mar = target_sect.find(qn(W, "pgMar"))
    children = list(target_sect)
    insert_at = children.index(pg_mar) + 1 if pg_mar is not None else len(children)
    target_sect.insert(insert_at, copy.deepcopy(template_pg))


def insert_refs_from_template(
    target_sect: etree._Element,
    template_sect: etree._Element,
    template_relmap: dict[str, tuple[str, str]],
    target_part_rids: dict[str, str],
) -> None:
    clear_header_footer_refs(target_sect)
    refs: list[etree._Element] = []
    for child in template_sect:
        if child.tag not in {qn(W, "headerReference"), qn(W, "footerReference")}:
            continue
        template_rid = child.get(qn(R, "id"))
        rel_type, target = template_relmap[template_rid]
        part_name = f"word/{target}"
        new_ref = etree.Element(child.tag)
        ref_type = child.get(qn(W, "type"))
        if ref_type:
            new_ref.set(qn(W, "type"), ref_type)
        new_ref.set(qn(R, "id"), target_part_rids[part_name])
        refs.append(new_ref)
    for ref in reversed(refs):
        target_sect.insert(0, ref)


def text_snapshot(zip_path: Path) -> list[str]:
    with ZipFile(zip_path) as zf:
        document = read_xml(zf, "word/document.xml")
    return document.xpath("//w:t/text()", namespaces=NS)


def body_object_snapshot(zip_path: Path) -> dict[str, object]:
    with ZipFile(zip_path) as zf:
        document = read_xml(zf, "word/document.xml")
        media = {
            name: zf.read(name)
            for name in zf.namelist()
            if name.startswith("word/media/")
        }
    extents = [
        (node.get("cx"), node.get("cy"))
        for node in document.xpath(
            ".//*[local-name()='extent' and namespace-uri()='http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing']"
        )
    ]
    return {
        "text": document.xpath("//w:t/text()", namespaces=NS),
        "tables": len(document.xpath("//w:tbl", namespaces=NS)),
        "drawings": len(document.xpath("//*[local-name()='drawing']")),
        "extents": extents,
        "media": media,
    }


def clone_zip_with_replacements(
    target: Path,
    replacements: dict[str, bytes],
    output: Path,
) -> None:
    skip_names = set(replacements)
    with ZipFile(target, "r") as zin, ZipFile(output, "w", ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            if info.filename in skip_names:
                continue
            data = zin.read(info.filename)
            new_info = ZipInfo(info.filename, date_time=info.date_time)
            new_info.compress_type = ZIP_DEFLATED
            new_info.external_attr = info.external_attr
            zout.writestr(new_info, data)
        for name, data in replacements.items():
            zout.writestr(name, data)


def patch_header_footer() -> None:
    if not TARGET.exists():
        raise FileNotFoundError(TARGET)
    if not TEMPLATE.exists():
        raise FileNotFoundError(TEMPLATE)
    if not BACKUP.exists():
        shutil.copy2(TARGET, BACKUP)

    before = body_object_snapshot(TARGET)

    with ZipFile(TEMPLATE, "r") as template_zip, ZipFile(TARGET, "r") as target_zip:
        template_document = read_xml(template_zip, "word/document.xml")
        target_document = read_xml(target_zip, "word/document.xml")
        template_rels = read_xml(template_zip, "word/_rels/document.xml.rels")
        target_rels = read_xml(target_zip, "word/_rels/document.xml.rels")
        content_types = read_xml(target_zip, "[Content_Types].xml")

        template_relmap = relationship_map(template_rels)
        template_sects = template_document.xpath("//w:sectPr", namespaces=NS)
        target_sects = target_document.xpath("//w:sectPr", namespaces=NS)
        if len(template_sects) != len(target_sects):
            raise RuntimeError(f"section count mismatch: template={len(template_sects)} target={len(target_sects)}")

        part_rids: dict[str, str] = {}
        for part_name in HEADER_FOOTER_PARTS:
            rel_type = HEADER_TYPE if "/header" in part_name else FOOTER_TYPE
            target_name = part_name.removeprefix("word/")
            part_rids[part_name] = get_or_add_relationship(target_rels, rel_type, target_name)
            content_type = HEADER_CT if "/header" in part_name else FOOTER_CT
            ensure_override(content_types, f"/{part_name}", content_type)

        for target_sect, template_sect in zip(target_sects, template_sects):
            insert_refs_from_template(target_sect, template_sect, template_relmap, part_rids)
            replace_pg_num_type(target_sect, template_sect)

        replacements = {
            "word/document.xml": serialize_xml(target_document),
            "word/_rels/document.xml.rels": serialize_xml(target_rels),
            "[Content_Types].xml": serialize_xml(content_types),
        }
        for part_name in HEADER_FOOTER_PARTS:
            replacements[part_name] = template_zip.read(part_name)

    clone_zip_with_replacements(TARGET, replacements, TMP)

    after = body_object_snapshot(TMP)
    for key in ("text", "tables", "drawings", "extents", "media"):
        if before[key] != after[key]:
            raise RuntimeError(f"body object changed after header/footer patch: {key}")

    shutil.copy2(TMP, TARGET)
    print(f"backup={BACKUP}")
    print(f"target={TARGET}")
    print("header_footer_parts_copied=11")
    print("section_count=3")
    print("body_text_tables_images_unchanged=True")


if __name__ == "__main__":
    patch_header_footer()
