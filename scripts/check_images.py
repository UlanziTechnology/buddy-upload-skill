"""Check Buddy PNGs from a local metadata file or individual artwork paths."""
import argparse
import json
from math import gcd
from pathlib import Path
import struct

from PIL import Image

LIMIT = 50 * 1024 * 1024
COVER = (2, 1)
PREVIEW = (3, 2)


def ratio(width, height):
    divisor = gcd(width, height)
    return f'{width // divisor}:{height // divisor}'


def inspect_png(path, expected):
    size = path.stat().st_size
    if not path.is_file() or not 0 < size <= LIMIT:
        raise ValueError(f'expected a nonempty file up to 50 MiB, got {size} bytes')
    with Image.open(path) as image:
        actual = f'{image.format} {image.width}x{image.height} {ratio(*image.size)} {size} bytes'
        if image.format != 'PNG':
            raise ValueError(actual + ' (expected PNG)')
        image.verify()
    with path.open('rb') as stream:
        stream.seek(-12, 2)
        if stream.read() != b'\x00\x00\x00\x00IEND\xaeB\x60\x82':
            raise ValueError(actual + ' (invalid PNG end marker)')
    with Image.open(path) as image:
        image.load()
        if image.convert('RGBA').getchannel('A').getextrema()[1] == 0:
            raise ValueError(actual + ' (fully transparent)')
        if expected and image.width * expected[1] != image.height * expected[0]:
            raise ValueError(f'{actual} (expected {ratio(*expected)})')
    return actual


def check_images(data, base, *, partial=False, report=False):
    if not isinstance(data, dict):
        raise ValueError('Expected a JSON object')
    paths = {}
    errors = []

    def check(field, name, expected, value):
        try:
            if not isinstance(value, str) or not value.strip():
                raise ValueError('missing file path')
            path = (base / value).resolve()
            details = inspect_png(path, expected)
            if name != 'icon.png' and path == paths.get('icon.png'):
                raise ValueError('the decoration must be separate from listing artwork')
            paths[name] = path
            if report:
                print(f'PASS {field}  {details}  {path}')
        except (OSError, ValueError, SyntaxError, EOFError, struct.error, Image.DecompressionBombError) as exc:
            errors.append(f'FAIL {field}  {value!r}  {exc}')

    if not partial or 'icon' in data:
        check('icon', 'icon.png', None, data.get('icon'))
    if not partial or 'coverUrl' in data:
        check('coverUrl', 'cover.png', COVER, data.get('coverUrl'))
    if not partial or 'banner' in data:
        banners = data.get('banner')
        if not isinstance(banners, list) or not 1 <= len(banners) <= 3:
            errors.append('FAIL banner  expected one to three preview paths')
        else:
            for i, value in enumerate(banners):
                check(f'banner[{i}]', f'banner-{i+1}.png', PREVIEW, value)
    if errors:
        raise ValueError('\n'.join(errors))
    return paths


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, nargs='?', help='path to meta.json')
    parser.add_argument('--icon')
    parser.add_argument('--cover', dest='coverUrl')
    parser.add_argument('--banner', nargs='+', help='one to three previews in order')
    args = parser.parse_args()
    files = {k: v for k, v in vars(args).items() if k != 'source' and v is not None}
    if bool(args.source) == bool(files):
        parser.error('supply either meta.json or individual image flags')
    try:
        if args.source:
            source = args.source.resolve()
            check_images(json.loads(source.read_text(encoding='utf-8-sig')), source.parent, report=True)
        else:
            check_images(files, Path.cwd(), partial=True, report=True)
    except (OSError, ValueError) as exc:
        parser.exit(1, f'{exc}\n')
