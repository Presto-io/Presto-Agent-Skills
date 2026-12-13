"""Render an offline SVG share card from trusted, plain-text preview fields."""
import argparse
import base64
import json
import re
import unicodedata
from html import escape
from pathlib import Path
from urllib.parse import urlsplit


TRAILING_PUNCTUATION = "。．.!！?？；;"


def clean_text(value):
    """Normalize card copy and remove sentence punctuation at the end."""
    cleaned = " ".join(str(value).split()).strip()
    return cleaned.rstrip(TRAILING_PUNCTUATION).rstrip()


def is_punctuation(value):
    return bool(value) and all(unicodedata.category(char).startswith("P") for char in value)


def lines(value, budget, limit):
    result = []
    line = ""
    width = 0
    for char in " ".join(value.split()):
        size = 1 if unicodedata.east_asian_width(char) in "WF" else 0.85
        if width + size > budget:
            result.append(line.strip())
            if len(result) == limit:
                result[-1] = result[-1][:-1].rstrip() + "…"
                return result
            line, width = "", 0
        line += char
        width += size
    if line:
        result.append(line.strip())
    return result


def text_width(value):
    widths = {
        **dict.fromkeys("ilI.,:;’!|", 8),
        **dict.fromkeys("mwMW@%", 26),
        " ": 8,
    }
    return sum(
        widths.get(char, 28 if unicodedata.east_asian_width(char) in "WF" else 20 if char.isupper() else 16)
        for char in value
    )


def highlight_lines(prefix, content, width, measure=None, weight=400):
    def fits(value):
        if measure is None:
            return text_width(value) * 38 / 28 <= width
        split = len(prefix) if not result else 0
        return measure(value[:split], 700) + measure(value[split:], weight) <= width

    # Keep Latin words intact and allow wrapping between CJK characters.
    tokens = re.findall(r"[A-Za-z0-9]+(?:[-.][A-Za-z0-9]+)*|.", " ".join(content.split()))
    result = []
    line = prefix
    for token in tokens:
        if line and not fits(line + token):
            if is_punctuation(token) and line.strip():
                line += token
                result.append(line.rstrip())
                line = ""
                continue
            result.append(line.rstrip())
            line = ""
        if not fits(token):
            for char in token:
                if not fits(line + char):
                    result.append(line)
                    line = ""
                line += char
        elif line or not token.isspace():
            line += token
    if line:
        result.append(line.rstrip())
    for index in range(1, len(result)):
        if result[index] and is_punctuation(result[index][0]):
            result[index - 1] += result[index][0]
            result[index] = result[index][1:].lstrip()
    return [value for value in result if value]


