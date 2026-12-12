"""Optional Hermes PNG export using the installed macOS and CJK font files."""
import re
import subprocess
import tempfile
from functools import lru_cache
from pathlib import Path
from xml.etree import ElementTree as ET

from PIL import Image, ImageDraw, ImageFont


SCALE = 3
FONT_DIR = Path.home() / '.local/share/fonts/presto-document-skill-fonts'


@lru_cache(maxsize=12)
def face(latin, size, weight):
    if not latin:
        style = 'Bold' if weight >= 700 else 'Regular'
        return ImageFont.truetype(str(FONT_DIR / f'NotoSansMonoCJKsc-{style}.otf'), size * SCALE)
    font = ImageFont.truetype(str(FONT_DIR / 'SFNS.ttf'), size * SCALE)
    # Match the text optical cut even when rendering at triple resolution.
    settings = {b'Optical Size': 19, b'Weight': {400: 500, 600: 550, 700: 760}[weight]}
    axes = font.get_variation_axes()
    font.set_variation_by_axes([settings.get(axis['name'], axis['default']) for axis in axes])
    return font


def runs(value, size, weight):
    for part in re.findall(r'[ -~À-ɏ]+|[^ -~À-ɏ]+', value):
        latin = part[0].isascii() or 'À' <= part[0] <= 'ɏ'
        yield part, face(latin, size, weight)


def measure(value, weight, size=38):
    return sum(font.getlength(part) for part, font in runs(value, size, weight)) / SCALE


def rasterize(svg):
    # Only parse the SVG constructed by render.py. Typst handles the artwork,
    # while Pillow uses exactly the same faces for line breaking and painting.
    root = ET.fromstring(svg)
    texts = []
    for group in root.iter():
        for node in group.findall('{*}text'):
            texts.append(node)
            group.remove(node)
    width, height = int(root.get('width')), int(root.get('height'))
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder)
        ET.register_namespace('', 'http://www.w3.org/2000/svg')
        ET.ElementTree(root).write(path / 'art.svg', encoding='utf-8')
        (path / 'art.typ').write_text(
            f'#set page(width:{width * .75}pt,height:{height * .75}pt,margin:0pt)\n'
            '#image("art.svg",width:100%)', encoding='utf-8')
        subprocess.run(['typst', 'compile', '--ppi', '96', 'art.typ', 'art.png'], cwd=path, check=True)
        with Image.open(path / 'art.png') as image:
            art = image.convert('RGBA')
    layer = Image.new('RGBA', (width * SCALE, height * SCALE))
    draw = ImageDraw.Draw(layer)
    for node in texts:
        size, weight = int(node.get('font-size')), int(node.get('font-weight'))
        x, y = float(node.get('x')), float(node.get('y'))
        text = node.text or ''
        if node.get('text-anchor') == 'end':
            x -= measure(text, weight, size)
        for part, font in runs(text, size, weight):
            draw.text((x * SCALE, y * SCALE), part, font=font, anchor='ls', fill=node.get('fill'))
            x += font.getlength(part) / SCALE
    art.alpha_composite(layer.resize(art.size, Image.Resampling.LANCZOS))
    return art.convert('RGB')
