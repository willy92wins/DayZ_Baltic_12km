"""Baltic bridge: native STAG 1WZD snapshots -> precise sparse delta + original 0WZD.

Usage: python -I precise_bridge.py SOURCE_JSON BASELINE_WRP EDITED_WRP OUT --roi X0 Y0 X1 Y1
SOURCE_JSON is the prepare_pilot.py source record (stag-pilot-source-v1).
Never substitutes STAG's material/object records for Baltic's. Output is a candidate,
not deployment approval. Snapshots are caller supplied; native capture evidence is
required to attribute them to STAG. Extent covers effective float32 heights, not
painted corrections which are currently protected/inactive. Replay requires the
same pinned original: a changed generation needs a fresh baseline.
Only complete delta.json plus matching output hashes identify a finished result;
interruption can leave an incomplete output directory, which must not be reused.
"""
import argparse
from decimal import Decimal, ROUND_HALF_EVEN
import hashlib
import io
import json
from pathlib import Path
import re
import struct

import numpy as np

HEADER = {'ncols', 'nrows', 'xllcorner', 'yllcorner', 'cellsize', 'nodata_value'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def asc_grid(raw):
    lines = raw.splitlines(keepends=True)
    header = {}
    require(len(lines) >= 7, 'ASC truncated')
    for line in lines[:6]:
        pair = line.decode('ascii').split()
        require(len(pair) == 2 and pair[0].lower() in HEADER and pair[0].lower() not in header, 'ASC header invalid')
        header[pair[0].lower()] = pair[1]
    require(set(header) == HEADER, 'ASC header incomplete')
    nx, ny = int(header['ncols']), int(header['nrows'])
    require(1 <= nx <= 4096 and 1 <= ny <= 4096, 'ASC dimensions invalid')
    require(all(np.isfinite(float(v)) for v in header.values()), 'ASC header nonfinite')
    require(float(header['cellsize']) > 0, 'ASC spacing invalid')
    require(len(lines) == ny + 6 and all(len(line.split()) == nx for line in lines[6:]), 'ASC rows invalid')
    grid = np.loadtxt(io.BytesIO(raw), skiprows=6, ndmin=2)
    require(grid.shape == (ny, nx) and np.isfinite(grid).all(), 'ASC heights invalid')
    require(np.max(np.abs(grid)) <= 10000 and not np.any(grid == float(header['nodata_value'])), 'ASC range or NoData invalid')
    return header, grid


def wrp_grid(raw, magic):
    require(len(raw) >= 24, 'WRP truncated header')
    m, tx, ty, nx, ny, tc = struct.unpack_from('<4s4If', raw)
    require(m == magic and 1 <= nx <= 4096 and 1 <= ny <= 4096, 'WRP format/dimensions invalid')
    require(tx > 0 and ty > 0 and np.isfinite(tc) and tc > 0, 'WRP texture geometry invalid')
    end = 24 + nx * ny * 4
    require(len(raw) > end, 'WRP truncated heights or missing tail')
    grid = np.frombuffer(raw, dtype='<f4', count=nx * ny, offset=24).reshape(ny, nx)
    require(np.isfinite(grid).all() and np.max(np.abs(grid)) <= 10000, 'WRP heights invalid')
    return (tx, ty, nx, ny, tc), grid, end


def derive(original, baseline, candidate, master, roi, max_delta=1.0):
    header, a = asc_grid(original)
    geometry, b, end = wrp_grid(baseline, b'1WZD')
    gc, c, ce = wrp_grid(candidate, b'1WZD')
    gm, m, me = wrp_grid(master, b'0WZD')
    ny, nx = a.shape
    step = float(header['cellsize'])
    require(b.shape == c.shape == m.shape == (ny, nx), 'grid shape mismatch')
    require(geometry == gc and end == ce and baseline[:24] == candidate[:24] and baseline[end:] == candidate[ce:], 'snapshots differ outside height block')
    for tx, ty, wx, wy, tc in (geometry, gm):
        require(abs(tx * tc / wx - step) <= 1e-9 and abs(ty * tc / wy - step) <= 1e-9, 'grid spacing mismatch')
    require(np.array_equal(b, a[::-1].astype('<f4')), 'baseline does not match complete original ASC')
    require(np.max(np.abs(m.astype('f8')[::-1] - a)) <= 0.0000501, 'master does not match ASC four-decimal source')
    bounds = np.asarray(roi, dtype=float)
    require(bounds.shape == (4,) and np.isfinite(bounds).all() and 0 <= bounds[0] <= bounds[2] <= (nx - 1) * step and 0 <= bounds[1] <= bounds[3] <= (ny - 1) * step, 'ROI invalid')
    require(np.isfinite(max_delta) and 0 < max_delta <= 1.0, 'pilot amplitude limit invalid')
    d = c.astype('f8') - b.astype('f8')
    changed = np.argwhere(d != 0)
    entries, by_row = [], {}
    for j, i in changed:
        x, y = int(i) * step, int(j) * step
        require(bounds[0] <= x <= bounds[2] and bounds[1] <= y <= bounds[3], 'effective delta outside authorized ROI')
        value = float(d[j, i])
        require(abs(value) <= max_delta, 'effective delta exceeds amplitude limit')
        row, col = ny - 1 - int(j), int(i)
        decimal = Decimal.from_float(value)
        entries.append({'row_from_north': row, 'col_from_west': col, 'delta_m_exact': str(decimal)})
        by_row.setdefault(row, {})[col] = decimal
    # Only changed tokens are rewritten; unedited heights retain all original bytes.
    output_lines = []
    for number, line in enumerate(original.splitlines(keepends=True)):
        edits = by_row.get(number - 6, {})
        if not edits:
            output_lines.append(line)
            continue
        pieces, last = [], 0
        for col, match in enumerate(re.finditer(rb'\S+', line)):
            if col in edits:
                value = (Decimal(match.group().decode()) + edits[col]).quantize(Decimal('0.000001'), rounding=ROUND_HALF_EVEN)
                pieces.extend((line[last:match.start()], format(value, '.6f').encode()))
                last = match.end()
        pieces.append(line[last:])
        output_lines.append(b''.join(pieces))
    patched = m.copy()
    for j, i in changed:
        patched[j, i] = float(m[j, i]) + float(d[j, i])
    wrp = master[:24] + patched.astype('<f4').tobytes() + master[me:]
    preview = b''.join(output_lines)
    return {'schema': 'baltic-stag-precise-delta-v1', 'status': 'CANDIDATE_FOR_REVIEW' if entries else 'NO_EFFECTIVE_HEIGHT_DELTA',
            'native_attribution': 'CALLER_SUPPLIED_SNAPSHOTS_REQUIRE_CAPTURE_EVIDENCE',
            'extent_scope': 'EFFECTIVE_FLOAT32_HEIGHTS', 'source_generation': 'EXACT_PINNED_SOURCE_ONLY',
            'roi_local_xy_m': list(map(float, bounds)), 'max_delta_m': max_delta,
            'changed_vertices': len(entries), 'entries': entries}, preview, wrp


def build(source_file, baseline_file, candidate_file, output, roi, max_delta=1.0):
    source_raw = Path(source_file).read_bytes()
    source = json.loads(source_raw)
    require(source['schema'] == 'stag-pilot-source-v1', 'source manifest schema unsupported')
    paths = [Path(source['asc']['path']), Path(baseline_file), Path(candidate_file), Path(source['wrp']['path'])]
    blobs = [p.read_bytes() for p in paths]
    hashes = [sha(raw) for raw in blobs]
    require(hashes[0] == source['asc']['sha256'] and hashes[3] == source['wrp']['sha256'], 'source identity mismatch')
    layer, preview, wrp = derive(*blobs, roi, max_delta)
    # All derivation uses the hashed bytes. Refuse drift before creating any output.
    require(all(sha(p.read_bytes()) == h for p, h in zip(paths, hashes)), 'input changed during derivation')
    require(Path(source_file).read_bytes() == source_raw, 'source manifest changed')
    out = Path(output)
    out.mkdir(exist_ok=False)
    for name, raw in [('preview.asc', preview), ('baltic_candidate.wrp', wrp)]:
        with (out / name).open('xb') as f:
            f.write(raw)
    layer['inputs'] = {str(p): h for p, h in zip(paths, hashes)}
    layer['source_manifest_sha256'] = sha(source_raw)
    layer['outputs'] = {'preview.asc': sha(preview), 'baltic_candidate.wrp': sha(wrp)}
    layer['completion'] = 'COMPLETE'
    with (out / 'delta.json').open('x', encoding='utf-8') as f:
        json.dump(layer, f, indent=2)
        f.write('\n')
    return layer


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ('source', 'baseline', 'candidate', 'output'):
        p.add_argument(arg)
    p.add_argument('--roi', nargs=4, type=float, required=True)
    p.add_argument('--max-delta', type=float, default=1.0)
    a = p.parse_args()
    result = build(a.source, a.baseline, a.candidate, a.output, a.roi, a.max_delta)
    print(json.dumps({k: result[k] for k in ('status', 'changed_vertices', 'extent_scope', 'completion')}))


if __name__ == '__main__':
    main()
