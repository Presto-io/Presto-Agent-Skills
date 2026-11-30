"""Compose runtime-only reference portraits from caller-supplied photos.

Image analysis is implemented with Pillow and the standard library only: the
target devices cannot install NumPy wheels and have no compiler. Per-pixel
work stays in Pillow's C layer (ImageChops, ImageStat, LUT ``point`` calls,
filters); Python-level work is limited to the 5-pixel halftone grid, a
perimeter scan, and Pillow's own flood fill.
"""
import math
import random
from statistics import median

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps, ImageStat


SCALE = 8
SIZE = (210 * SCALE, 297 * SCALE)
RANDOM = random.Random(20261025)


def _lut(predicate):
    """Build a 256-entry lookup table for fast, C-level thresholding."""
    return [255 if predicate(value) else 0 for value in range(256)]


# Threshold lookups mirror the former NumPy boolean expressions.
_ALPHA_TRANSPARENT = _lut(lambda value: value <= 16)
_ALPHA_OPAQUE = _lut(lambda value: value >= 240)
_LOW_PALE = _lut(lambda value: value > 170)
_SPREAD_NEUTRAL = _lut(lambda value: value < 38)
_DELTA_NEAR = _lut(lambda value: value < 66)
_DOMINANT = _lut(lambda value: value > 25)
_PARTIAL = _lut(lambda value: value < 255)
_NONZERO = _lut(lambda value: value > 0)
_PAPER_BORDER = _lut(lambda value: value > 45)
# Squared channel distance scaled by 1/64, capped by the L-mode clip. The
# backdrop test is sum(d_i**2) < 65**2, i.e. scaled sum < 66; any clipped value
# (255) is far above the threshold, so clipping cannot change the verdict.
_SQUARED_SCALED = [min(255, round(value * value / 64)) for value in range(256)]
_DESPILL = [round(value * .85) for value in range(256)]


def point(coordinates):
    return tuple(round(value * SCALE) for value in coordinates)


def rectangle(draw, bounds, fill, radius=0, outline=None, width=1):
    draw.rounded_rectangle(point(bounds), radius=radius * SCALE, fill=fill, outline=outline, width=width)


def path(draw, coordinates, fill, width=1):
    draw.line([point(pair) for pair in coordinates], fill=fill, width=max(1, round(width * SCALE)), joint="curve")


def bezier(points, count=120):
    result = []
    for step in range(count + 1):
        ratio = step / count
        result.append(tuple((1-ratio)**3*points[0][axis] + 3*(1-ratio)**2*ratio*points[1][axis] + 3*(1-ratio)*ratio**2*points[2][axis] + ratio**3*points[3][axis] for axis in (0, 1)))
    return result


