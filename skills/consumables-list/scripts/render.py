import argparse
import json
import math
from pathlib import Path
from xml.dom import minidom
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "templates" / "consumables.xlsx"
SHEET = "xl/worksheets/sheet1.xml"
HEADERS = ("序号", "材料名称", "材料规格", "单位", "数量", "备注")
XML_NS = "http://www.w3.org/XML/1998/namespace"


def cells(document):
    result = {cell.getAttribute("r"): cell for cell in document.getElementsByTagName("c")}
    expected = {f"{column}{row}" for column in "ABCDEF" for row in range(3, 24)}
    if not (expected | {"A1", "A2"}) <= result.keys():
        raise ValueError("工作表不是预期的六列、20行明细模板")
    return result


def set_value(cell, value):
    for child in list(cell.childNodes):
        cell.removeChild(child)
    if cell.hasAttribute("t"):
        cell.removeAttribute("t")
    if value is None or value == "":
        return
    document = cell.ownerDocument
    if isinstance(value, str):
        cell.setAttribute("t", "inlineStr")
        container = document.createElement("is")
        node = document.createElement("t")
        node.setAttributeNS(XML_NS, "xml:space", "preserve")
        node.appendChild(document.createTextNode(value))
        container.appendChild(node)
        cell.appendChild(container)
    else:
        node = document.createElement("v")
        node.appendChild(document.createTextNode(str(value)))
        cell.appendChild(node)


def read_package(source):
    with ZipFile(source) as archive:
        return {name: archive.read(name) for name in archive.namelist() if not name.endswith("/")}


def write_package(output, package):
    with output.open("xb") as handle, ZipFile(handle, "w", ZIP_DEFLATED) as archive:
        for name, content in package.items():
            archive.writestr(name, content)


def drop_nodes(package, member, predicate):
    document = minidom.parseString(package[member])
    for node in list(document.getElementsByTagName("*")):
        if predicate(node):
            node.parentNode.removeChild(node)
    package[member] = document.toxml(encoding="UTF-8")


def prepare(source, output):
    package = read_package(source)
    allowed = {"[Content_Types].xml", "_rels/.rels", "xl/_rels/workbook.xml.rels",
               "xl/styles.xml", "xl/theme/theme1.xml", "xl/workbook.xml",
               *(f"xl/worksheets/sheet{index}.xml" for index in range(1, 4))}
    if not allowed <= package.keys():
        raise ValueError("模板缺少必要的工作簿部件")
    package = {name: content for name, content in package.items() if name in allowed}
    drop_nodes(package, "_rels/.rels", lambda node: node.getAttribute("Target").startswith("docProps/"))
    drop_nodes(package, "[Content_Types].xml", lambda node: node.getAttribute("PartName").startswith("/docProps/")
               or node.getAttribute("PartName") == "/xl/sharedStrings.xml")
    drop_nodes(package, "xl/_rels/workbook.xml.rels", lambda node: node.getAttribute("Type").endswith("/sharedStrings"))
    drop_nodes(package, "xl/workbook.xml", lambda node: node.localName == "AlternateContent")
    document = minidom.parseString(package[SHEET])
    mapping = cells(document)
    for address in mapping:
        set_value(mapping[address], None)
    for column, label in zip("ABCDEF", HEADERS):
        set_value(mapping[f"{column}3"], label)
    for index in range(1, 21):
        set_value(mapping[f"A{index + 3}"], index)
    package[SHEET] = document.toxml(encoding="UTF-8")
    for index in (2, 3):
        spare = minidom.parseString(package[f"xl/worksheets/sheet{index}.xml"])
        if any(spare.getElementsByTagName(tag) for tag in ("v", "is", "f")):
            raise ValueError("备用页含有业务内容，不能发布模板")
    write_package(output, package)


def text(value, label, required=False):
    if value is None and not required:
        return ""
    if not isinstance(value, str) or (required and not value.strip()):
        raise ValueError(f"{label}必须是{'非空' if required else ''}文本")
    if len(value) > 32767 or any(ord(char) < 32 and char not in "\t\n\r" for char in value):
        raise ValueError(f"{label}超出 Excel 文本限制")
    return value.strip()


def render(source, output):
    if output.suffix.lower() != ".xlsx":
        raise ValueError("输出必须使用 .xlsx 扩展名")
    data = json.loads(source.read_text(encoding="utf-8"))
    course = text(data.get("course"), "课程", True)
    code = text(data.get("course_code"), "课程代码") or "待确认"
    stage = text(data.get("stage"), "所属阶段") or "待确认"
    basis = text(data.get("quantity_basis"), "数量口径", True)
    items = data.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 20:
        raise ValueError("每册须包含 1–20 项，超过 20 项请明确分册，不截断")
    package = read_package(TEMPLATE)
    document = minidom.parseString(package[SHEET])
    mapping = cells(document)
    title = course if course.endswith("课程") else f"{course}课程"
    set_value(mapping["A1"], f"{title}实习耗材表")
    set_value(mapping["A2"], f"课程代码：{code}　所属阶段：{stage}　数量口径：{basis}")
    for index, item in enumerate(items, 1):
        if not isinstance(item, dict):
            raise ValueError(f"第 {index} 项必须是对象")
        quantity = item.get("quantity")
        if quantity is not None and (type(quantity) not in (int, float)
                                    or not 0 <= quantity <= 999_999_999_999_999
                                    or not math.isfinite(quantity)):
            raise ValueError(f"第 {index} 项数量必须是非负数字或 null")
        name = text(item.get("name"), "材料名称", True)
        spec = text(item.get("spec"), "材料规格")
        unit = text(item.get("unit"), "单位")
        note = text(item.get("note"), "备注")
        missing = [field for field, value in (("规格", spec), ("单位", unit), ("数量", quantity))
                   if value is None or value == ""]
        if missing and not note:
            note = "、".join(missing) + "待确认"
        for column, value in zip("BCDEF", (name, spec, unit, quantity, note)):
            set_value(mapping[f"{column}{index + 3}"], value)
    package[SHEET] = document.toxml(encoding="UTF-8")
    write_package(output, package)


def main():
    parser = argparse.ArgumentParser(description="按固定六列模板生成课程实习耗材 XLSX")
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--prepare-template", action="store_true", help="从原工作簿建立脱敏模板")
    args = parser.parse_args()
    try:
        if args.prepare_template:
            prepare(args.source, args.output)
        else:
            render(args.source, args.output)
    except (ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
