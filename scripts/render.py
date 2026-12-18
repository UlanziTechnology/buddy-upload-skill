"""Compose a Buddy cover and preview locally from a transparent front render."""
import argparse
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFilter, ImageFont

from check_images import check_images, inspect_png

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
WHITE = (255, 255, 255)
INK = (32, 29, 37)


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def scaled(image, width):
    height = round(width * image.height / image.width)
    if min(width, height) < 1:
        raise ValueError('Check the model proportions and scale')
    return image.resize((width, height), Image.Resampling.LANCZOS)


def assemble(model, scale, height):
    with Image.open(ASSETS / 'buddy_device_body.png') as source:
        body = source.convert('RGBA')
    # Studio shows a 22 x 44 post behind a 135 x 200 body. Seat the
    # decoration over the post, leaving a narrow metal joint exposed.
    gap = 0.026
    width = round(min(height / (body.height / body.width + gap + scale * model.height / model.width),
                      680 / scale))
    if width < 12 or width * scale < 2:
        raise ValueError('Model proportions or scale leave too little room for the assembly')
    body = scaled(body, width)
    model = scaled(model, round(width * scale))
    with Image.open(ASSETS / 'buddy_device_top.png') as source:
        post = scaled(source.convert('RGBA'), round(width * 22 / 135))
    joint = model.height + round(width * gap)
    product = Image.new('RGBA', (max(width, model.width), joint + body.height))
    # The post extends into both parts. Show only the exposed centre section.
    visible = (post.height - (joint - model.height)) // 2
    post = post.crop((0, visible, post.width, visible + joint - model.height))
    for part, y in ((post, model.height), (body, joint), (model, 0)):
        product.alpha_composite(part, ((product.width - part.width) // 2, y))
    return product, width


def shadow(canvas, x, y, rx, ry, blur, opacity):
    mask = Image.new('L', canvas.size)
    ImageDraw.Draw(mask).ellipse((x-rx, y-ry, x+rx, y+ry), fill=opacity)
    canvas.paste(INK, (0, 0, *canvas.size), mask.filter(ImageFilter.GaussianBlur(blur)))


def headline(draw, title, font, accent):
    lines = [part.strip() for part in title.split('|')]
    if not all(lines) or len(lines) > 2:
        raise ValueError('Use one or two nonempty title lines separated by |')
    if not font:
        if not title.isascii():
            raise ValueError('Specify --font with glyphs for your title')
        candidates = ('/System/Library/Fonts/Supplemental/Arial Bold.ttf',
                      'C:/Windows/Fonts/arialbd.ttf',
                      '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
        font = next((path for path in candidates if Path(path).is_file()), None)
    if not font:
        raise ValueError('Supply --font with a path to a bold TTF or OTF file')
    for size in range(184, 39, -2):
        face = ImageFont.truetype(font, size)
        boxes = [face.getbbox(line) for line in lines]
        if max(right-left for left, _, right, _ in boxes) <= 885:
            break
    else:
        raise ValueError('Shorten the title')
    y = 460 - (len(lines) * size) // 2
    for i, (line, (left, top, _, _)) in enumerate(zip(lines, boxes)):
        draw.text((155-left, y-top), line, font=face, fill=INK if i == 0 else mix(accent, INK, .25))
        y += size
    draw.rounded_rectangle((155, y+20, 267, y+32), 6, fill=accent)


def scene(model, accent, args, cover):
    width, height = (2048 if cover else 1536), 1024
    product, body = assemble(model, args.scale, 792 if cover else 820)
    x = 1450 if cover and args.title else width // 2
    floor = 884 if cover else 893
    background = Image.linear_gradient('L').resize((width, height))
    canvas = Image.new('RGB', background.size, mix(WHITE, accent, .035))
    canvas.paste(mix(WHITE, accent, .23), (0, 0, width, height), background)
    draw = ImageDraw.Draw(canvas)
    if cover:
        draw.ellipse((x-521, -75, x+521, 967), fill=mix(WHITE, accent, .26))
        # A broad wave echoes the decoration colour without crossing the title.
        for offset, color in ((-24, WHITE), (0, accent)):
            wave = [(u, 870 + offset - round(136 * (u / width)**2)) for u in range(width+1)]
            draw.polygon(wave + [(width, height), (0, height)], fill=color)
        if args.title:
            headline(draw, args.title, args.font, accent)
    else:
        draw.rounded_rectangle((x-532, 12, x+532, 1612), 532, fill=mix(WHITE, accent, .06))
        draw.rectangle((x-620, floor+40, x+620, height), fill=mix(accent, INK, .12))
        draw.ellipse((x-620, floor-65, x+620, floor+145), fill=mix(WHITE, accent, .38))
    # Smooth the vector edges before placing the sharp product layers.
    canvas = canvas.filter(ImageFilter.GaussianBlur(.65))
    shadow(canvas, x+body//5, floor, body*4//5, 30, 29, 66)
    shadow(canvas, x, floor-2, body//2, 10, 7, 148)
    canvas.paste(product, (x-product.width//2, floor-product.height), product)
    return canvas


def render(args):
    inspect_png(args.model, None)
    with Image.open(args.model) as source:
        model = source.convert('RGBA')
    alpha = model.getchannel('A')
    if alpha.getextrema()[0] != 0:
        raise ValueError('Use a transparent PNG cutout of the decoration alone')
    model = model.crop(alpha.getbbox())
    if not 0 < args.scale <= 4:
        raise ValueError('Use a model width between 0 (exclusive) and 4 body widths')
    accent = (ImageColor.getcolor(args.accent, 'RGB') if args.accent else
              model.resize((1, 1), Image.Resampling.BOX).getpixel((0, 0))[:3])
    outputs = [args.output / name for name in ('cover.png', 'banner-1.png')]
    args.output.mkdir(parents=True, exist_ok=True)
    if any(path.exists() for path in outputs):
        raise ValueError('Choose a fresh output directory to preserve existing artwork')
    for i, path in enumerate(outputs):
        image = scene(model, accent, args, cover=i == 0)
        with path.open('xb') as stream:
            image.save(stream, format='PNG')
    check_images(dict(coverUrl=outputs[0].name, banner=[outputs[1].name]),
                 args.output, partial=True, report=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model', type=Path, help='transparent front PNG of just the decoration')
    parser.add_argument('output', type=Path)
    parser.add_argument('--title', help='optional approved cover title, use | for a line break')
    parser.add_argument('--font', help='font file supporting all title characters')
    parser.add_argument('--scale', type=float, default=1.2, help='decoration width in body widths')
    parser.add_argument('--accent', help='CSS colour, e.g. "#EA5041" (default uses the model)')
    try:
        render(parser.parse_args())
    except (OSError, ValueError, Image.DecompressionBombError) as exc:
        parser.error(str(exc))