def grain(color, strength=2.3):
    """Deterministic full-page paper grain, generated small and upscaled."""
    base = Image.new("RGB", SIZE, color)
    rng = random.Random(20261025)
    fine_size = (SIZE[0] // 2, SIZE[1] // 2)
    sample_count = fine_size[0] * fine_size[1]
    # Averaging two uniform byte fields gives smooth triangular noise; gain
    # also compensates the variance lost when the field is upscaled.
    first = Image.frombytes("L", fine_size, rng.randbytes(sample_count))
    second = Image.frombytes("L", fine_size, rng.randbytes(sample_count))
    averaged = Image.blend(first, second, .5)
    gain = strength / 52.0 / .68
    fine = averaged.point([max(0, min(255, round(128 + (value - 128) * gain))) for value in range(256)])
    fine = fine.resize(SIZE, Image.Resampling.BILINEAR)
    coarse_size = (110, 150)
    coarse = Image.frombytes("L", coarse_size, rng.randbytes(coarse_size[0] * coarse_size[1]))
    coarse = coarse.point([90 + round(value * 75 / 255) for value in range(256)])
    coarse = coarse.resize(SIZE, Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(4))
    coarse = coarse.point([max(0, min(255, round(128 + (value - 128) * .035))) for value in range(256)])
    noise = ImageChops.add(fine, coarse, 1.0, -128)
    return ImageChops.add(base, Image.merge("RGB", (noise, noise, noise)), 1.0, -128)


def sketch(draw, coordinates, color="#292630", width=.55, repeats=2):
    for repeat in range(repeats):
        jittered = [(horizontal + RANDOM.uniform(-.25, .25), vertical + RANDOM.uniform(-.25, .25)) for horizontal, vertical in coordinates]
        path(draw, jittered, color, width)


def star(draw, horizontal, vertical, radius=4, color="#332F39"):
    points = [(horizontal + radius * math.sin(index * 4 * math.pi / 5), vertical - radius * math.cos(index * 4 * math.pi / 5)) for index in range(6)]
    sketch(draw, points, color, .45)


def brush(draw, horizontal, vertical, width, height, fill="#B7A1DD"):
    rows = max(20, round(height*SCALE))
    for index in range(rows):
        offset = index * height / rows
        path(draw, [(horizontal + RANDOM.uniform(-1.2, .8), vertical+offset), (horizontal+width+RANDOM.uniform(-.8, 1.3), vertical+offset+RANDOM.uniform(-.3, .3))], fill, .3)


def _fraction(mask):
    """Return the share of a 0/255 L-mode mask that is set."""
    return ImageStat.Stat(mask).mean[0] / 255.0


def edge_connected(mask):
    """Select candidate pixels reachable from the image perimeter."""
    candidate = mask.copy()
    width, height = candidate.size
    for x in range(width):
        for y in (0, height - 1):
            if candidate.getpixel((x, y)) == 255:
                ImageDraw.floodfill(candidate, (x, y), 128)
    for y in range(height):
        for x in (0, width - 1):
            if candidate.getpixel((x, y)) == 255:
                ImageDraw.floodfill(candidate, (x, y), 128)
    # Flood-filled perimeter regions are 128; unreachable interior candidates
    # stay 255 and must remain subject.
    return candidate.point([255 if value == 128 else 0 for value in range(256)])


def validate_cutout(image):
    """A PNG name or one transparent pixel does not prove background removal."""
    alpha = image.getchannel("A")
    transparent = edge_connected(alpha.point(_ALPHA_TRANSPARENT))
    if not .03 <= _fraction(transparent) <= .95 or _fraction(alpha.point(_ALPHA_OPAQUE)) < .05:
        raise ValueError("PORTRAIT_CUTOUT_REQUIRED: no usable edge-connected transparency")
    return image


def _border_median(image):
    """Median RGB of the four image borders, as a float triple."""
    width, height = image.size
    pieces = (image.crop((0, 0, width, 1)), image.crop((0, height - 1, width, height)),
              image.crop((0, 0, 1, height)), image.crop((width - 1, 0, width, height)))
    border = [pixel for piece in pieces for pixel in piece.getdata()]
    return tuple(median(values) for values in zip(*border))


def _pale_candidate(image):
    """Mask of pale neutral pixels: low > 170 and channel spread < 38."""
    red, green, blue = image.split()
    low = ImageChops.darker(ImageChops.darker(red, green), blue)
    high = ImageChops.lighter(ImageChops.lighter(red, green), blue)
    spread = ImageChops.subtract(high, low)
    return ImageChops.darker(low.point(_LOW_PALE), spread.point(_SPREAD_NEUTRAL))


def _color_key_candidate(image, backdrop, channel):
    """Mask of pixels near the dominant blue/green backdrop colour."""
    channels = image.split()
    reference = Image.new("RGB", image.size, tuple(int(round(value)) for value in backdrop))
    difference = ImageChops.difference(image, reference)
    total = None
    for part in difference.split():
        squared = part.point(_SQUARED_SCALED)
        total = squared if total is None else ImageChops.add(total, squared)
    near = total.point(_DELTA_NEAR)
    others = [channels[index] for index in range(3) if index != channel]
    dominant = ImageChops.subtract(channels[channel], ImageChops.lighter(others[0], others[1]))
    return ImageChops.darker(near, dominant.point(_DOMINANT))


def prepare_portrait(source_path):
    with Image.open(source_path) as original:
        source = ImageOps.exif_transpose(original).convert("RGBA")
    source.thumbnail((1100, 1400), Image.Resampling.LANCZOS)
    if source.width < 32 or source.height < 32:
        raise ValueError("PORTRAIT_SOURCE_TOO_SMALL")
    alpha = source.getchannel("A")
    if alpha.getextrema()[0] < 250:
        image = validate_cutout(source)
    else:
        pixels = source.convert("RGB")
        candidate = _pale_candidate(pixels)
        backdrop = _border_median(pixels)
        channel = max(range(3), key=lambda index: backdrop[index])
        others = [backdrop[index] for index in range(3) if index != channel]
        chroma = backdrop[channel] - max(others)
        # Pale neutral background, or a sufficiently uniform blue/green backdrop.
        color_key = channel in (1, 2) and chroma > 35 and backdrop[channel] > 100
        if color_key:
            candidate = _color_key_candidate(pixels, backdrop, channel)
        connected = edge_connected(candidate)
        if not .03 <= _fraction(connected) <= .85:
            raise ValueError("PORTRAIT_CUTOUT_REQUIRED: provide a verified transparent PNG or uniform backdrop")
        mask = ImageChops.invert(connected).filter(ImageFilter.GaussianBlur(.45))
        if color_key:
            # Despill only near the silhouette; retain interior clothing colors.
            channels = list(pixels.split())
            other_max = ImageChops.lighter(channels[(channel + 1) % 3], channels[(channel + 2) % 3])
            excess = ImageChops.subtract(channels[channel], other_max)
            eroded = mask.filter(ImageFilter.MinFilter(5))
            edge = ImageChops.darker(eroded.point(_PARTIAL), mask.point(_NONZERO))
            reduction = ImageChops.multiply(excess.point(_DESPILL), edge)
            channels[channel] = ImageChops.subtract(channels[channel], reduction)
            pixels = Image.merge("RGB", channels)
        image = pixels.convert("RGBA")
        image.putalpha(mask)
        validate_cutout(image)
    gray = ImageEnhance.Contrast(ImageOps.grayscale(source)).enhance(1.18)
    dot_canvas = Image.new("L", source.size, 248)
    dots = ImageDraw.Draw(dot_canvas)
    values = gray.load()
    for y in range(0, source.height, 5):
        for x in range(0, source.width, 5):
            radius = 3.5 * math.sqrt((255-float(values[x, y]))/255)
            dots.ellipse((x-radius, y-radius, x+radius, y+radius), fill=19)
    halftone = Image.blend(gray, dot_canvas, .32)
    screen = Image.merge("RGBA", (halftone, halftone, halftone, image.getchannel("A")))
    border = image.getchannel("A").filter(ImageFilter.MaxFilter(33)).point(_PAPER_BORDER)
    paper = Image.new("RGBA", source.size, "#E9E8E1")
    paper.putalpha(border)
    paper.alpha_composite(screen)
    return image, screen, paper


def paste_image(canvas, image, bounds, fit="contain"):
    horizontal, vertical, width, height = bounds
    target = point((width, height))
    resized = ImageOps.fit(image, target, Image.Resampling.LANCZOS, centering=(.5, .35)) if fit == "cover" else ImageOps.contain(image, target, Image.Resampling.LANCZOS)
    position = point((horizontal, vertical))
    position = (position[0] + (target[0]-resized.width)//2, position[1]+target[1]-resized.height)
    canvas.paste(resized, position, resized if resized.mode == "RGBA" else None)


def polaroid(portrait, tint, angle, signature=False):
    canvas = Image.new("RGBA", point((57, 76)), (0, 0, 0, 0))
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle((1, 1, canvas.width-2, canvas.height-2), radius=3*SCALE, fill="#FFFDF7", outline="#AAA1B2", width=1)
    inset = Image.new("RGBA", point((49, 61)), tint)
    resized = ImageOps.fit(portrait, inset.size, Image.Resampling.LANCZOS, centering=(.5, .3))
    inset.alpha_composite(resized)
    canvas.alpha_composite(inset, point((4, 4)))
    if signature:
        sketch(draw, bezier([(12,69),(20,58),(5,77),(27,68)]), "#524879", .35, 1)
        sketch(draw, bezier([(23,69),(25,65),(29,73),(40,67)]), "#524879", .3, 1)
    return canvas.rotate(angle, Image.Resampling.BICUBIC, expand=True)


def compose_background(style, source_path, plain_path, output):
    global RANDOM
    RANDOM = random.Random(20261025)
    cutout, halftone, torn = prepare_portrait(source_path)
    canvas = Image.open(plain_path).convert("RGB")
    draw = ImageDraw.Draw(canvas)
    if style == "blue-poster":
        paste_image(canvas, torn, (126,12,72,86))
    elif style == "serif-blue":
        paste_image(canvas, cutout, (120,15,78,95))
    elif style == "purple-doodle":
        paste_image(canvas, polaroid(cutout, "#C3BFCE", -2), (131,10,66,83))
        sketch(draw, [(132,13),(196,11),(197,93),(132,94),(132,13)], width=.45)
        brush(draw,180,82,18,6); brush(draw,151,17,16,4); star(draw,136,69,4,"#B3A0D4")
    elif style == "purple-sidebar":
        paste_image(canvas, polaroid(cutout,"#B9B6C5",6,signature=True),(7,8,65,80))
    elif style == "rust-editorial":
        # The no-photo design has a large burst here; replace it for the portrait variant.
        patch = grain("#EDE7DD", 1.8).crop(point((113,17,200,114)))
        canvas.paste(patch,point((113,17)))
        paste_image(canvas,halftone,(113,17,77,96))
        rectangle(draw,(184,17,199,113),"#B7472E")
        draw.ellipse(point((190,23,193,26)),fill="#EEE7DB")
    elif style == "blue-business":
        portrait=Image.new("RGBA",point((62,74)),"#EDF0F5")
        paste_image(portrait,cutout,(0,0,62,74),"cover")
        canvas.paste(portrait,point((14,50)),portrait)
    elif style == "blue-floral":
        paste_image(canvas,cutout,(117,8,88,114))
        boundary=[(0,100)]+bezier([(0,100),(57,70),(89,104),(143,112)])+bezier([(143,112),(173,118),(196,119),(210,119)])+[(210,164)]+bezier([(210,164),(190,210),(192,260),(184,297)])+[(0,297)]
        draw.polygon([point(p) for p in boundary],fill="#F8FAFC")
        path(draw,bezier([(0,99),(57,69),(89,103),(143,111)]),"#D5E7F1",1.1)
        path(draw,bezier([(210,164),(190,210),(192,260),(184,297)]),"#D4E4EF",.8)
    elif style == "beige-notebook":
        patch=grain("#F7F4F0",1.8).crop(point((123,12,198,103)))
        canvas.paste(patch,point((123,12)))
        portrait=Image.new("RGBA",point((70,85)),"#DDD0BD")
        paste_image(portrait,cutout,(0,0,70,85),"cover")
        mask=Image.new("L",portrait.size);ImageDraw.Draw(mask).ellipse((0,0,mask.width,mask.height),fill=255)
        portrait.putalpha(mask);canvas.paste(portrait,point((126,14)),portrait)
        path(draw,bezier([(162,12),(207,12),(210,102),(158,102)]),"#7F624D",.35)
        path(draw,bezier([(158,102),(136,104),(119,88),(125,60)]),"#7F624D",.35)
    else:
        raise ValueError("PORTRAIT_STYLE_UNKNOWN")
    canvas.save(output)
