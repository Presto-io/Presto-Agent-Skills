#!/usr/bin/env python3
"""Extract selectable PowerPoint text in presentation order using OOXML."""

import argparse
import posixpath
import sys
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}


def relationships(archive, part):
    directory, filename = posixpath.split(part)
    rel_file = posixpath.join(directory, "_rels", filename + ".rels")
    if rel_file not in archive.namelist():
        return {}
    links = {}
    for rel in ET.fromstring(archive.read(rel_file)):
        if rel.get("TargetMode") == "External":
            continue
        target = rel.attrib["Target"]
        resolved = (
            target.lstrip("/")
            if target.startswith("/")
            else posixpath.normpath(posixpath.join(directory, target))
        )
        links[rel.attrib["Id"]] = (rel.attrib["Type"].rsplit("/", 1)[-1], resolved)
    return links


def paragraphs(node):
    lines = []
    for p in node.findall(".//a:p", NS):
        parts = []
        for child in p:
            if child.tag == "{" + NS["a"] + "}br":
                parts.append("\n")
            else:
                parts.extend(t.text or "" for t in child.findall("a:t", NS))
        line = "".join(parts).strip()
        if line:
            lines.append(line)
    return lines


def block(title, lines):
    if not lines:
        return
    print(f"\n### {title}\n")
    for line in lines:
        print("\n".join("    " + part for part in line.splitlines()))


def extract(source):
    print(f"# {source.stem}｜PPT 原料")
    print(f"\n- 来源文件 `{source.name}`")
    print("- 提取范围为幻灯片文字层和正文备注。截图、证书、图表缓存、图片内文字、音视频等另行识读。")
    with ZipFile(source) as archive:
        presentation = "ppt/presentation.xml"
        root = ET.fromstring(archive.read(presentation))
        rels = relationships(archive, presentation)
        slides = root.findall("p:sldIdLst/p:sldId", NS)
        if not slides:
            raise ValueError("未找到幻灯片")
        for index, ref in enumerate(slides, 1):
            _, slide = rels[ref.attrib["{" + NS["r"] + "}id"]]
            body = ET.fromstring(archive.read(slide))
            hidden = "（隐藏页）" if body.get("show") == "0" else ""
            print(f"\n## 原 PPT 第 {index:02d} 页{hidden}")
            pics = len(body.findall(".//p:pic", NS))
            frames = len(body.findall(".//p:graphicFrame", NS))
            print(f"\n- 图片对象 {pics} 个，图表/表格等图形框 {frames} 个。")
            block("文字层", paragraphs(body) or ["无可提取文字"])
            alt_text = []
            for pic in body.findall(".//p:pic/p:nvPicPr/p:cNvPr", NS):
                if pic.get("descr"):
                    alt_text.append(pic.get("descr"))
            block("图片替代文字", alt_text)
            for kind, path in relationships(archive, slide).values():
                if kind != "notesSlide":
                    continue
                notes = ET.fromstring(archive.read(path))
                lines = []
                for shape in notes.findall(".//p:sp", NS):
                    ph = shape.find("p:nvSpPr/p:nvPr/p:ph", NS)
                    if ph is None or ph.get("type") == "body":
                        lines.extend(paragraphs(shape))
                block("演讲者备注", lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    extract(args.source)