def render(fields, image=None, *, measure=None):
    url = urlsplit(fields["url"])
    if url.scheme not in ("http", "https") or not url.hostname or url.username is not None:
        raise ValueError("Expected an HTTP(S) URL without user credentials")
    hostname = url.hostname.removeprefix("www.")
    domain = fields.get("domain") or hostname
    if hostname != domain and not hostname.endswith("." + domain):
        raise ValueError("Display domain must match the page host")
    if not isinstance(fields.get("description"), str):
        raise ValueError("Expected a text description")
    description = clean_text(fields["description"])
    if not description:
        raise ValueError("Expected a one-sentence description")
    summary = highlight_lines("", description, 861 - 51, measure, 700)
    highlights = fields.get("highlights", [])
    if not isinstance(highlights, list) or len(highlights) > 4:
        raise ValueError("Expected up to four highlight objects")

    def label(value, x, y, size, color, weight=400, anchor="start"):
        clean = "".join(c for c in value if unicodedata.category(c) not in ("Cc", "Cs", "Cf"))
        return (
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(clean)}</text>'
        )

    picture = ""
    if image is not None:
        if len(image) > 5_000_000:
            raise ValueError("Header image exceeds 5 MB")
        if image.startswith(b"\x89PNG\r\n\x1a\n"):
            mime = "image/png"
        elif image.startswith(b"\xff\xd8\xff"):
            mime = "image/jpeg"
        else:
            raise ValueError("Header image must be PNG or JPEG")
        data = base64.b64encode(image).decode("ascii")
        x, y_image, width, height = (6, 6, 900, 473)
        picture = (
            f'<clipPath id="hero"><rect x="{x}" y="{y_image}" width="{width}" height="{height}" rx="20"/></clipPath>'
            f'<image x="{x}" y="{y_image}" width="{width}" height="{height}" preserveAspectRatio="xMidYMid meet" '
            f'clip-path="url(#hero)" href="data:{mime};base64,{data}"/>'
        )

    top = 564 if picture else 102
    labels = [
        label(value, 51, top + 56 * i, 38, "#151922", 700)
        for i, value in enumerate(summary)
    ]
    y = top + 56 * (len(summary) - 1) + 72 if summary else top
    icons = {
        "document": "M5 2h10l4 4v16H5z M8 11h8 M8 15h8",
        "tool": "M4 20l9-9 M9 5l3-3 8 8-3 3z",
        "people": "M8 10a3 3 0 1 0 0-6 3 3 0 0 0 0 6z M2 21v-3a6 6 0 0 1 12 0v3z M16 5a3 3 0 0 1 0 6 M17 14a5 5 0 0 1 5 5v2",
        "check": "M12 2l9 4v7c0 5-9 9-9 9s-9-4-9-9V6z M8 12l3 3 5-6",
    }
    icons.update({
        "education": "M2 8l10-5 10 5-10 5z M6 11v6q6 5 12 0v-6",
        "code": "M8 6l-6 6 6 6 M16 6l6 6-6 6 M14 3l-4 18",
        "branch": "M6 6v12 M6 15q12 0 12-9 M3 3h6v3H3z M15 3h6v3h-6z M3 18h6v3H3z",
    })
    categories = (
        ("education", ("教学", "教育", "课程", "实训")),
        ("branch", ("开源", "贡献", "维护")),
        ("code", ("技能", "开发", "代码", "编程")),
        ("tool", ("工具", "依赖", "安装")),
        ("people", ("团队", "社区", "参与")),
        ("check", ("许可", "要求", "限制")),
    )
    line_height = 56
    for item in highlights:
        if not isinstance(item, dict) or not isinstance(item.get("text"), str) or not item["text"].strip():
            raise ValueError("Each highlight needs non-empty text")
        heading = clean_text(item.get("label", ""))
        content = clean_text(item["text"])
        prefix = heading + "：" if heading else ""
        icon = next(
            (key for value in (heading, content) for key, words in categories
             if any(word in value for word in words)),
            item.get("icon", "document"),
        )
        path = icons.get(icon, icons["document"])
        row = highlight_lines(prefix, content, 861 - 123, measure)
        if not row:
            continue
        labels.append(f'<path d="{path}" transform="translate(44 {y-35}) scale(2)" fill="none" stroke="#b4b4b4" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round"/>')
        remaining = len(prefix)
        for i, value in enumerate(row):
            bold, body = value[:remaining], value[remaining:]
            remaining = max(0, remaining - len(value))
            baseline = y + line_height * i
            if bold:
                labels.append(
                    f'<g stroke="#151922" stroke-width="0.85" stroke-linejoin="round">'
                    f'{label(bold, 123, baseline, 38, "#151922", 700)}</g>'
                )
            if body:
                advance = measure(bold, 700) if measure else text_width(bold) * 38 / 28
                labels.append(label(body, 123 + advance, baseline, 38, "#151922"))
        y += line_height * len(row) + 16

    footer = y - 10
    height = footer + 146
    labels.append(label(lines(domain, 19, 1)[0], 51, footer + 85, 34, "#9897ab", 600))
    labels.append(label("Mrered Cio", 861, footer + 85, 34, "#9897ab", 700, "end"))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="912" height="{height}" viewBox="0 0 912 {height}">
<title>{escape(domain)} 分享卡片</title>
<rect width="912" height="{height}" fill="#ffffff"/>
{picture}
<rect y="{footer}" width="912" height="146" fill="#f5f3fd"/>
<path d="M9 {footer}H912" fill="none" stroke="#d8d1ed" stroke-width="3" stroke-dasharray="12 18"/>
<g font-family="PingFang SC, Microsoft YaHei, Noto Sans CJK SC, sans-serif">
{"".join(labels)}
</g>
</svg>
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--image", type=Path, help="Local PNG or JPEG header image")
    parser.add_argument('--hermes-png', type=Path, help='New PNG path outside the SVG delivery folder')
    args = parser.parse_args()
    image = None
    if args.image:
        with args.image.open("rb") as source:
            image = source.read(5_000_001)
    measure = None
    if args.hermes_png:
        from hermes_png import measure, rasterize
        if args.output.parent.resolve() in args.hermes_png.resolve().parents:
            parser.error('Choose a PNG path outside the SVG delivery folder')
    card = render(json.loads(args.input.read_text(encoding="utf-8")), image, measure=measure)
    from delivery import NAME, publish
    if args.hermes_png:
        png = rasterize(card)
    if args.output.name == NAME:
        publish(args.output.parent, card.encode('utf-8'))
    else:
        # Legacy callers may export a single preview to a fresh scratch path.
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open('x', encoding='utf-8') as output:
            output.write(card)
    if args.hermes_png:
        args.hermes_png.parent.mkdir(parents=True, exist_ok=True)
        with args.hermes_png.open('wb') as output:
            png.save(output, format='PNG')


if __name__ == "__main__":
    main()
