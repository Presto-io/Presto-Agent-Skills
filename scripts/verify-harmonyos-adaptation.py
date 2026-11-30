#!/usr/bin/env python3
"""Verify HarmonyOS adaptation coverage for every skill in this repository.

Default mode is a read-only static check:

- every ``skills/<name>/SKILL.md`` runtime adapter section mentions HarmonyOS;
- every skill appears in ``docs/harmonyos-adaptation.md``;
- the compatibility matrix, README and new-skill template mention HarmonyOS.

``--probe`` additionally reports the local HarmonyOS capability baseline. It
never installs packages, changes configuration or writes files.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
REQUIRED_DOCS = (
    ROOT / "docs" / "harmonyos-adaptation.md",
    ROOT / "docs" / "compatibility-matrix.md",
    ROOT / "README.md",
    ROOT / "skills" / "README.md",
    ROOT / "templates" / "skill" / "SKILL.md",
)
PROBE_COMMANDS = (
    "bash",
    "python3",
    "pip3",
    "node",
    "typst",
    "soffice",
    "pdftoppm",
    "pdfunite",
    "qpdf",
    "unzip",
    "git",
    "curl",
    "jq",
)
PROBE_MODULES = (
    "yaml",
    "PIL",
    "lxml",
    "pptx",
    "docx",
    "openpyxl",
    "pypdf",
    "pypdfium2",
    "fitz",
    "numpy",
    "matplotlib",
)


def skill_dirs() -> list[Path]:
    return sorted(path for path in SKILLS.iterdir() if path.is_dir() and (path / "SKILL.md").is_file())


def adapter_section(text: str) -> str:
    marker = "Runtime Adapter Notes"
    index = text.find(marker)
    if index < 0:
        return ""
    return text[index:]


def check_static() -> tuple[list[str], list[str]]:
    errors: list[str] = []
    notes: list[str] = []
    skills = skill_dirs()
    if not skills:
        errors.append("skills/: no skill directories with SKILL.md found")
        return errors, notes

    adaptation = REQUIRED_DOCS[0].read_text(encoding="utf-8") if REQUIRED_DOCS[0].is_file() else ""
    for path in REQUIRED_DOCS:
        if not path.is_file():
            errors.append(f"missing required file: {path.relative_to(ROOT)}")
        elif path != REQUIRED_DOCS[0] and "HarmonyOS" not in path.read_text(encoding="utf-8"):
            errors.append(f"{path.relative_to(ROOT)} does not mention HarmonyOS")

    for skill in skills:
        name = skill.name
        text = (skill / "SKILL.md").read_text(encoding="utf-8")
        section = adapter_section(text)
        if not section:
            errors.append(f"{name}: no Runtime Adapter Notes section")
        elif "HarmonyOS" not in section:
            errors.append(f"{name}: Runtime Adapter Notes does not mention HarmonyOS")
        if adaptation and name not in adaptation:
            errors.append(f"docs/harmonyos-adaptation.md does not list {name}")
        notes.append(f"{name}: {len(text.splitlines())} lines")

    if "HarmonyOS" not in adaptation:
        errors.append("docs/harmonyos-adaptation.md does not mention HarmonyOS")
    return errors, notes


def module_status(name: str) -> dict[str, object]:
    try:
        spec = importlib.util.find_spec(name)
    except (ImportError, ValueError) as exc:  # broken optional packages are still findings
        return {"available": False, "error": type(exc).__name__}
    if spec is None:
        return {"available": False}
    try:
        module = importlib.import_module(name)
    except Exception as exc:  # pragma: no cover - depends on device packages
        return {"available": False, "error": f"{type(exc).__name__}: {exc}"}
    version = getattr(module, "__version__", None)
    return {"available": True, "version": str(version) if version else None}


def command_status(name: str) -> dict[str, object]:
    path = shutil.which(name)
    if not path:
        return {"available": False}
    try:
        result = subprocess.run([name, "--version"], capture_output=True, text=True, timeout=8)
        first = (result.stdout or result.stderr or "").strip().splitlines()
        return {"available": True, "path": path, "version": first[0] if first else None}
    except Exception as exc:  # pragma: no cover - device-specific commands
        return {"available": True, "path": path, "version": f"probe failed: {type(exc).__name__}"}


def probe() -> dict[str, object]:
    return {
        "platform": platform.platform(),
        "machine": platform.machine(),
        "python": sys.version.split()[0],
        "executable": sys.executable,
        "cwd": os.getcwd(),
        "home": os.environ.get("HOME"),
        "tmpdir": os.environ.get("TMPDIR"),
        "workspace": os.environ.get("DSHM_PUBLIC_DOWNLOAD"),
        "device_form": os.environ.get("DSHM_DEVICE_FORM"),
        "commands": {name: command_status(name) for name in PROBE_COMMANDS},
        "modules": {name: module_status(name) for name in PROBE_MODULES},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probe", action="store_true", help="emit the local capability baseline as JSON")
    parser.add_argument("--json", type=Path, help="write the probe result to this path")
    args = parser.parse_args()

    errors, notes = check_static()
    for line in notes:
        print(f"ok   {line}")
    for error in errors:
        print(f"FAIL {error}", file=sys.stderr)

    if args.probe:
        result = probe()
        text = json.dumps(result, ensure_ascii=False, indent=2)
        if args.json:
            args.json.write_text(text + "\n", encoding="utf-8")
            print(f"probe written: {args.json}")
        else:
            print(text)

    if errors:
        print(f"FAILED: {len(errors)} static issue(s)", file=sys.stderr)
        return 1
    print(f"PASS: HarmonyOS adaptation coverage for {len(skill_dirs())} skills")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
