"""Convert the opening-checklist example's limited Markdown format to Typst."""

import argparse
from pathlib import Path
import re
import sys


def parse(source):
    lines = source.read_text(encoding="utf-8").split("\n")
    if lines[0] != "<!-- schema: 1 -->":
        raise ValueError("1: expected <!-- schema: 1 -->")
    if len(lines) < 2 or not lines[1].startswith("# ") or not lines[1][2:].strip():
        raise ValueError("2: expected a non-empty H1 title")

    items = {}
    for line_number, line in enumerate(lines[2:], start=3):
        if not line.strip():
            continue
        match = re.fullmatch(r"- ([A-Z][0-9]{2}): (.+)", line)
        if match is None or not match[2].strip():
            raise ValueError(f"{line_number}: expected - A01: Item text")
        identifier, body = match.groups()
        if identifier in items:
            raise ValueError(f"{line_number}: duplicate ID {identifier}")
        items[identifier] = plain_text(body, line_number)
    return plain_text(lines[1][2:], 2), items


def plain_text(value, line_number):
    if any(character.isprintable() is False for character in value):
        raise ValueError(f"{line_number}: expected printable single-line text")
    return value.strip()


def typst_string(value):
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def render(title, items):
    lines = [
        '#import "opening-checklist.typ": opening-checklist',
        "",
        "#opening-checklist(",
        f"  {typst_string(title)},",
        "  (",
    ]
    for identifier, body in items.items():
        lines.append(f"    ({typst_string(identifier)}, {typst_string(body)}),")
    lines.extend(["  ),", ")", ""])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    arguments = parser.parse_args()
    try:
        result = render(*parse(arguments.input))
    except (OSError, ValueError) as error:
        print(f"{arguments.input}:{error}", file=sys.stderr)
        return 1
    sys.stdout.write(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
