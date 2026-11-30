"""Assess text density rather than treating successful compilation as fullness."""
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET


def _report(chars: int, top: float, bottom: float, rows: set[int], height: float) -> dict:
    span = max(0, bottom - top) / height
    occupied = len(rows) / (height / 8.5)
    reasons = []
    if chars < 300: reasons.append('too_little_verified_content')
    if span < .78: reasons.append('short_vertical_span')
    if occupied < .30: reasons.append('large_internal_whitespace')
    return dict(characters=chars, text_span=round(span, 3),
                occupied_rows=round(occupied, 3), reasons=reasons, fill_satisfied=not reasons)


def _audit_xml(tree: ET.Element) -> dict:
    reports = []
    for index, page in enumerate(tree.findall('.//{*}page'), 1):
        words = page.findall('.//{*}word')
        height = float(page.get('height'))
        chars = sum(len(re.sub(r'\s', '', ''.join(w.itertext()))) for w in words)
        top = min((float(w.get('yMin')) for w in words), default=height)
        bottom = max((float(w.get('yMax')) for w in words), default=0)
        rows = set()
        for word in words:
            y0, y1 = float(word.get('yMin')), float(word.get('yMax'))
            rows.update(range(int(y0 / 8.5), int(y1 / 8.5) + 1))
        reports.append(dict(page=index, **_report(chars, top, bottom, rows, height)))
    return dict(pages=reports, fill_satisfied=bool(reports) and all(p['fill_satisfied'] for p in reports))


def _audit_backend(path: Path) -> dict:
    """Fallback for runtimes whose ``pdftotext`` shim ignores ``-bbox``.

    The DSHM HarmonyOS shim emits plain text instead of Poppler XML. Deriving
    the same density facts from the pypdfium2 reader keeps the gate honest
    instead of treating a parse error as a pass.
    """
    from graduate_resume_pdf_reader import backend_available, get_page_line_boxes, get_page_texts, open_pdf
    if not backend_available():
        raise RuntimeError('缺少 PDF 文本布局后端：pdftotext -bbox 不可解析，且 PyMuPDF/pypdfium2 均不可用')
    with open_pdf(path) as document:
        texts = get_page_texts(document)
        reports = []
        for index, page in enumerate(document, 1):
            height = page.rect.height
            boxes = get_page_line_boxes(document, index - 1)
            chars = len(re.sub(r'\s', '', texts[index - 1]))
            top = min((box[1] for box in boxes), default=height)
            bottom = max((box[3] for box in boxes), default=0)
            rows = set()
            for box in boxes:
                rows.update(range(int(box[1] / 8.5), int(box[3] / 8.5) + 1))
            reports.append(dict(page=index, **_report(chars, top, bottom, rows, height)))
    return dict(pages=reports, fill_satisfied=bool(reports) and all(p['fill_satisfied'] for p in reports))


def audit_pdf(path: Path) -> dict:
    try:
        result = subprocess.run(['pdftotext', '-bbox', str(path), '-'], capture_output=True, check=True)
        return _audit_xml(ET.fromstring(result.stdout))
    except (ET.ParseError, subprocess.SubprocessError, OSError):
        return _audit_backend(path)
