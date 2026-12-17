"""Compile and verify the five first-stage Typst review PDFs."""

import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "templates" / "sample.typ"
BOOKS = {
    "first": "一辩",
    "second": "二辩",
    "third": "三辩",
    "fourth": "四辩",
    "all": "综合",
}
PDF_PAGE = re.compile(rb"/Type\s*/Page\b[^<>]*?/MediaBox\s*\[([^\]]+)\]")


def typst(*args):
    command = ["typst", *map(str, args)]
    result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8")
    if result.returncode or result.stderr:
        raise ValueError(result.stderr.strip() or f"Typst exited with {result.returncode}")
    return result.stdout


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_pdf(path, pages):
    data = path.read_bytes()
    require(data.startswith(b"%PDF-") and data.rstrip().endswith(b"%%EOF"), f"{path.name}: PDF 格式异常")
    boxes = [tuple(map(float, box.split())) for box in PDF_PAGE.findall(data)]
    require(len(boxes) == pages, f"{path.name}: 页数应为 {pages}，实际 {len(boxes)}")
    require(all(len(box) == 4 and abs(box[2] - box[0] - 841.89) < 0.1 and
                abs(box[3] - box[1] - 595.28) < 0.1 for box in boxes), f"{path.name}: 非横向 A4")
    for weight in (b"Regular", b"Bold"):
        require(b"SourceHanSansSC-" + weight in data, f"{path.name}: 缺少思源黑体")
    require(b"/ToUnicode" in data, f"{path.name}: 缺少 Unicode 文本映射")


def verify_layout(layouts):
    expected = {"first": 4, "second": 3, "third": 4, "fourth": 5}
    combined = []
    for book, evidence_page in expected.items():
        rows = layouts[book]
        require([r["book"] for r in rows] == [book] * 5, f"{book}: 分册页数或归属异常")
        require([r["printed"] for r in rows] == [1, 2, 3, 4, 5], f"{book}: 印刷页码异常")
        require(rows[0]["key"] == "index" and any(r["key"] == "notes" for r in rows), f"{book}: 缺目录或记录页")
        require(any(topic == "C02" for r in rows for topic, _ in r["refs"]), f"{book}: 缺 C02")
        hits = [r["printed"] for r in rows if r["evidence"] == "E07"]
        require(hits == [evidence_page], f"{book}: E07 页码异常")
        notes_page = next(r["printed"] for r in rows if r["key"] == "notes")
        for row in rows:
            require(row["notes-page"] == notes_page and row["evidence-page"] == evidence_page,
                    f"{book}: 记录页或证据页导航异常")
            require(row["physical"] == row["printed"], f"{book}: 分册物理页码异常")
            combined.append({**row, "physical": len(combined) + 1})
    require(layouts["all"] == combined, "综合册和四份分册的排版记录不一致")


def build(work, fonts, previews):
    layouts = {}
    print(typst("--version").strip())
    for book, title in BOOKS.items():
        options = ["--root", ROOT, "--input", f"book={book}"]
        if fonts:
            options.extend(["--font-path", fonts])
        output = work / f"{title}上场手册.pdf"
        typst("compile", *options, SOURCE, output)
        layouts[book] = json.loads(typst(
            "eval", *options, "--in", SOURCE, "query(<review-page>).map(it => it.value)",
        ))
        verify_pdf(output, 20 if book == "all" else 5)
        if previews:
            previews.mkdir(exist_ok=True)
            typst("compile", *options, "--ppi", "75", SOURCE, previews / f"{book}-{{0p}}.png")
        print(f"{output.name} · 横向 A4 · {len(layouts[book])} 页")
    verify_layout(layouts)
    if previews:
        for index, book in enumerate(tuple(BOOKS)[:-1]):
            for number in range(1, 6):
                page = previews / f"{book}-{number}.png"
                combo = previews / f"all-{index * 5 + number:02d}.png"
                require(page.read_bytes() == combo.read_bytes(), f"{book}: 第 {number} 页与综合册预览不同")
        print("综合册逐页预览与四份分册一致。")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path, help="新的样张目录")
    parser.add_argument("--font-path", type=Path, help="已有思源黑体字体目录")
    parser.add_argument("--previews", type=Path, help="新的独立预览核查目录")
    args = parser.parse_args()
    try:
        output = args.output.absolute()
        previews = args.previews.absolute() if args.previews else None
        for path in (output, previews):
            if path:
                require(not path.exists() and not path.is_symlink(), f"请指定尚不存在的目录：{path}")
                require(path.parent.is_dir(), f"上级目录不存在：{path.parent}")
        if previews:
            require(output not in (previews, *previews.parents) and previews not in output.parents,
                    "预览目录与样张目录须是独立路径")
        fonts = args.font_path.resolve(strict=True) if args.font_path else None
        if fonts:
            require(fonts.is_dir(), f"字体路径须为目录：{fonts}")
        with TemporaryDirectory(prefix=".debate-sample-", dir=output.parent) as temporary:
            work = Path(temporary)
            pdfs = work / "pdf"
            pdfs.mkdir()
            verified_previews = work / "previews" if previews else None
            build(pdfs, fonts, verified_previews)
            if previews:
                previews.mkdir()
                for png in verified_previews.iterdir():
                    shutil.copyfile(png, previews / png.name)
            output.mkdir()
            for pdf in pdfs.iterdir():
                shutil.copyfile(pdf, output / pdf.name)
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
