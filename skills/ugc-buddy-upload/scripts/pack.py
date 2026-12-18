"""Build a local Buddy submission archive. No network or account access."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import uuid
from zipfile import ZipFile, ZIP_DEFLATED
from PIL import Image

LOCALES = ('zh_CN', 'en_US', 'de_DE', 'ja_JP', 'ko_KR', 'pt_PT', 'es_ES')
LIMIT = 50 * 1024 * 1024


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def text(value, limit, key):
    require(isinstance(value, str) and 0 < len(value.strip()) <= limit, f'{key} must contain 1 to {limit} characters')
    require(all(ord(c) <= 65535 for c in value), f'{key} contains characters the site cannot store')
    return value.strip()


def pack(source, output):
    source = source.resolve()
    raw = json.loads(source.read_text(encoding='utf-8-sig'))
    require(isinstance(raw, dict), 'Expected a JSON object')
    require(output.suffix.lower() == '.zip' and not output.exists(), 'Choose a new output path ending in .zip')
    identity = raw.get('uuid', '')
    if identity:
        require(isinstance(identity, str) and str(uuid.UUID(identity)) == identity, 'Use the original UUID for updates')
    else:
        require(identity == '', 'Leave uuid empty for a new asset')
    version = raw.get('version', '1.0.0')
    require(isinstance(version, str) and re.fullmatch(r'(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}', version), 'Use an x.y.z version')
    meta = dict(uuid=identity, version=version, author=text(raw.get('author'), 32, 'author'),
                icon='icon.png', model='model.stp', coverUrl='cover.png', banner=[],
                support=['Windows', 'macOS'])
    if raw.get('updateNote'):
        meta['updateNote'] = text(raw['updateNote'], 1000, 'updateNote')
    for field, length in [('productName', 40), ('overview', 300), ('detailDesc', 1000)]:
        mapping = raw.get(field)
        require(isinstance(mapping, dict) and set(mapping) == set(LOCALES), field + ' requires all seven locales')
        meta[field] = {k: text(mapping[k], length, f'{field}.{k}') for k in LOCALES}
    paths = {}
    def add(name, value, ratio=None):
        require(isinstance(value, str) and value.strip(), name + ' requires a file path')
        path = (source.parent / value).resolve()
        require(path.is_file() and 0 < path.stat().st_size <= LIMIT, f'Missing, empty, or oversized file {path}')
        if name == 'model.stp':
            model = path.read_bytes().strip()
            require(model.startswith(b'ISO-10303-21;') and model.endswith(b'END-ISO-10303-21;'), 'Invalid STEP header or footer')
        else:
            with Image.open(path) as image:
                require(image.format == 'PNG', f'{path} must be a PNG')
                if ratio:
                    require(image.width * ratio[1] == image.height * ratio[0], f'{path} must have an aspect ratio of {ratio[0]}:{ratio[1]}')
                image.load()
        paths[name] = path
    add(meta['icon'], raw.get('icon'))
    add(meta['model'], raw.get('model'))
    add(meta['coverUrl'], raw.get('coverUrl'), (2, 1))
    banners = raw.get('banner')
    require(isinstance(banners, list) and 1 <= len(banners) <= 3, 'Provide one to three banners')
    for i, path in enumerate(banners, 1):
        name = f'banner-{i}.png'
        add(name, path, (3, 2))
        meta['banner'].append(name)
    encoded = json.dumps(meta, indent=2, ensure_ascii=False).encode('utf-8')
    require(len(encoded) <= 128 * 1024 and sum(p.stat().st_size for p in paths.values()) + len(encoded) <= 2 * LIMIT,
            'Metadata exceeds 128 KiB or uncompressed files exceed 100 MiB')
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('xb') as stream:
        try:
            with ZipFile(stream, 'w', ZIP_DEFLATED) as archive:
                archive.writestr('meta.json', encoded)
                for name, path in paths.items():
                    archive.write(path, name)
            stream.flush()
            require(output.stat().st_size <= LIMIT, 'The ZIP exceeds 50 MiB')
            with ZipFile(output) as archive:
                require(archive.testzip() is None and json.loads(archive.read('meta.json')) == meta, 'ZIP verification failed')
        except BaseException:
            output.unlink()
            raise
    print(json.dumps(dict(zip=str(output.resolve()), version=version, uuid=identity or 'Assigned by UGC',
                          images=len(banners), sha256=sha256(output.read_bytes()).hexdigest()), ensure_ascii=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    try:
        pack(args.source, args.output)
    except (ValueError, OSError, KeyError) as exc:
        parser.error(str(exc))
