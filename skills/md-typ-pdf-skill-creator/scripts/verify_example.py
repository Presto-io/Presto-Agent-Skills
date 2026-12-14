"""Build and check the self-contained opening-checklist example."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "fixtures" / "opening-checklist"
CONVERTER = ROOT / "scripts" / "opening_checklist.py"
HEADER = "<!-- schema: 1 -->\n# Library opening checklist\n"
SPECIAL_TEXT = 'Check the label "Desk #2" at C:\\Library before opening.'


def run(*arguments, cwd=None, check=True):
    return subprocess.run(
        arguments, cwd=cwd, check=check, capture_output=True, text=True, encoding="utf-8"
    )


def require(condition, message):
    if not condition:
        raise ValueError(message)


def compile_pdf(work, stem):
    result = run("typst", "compile", "--root", ".", f"{stem}.typ", f"{stem}.pdf", cwd=work)
    require(not result.stderr.strip(), result.stderr)
    data = (work / f"{stem}.pdf").read_bytes()
    require(data.startswith(b"%PDF-") and data.rstrip().endswith(b"%%EOF"), stem)
    info = shutil.which("pdfinfo")
    if info:
        summary = run(info, f"{stem}.pdf", cwd=work).stdout
        require("(A4)" in summary, f"{stem}: expected A4")
        pages = next(line.split()[1] for line in summary.splitlines() if line.startswith("Pages:"))
        require(int(pages) >= 1, f"{stem}: expected at least one PDF page")
    result = run("typst", "query", "--root", ".", f"{stem}.typ", "<check-item>", "--field", "value", cwd=work)
    return json.loads(result.stdout)


def convert(source):
    return run(sys.executable, CONVERTER, source).stdout


def build(work, stem, source):
    (work / f"{stem}.typ").write_text(convert(source), encoding="utf-8")
    return compile_pdf(work, stem)


def reject(source, diagnostic):
    result = run(sys.executable, CONVERTER, source, check=False)
    require(result.returncode != 0 and not result.stdout, f"{source}: expected no Typst output")
    require(f"{source}:{diagnostic}" in result.stderr, result.stderr)
    print(f"Rejected {source.name} at line {diagnostic.split(':')[0]}")


def verify(work):
    shutil.copyfile(ROOT / "templates" / "opening-checklist.typ", work / "opening-checklist.typ")
    shutil.copyfile(FIXTURES / "sample.typ", work / "sample.typ")
    native = compile_pdf(work, "sample")
    normal = build(work, "normal", FIXTURES / "valid.md")
    require(native == normal, "native sample and converted Markdown differ")
    require([item["id"] for item in normal] == ["A01", "A02"], "wrong item order")
    require(normal[1]["body"] == SPECIAL_TEXT, "Typst literal text did not round-trip")
    require(normal[-1]["page"] == 1, "normal example should fit on the first page")
    require((work / "normal.typ").read_text(encoding="utf-8") == convert(FIXTURES / "valid.md"),
            "repeated conversion yielded different Typst")
    text_tool = shutil.which("pdftotext")
    if text_tool:
        pdf_text = run(text_tool, "normal.pdf", "-", cwd=work).stdout
        require(SPECIAL_TEXT in pdf_text, "PDF text extraction missed the special characters")
    print("Native and Markdown samples: 2 matching checks on page 1; quotes, # and backslash preserved")

    empty = work / "empty.md"
    empty.write_text(HEADER, encoding="utf-8")
    require(build(work, "empty", empty) == [], "empty list unexpectedly contains items")
    if text_tool:
        require("No checks scheduled." in run(text_tool, "empty.pdf", "-", cwd=work).stdout,
                "missing empty-state label")
    print("Empty sample: compiled without check rows")

    long = work / "long.md"
    long.write_text(HEADER + "".join(
        f"- A{number:02d}: Check the public reading area and record any obstructions.\n"
        for number in range(1, 81)
    ), encoding="utf-8")
    long_items = build(work, "long", long)
    require([item["id"] for item in long_items] == [f"A{number:02d}" for number in range(1, 81)],
            "long document lost or reordered items")
    require(long_items[0]["page"] == 1 and long_items[-1]["page"] > 1,
            "long fixture did not exercise page flow")
    print(f"Long sample: 80 checks, last on page {long_items[-1]['page']}")

    reject(FIXTURES / "invalid.md", "5: duplicate ID A01")
    unsupported = work / "unsupported.md"
    unsupported.write_text(HEADER.replace("schema: 1", "schema: 2"), encoding="utf-8")
    reject(unsupported, "1: expected")
    missing = work / "missing.md"
    missing.write_text("<!-- schema: 1 -->\n", encoding="utf-8")
    reject(missing, "2: expected a non-empty H1")
    print("PDF A4 inspection:", "passed" if shutil.which("pdfinfo") else "skipped (pdfinfo unavailable)")
    print("PDF text extraction:", "passed" if text_tool else "skipped (pdftotext unavailable)")


def main():
    try:
        print(run("typst", "--version").stdout.strip())
        with TemporaryDirectory(prefix="checklist-", dir=os.environ.get("TMPDIR")) as directory:
            verify(Path(directory))
    except subprocess.CalledProcessError as error:
        print(error.stderr or str(error), file=sys.stderr)
        return 1
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
