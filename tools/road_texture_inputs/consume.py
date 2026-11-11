"""Independent PAA/DDS consumer. Structural acceptance is not visual acceptance."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import io
import json
import struct
import time
import numpy as np
from PIL import Image

spec = importlib.util.spec_from_file_location('bounded_lzo', Path(__file__).with_name('lzo_reader.py'))
lzo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lzo)


def require(value, why):
    if not value:
        raise ValueError(why)


def pin(path, sha):
    p = Path(path)
    for q in [p, *p.parents]:
        require(not q.is_symlink() and not getattr(q.lstat(), 'st_file_attributes', 0) & 1024, 'REPARSE')
    b = p.read_bytes()
    require(hashlib.sha256(b).hexdigest() == sha, 'HASH:' + str(p))
    return b


def dds(raw, w, h, kind):
    b = struct.pack('<4s7I', b'DDS ', 124, 0x81007, h, w, len(raw), 0, 1)
    b += bytes(44) + struct.pack('<II4s5I', 32, 4, b'DXT1' if kind == 0xff01 else b'DXT5', 0, 0, 0, 0, 0)
    b += struct.pack('<5I', 0x1000, 0, 0, 0, 0)
    im = Image.open(io.BytesIO(b + raw))
    im.load()
    return im.convert('RGBA')


def read_paa(blob, expected_type):
    require(0 < len(blob) <= 4194304, 'PAA_SIZE')
    kind, = struct.unpack_from('<H', blob)
    require(kind == expected_type, 'PAA_TYPE')
    pos = 2
    tags = {}
    while blob[pos:pos+4] == b'GGAT':
        name = blob[pos+4:pos+8]
        size, = struct.unpack_from('<I', blob, pos+8)
        require(name not in tags and size <= 4096 and pos+12+size <= len(blob), 'TAG')
        tags[name] = blob[pos+12:pos+12+size]
        pos += 12 + size
    pal, = struct.unpack_from('<H', blob, pos)
    require(pal == 0, 'PALETTE')
    pos += 2
    mips = []
    offsets = []
    largest = None
    while True:
        require(pos+4 <= len(blob), 'TRUNCATED_MIP')
        w, h = struct.unpack_from('<HH', blob, pos)
        if (w, h) == (0, 0):
            require(all(x == 0 for x in blob[pos:]) and len(blob)-pos <= 6, 'TRAILING_DATA')
            break
        offsets.append(pos)
        require(pos+7 <= len(blob), 'TRUNCATED_MIP')
        size = int.from_bytes(blob[pos+4:pos+7], 'little')
        compressed = bool(w & 0x8000)
        w &= 0x7fff
        require(1 <= w <= 512 and 1 <= h <= 512 and w & (w-1) == 0 and h & (h-1) == 0, 'DIMENSION')
        require(size > 0 and pos+7+size <= len(blob), 'TRUNCATED_MIP')
        if mips:
            require((w, h) == tuple(max(1, x//2) for x in mips[-1]), 'MIP_CHAIN')
        raw = blob[pos+7:pos+7+size]
        wanted = max(1, (w+3)//4)*max(1, (h+3)//4)*(8 if kind == 0xff01 else 16)
        if compressed:
            raw, used = lzo.lzo1x_decompress(raw, wanted)
            require(used == size, 'LZO_SIZE')
        require(len(raw) == wanted, 'DXT_SIZE')
        decoded = dds(raw, w, h, kind)
        if largest is None:
            largest = decoded
        mips.append((w, h))
        pos += 7 + size
    # Actual Binarize terrain PAAs end at one DXT block (4x4), not 1x1.
    require(mips and mips[-1] == (min(4, mips[0][0]), min(4, mips[0][1])), 'MIP_CHAIN_INCOMPLETE')
    require(b'SFFO' in tags, 'OFFS')
    packed = tags[b'SFFO']
    require(len(packed) % 4 == 0, 'OFFS')
    actual = [x[0] for x in struct.iter_unpack('<I', packed)]
    require(actual[:len(offsets)] == offsets and not any(actual[len(offsets):]), 'OFFS')
    return largest, mips


def consume(c, root):
    start = time.monotonic()
    for x in c['tools'] + c['scripts']:
        pin(x['path'], x['sha256'])
    manifest = json.loads(pin(c['c1b']['path'], c['c1b']['sha256']))
    expected = {Path(x['dest']).name: x for x in manifest['files'] if x['dest'].endswith('.png')}
    require(expected, 'EMPTY_CATALOG')
    report = json.loads((root / 'report.json').read_bytes())
    require(report['status'] == 'CONVERTED_UNVERIFIED' and report['source_postcheck'] is True
            and report['tools_postcheck'] is True, 'PRODUCER_INCOMPLETE')
    records = {Path(x['source']['dest']).name: x for x in report['records']}
    require(len(records) == len(report['records']) and set(records) == set(expected), 'CATALOG')
    require({x.name for x in (root/'png').iterdir()} == set(expected), 'PNG_INVENTORY')
    require({x.name for x in (root/'paa').iterdir()} == {Path(x).with_suffix('.paa').name for x in expected}, 'PAA_INVENTORY')
    results = []
    for name, row in sorted(expected.items()):
        require(time.monotonic()-start < 300, 'CONSUMER_BUDGET')
        r = records[name]
        require(r['source'] == row, 'SOURCE_BINDING')
        copied = pin(root/'png'/name, row['sha256'])
        for arm in ['control', 'candidate']:
            pin(Path(c['source_stage'])/arm/'root'/row['dest'], row['sha256'])
        path = root/'paa'/Path(name).with_suffix('.paa')
        blob = pin(path, r['paa']['sha256'])
        rec = r['receipt']
        private = root/'work'/Path(name).stem
        require(rec['command'] == [c['converter'], str(root/'png'/name), str(path)]
                and rec['rc'] == 0 and rec['reason'] is None and rec['seconds'] <= 12,
                'RECEIPT')
        require(rec['cwd'] == str(private) and rec['env_extra'] == {'TEMP': str(private), 'TMP': str(private)}, 'PRIVATE_WORK')
        for stream in ['stdout', 'stderr']:
            require(Path(rec[stream]['path']) == root/'logs'/Path(name).stem/stream, 'LOG_PATH')
            pin(rec[stream]['path'], rec[stream]['sha256'])
        image, mips = read_paa(blob, 0xff01 if name.endswith('_lco.png') else 0xff05)
        source = Image.open(io.BytesIO(copied)).convert('RGBA')
        require(source.size == image.size or image.size == (1, 1), 'SOURCE_DIMENSION')
        if image.size == (1, 1):
            arr = np.asarray(source)
            require(np.all(arr == arr[0, 0]), 'INVALID_AUTOREDUCTION')
        decoded = np.asarray(image.resize(source.size, Image.Resampling.NEAREST)).astype(np.float32)
        error = decoded - np.asarray(source).astype(np.float32)
        prior = Path(c['prior_work'])/row['dest'].replace('.png', '.paa')
        results.append({'name': name, 'paa_sha256': r['paa']['sha256'], 'mips': mips,
                        'rmse_rgba': np.sqrt(np.mean(error*error, axis=(0, 1))).tolist(),
                        'max_abs_rgba': np.max(np.abs(error), axis=(0, 1)).tolist(),
                        'prior_native_equal': prior.read_bytes() == blob if prior.is_file() else None})
    verdict = {'status': 'PRECONVERTED_INPUTS_STRUCTURALLY_VERIFIED', 'seconds': time.monotonic()-start,
               'files': len(results), 'results': results,
               'limits': ['Lossy pixel errors measured, not a visual fidelity PASS.',
                          'No WRP compile, config acceptance, runtime or deployment.']}
    with (root/'consumer.json').open('x', encoding='utf-8') as f:
        json.dump(verdict, f, indent=2)
    print(json.dumps({k: v for k, v in verdict.items() if k != 'results'}), flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--contract', required=True)
    p.add_argument('--sha', required=True)
    a = p.parse_args()
    c = json.loads(pin(a.contract, a.sha))
    consume(c, Path(c['output']))
