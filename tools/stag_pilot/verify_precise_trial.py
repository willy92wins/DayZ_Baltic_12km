"""Fixed independent native-reference oracle: stdlib array/struct/Decimal, no bridge import."""
from array import array
from decimal import Decimal, ROUND_HALF_EVEN
import hashlib
import json
from pathlib import Path
import struct
import sys

ROOT = Path(r'E:\DayZ-Baltic-Build\stag-precision-bridge-20261111')


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def heights(path):
    with Path(path).open('rb') as f:
        header = f.read(24)
        magic, tx, ty, nx, ny, cell = struct.unpack('<4s4If', header)
        assert magic in (b'0WZD', b'1WZD') and (nx, ny) == (2048, 2048) and tx * cell / nx == ty * cell / ny == 6
        raw = f.read(nx * ny * 4)
        assert len(raw) == nx * ny * 4
    values = array('f')
    values.frombytes(raw)
    if sys.byteorder != 'little':
        values.byteswap()
    return header, values, raw


def main():
    source = json.loads((ROOT / 'source-manifest.json').read_text())
    asc = Path(source['asc']['path'])
    master = Path(source['wrp']['path'])
    out = ROOT / 'candidate'
    base_head, base, _ = heights(ROOT / 'baseline-native.wrp')
    cand_head, candidate, _ = heights(ROOT / 'edited-native.wrp')
    mh, original, original_bytes = heights(master)
    oh, patched, patched_bytes = heights(out / 'baltic_candidate.wrp')
    assert base_head == cand_head and mh == oh
    changed = [i for i, (a, b) in enumerate(zip(base, candidate, strict=True)) if a != b]
    centres = [(1152, 1150, Decimal('.1234')), (1162, 1142, Decimal('-.2345')), (1174, 1156, Decimal('.0003'))]
    expected = {(j + dy) * 2048 + i + dx for i, j, _ in centres for dy in (-1, 0, 1) for dx in (-1, 0, 1)}
    assert set(changed) == expected and len(changed) == 27
    native_errors = []
    for i, j, desired in centres:
        n = j * 2048 + i
        actual = Decimal(candidate[n]) - Decimal(base[n])
        error = abs(actual - desired)
        assert error < Decimal('.00001'), 'native command amplitude differs'
        native_errors.append({'x': i * 6, 'y': j * 6, 'requested_m': str(desired), 'native_delta_m': str(actual), 'absolute_error_m': str(error)})
    reference = bytearray(original_bytes)
    sparse = {}
    max_wrp_delta_error = Decimal(0)
    for n in changed:
        d = float(candidate[n]) - float(base[n])
        struct.pack_into('<f', reference, n * 4, float(original[n]) + d)
        sparse[(2047 - n // 2048, n % 2048)] = Decimal(candidate[n]) - Decimal(base[n])
        max_wrp_delta_error = max(max_wrp_delta_error, abs((Decimal(patched[n]) - Decimal(original[n])) - sparse[(2047 - n // 2048, n % 2048)]))
    assert bytes(reference) == patched_bytes, 'WRP height block differs from independent float32 consumer'
    assert max_wrp_delta_error < Decimal('.001')
    with master.open('rb') as a, (out / 'baltic_candidate.wrp').open('rb') as b:
        a.seek(24 + len(original_bytes)); b.seek(24 + len(original_bytes))
        while True:
            left, right = a.read(1 << 20), b.read(1 << 20)
            assert left == right, 'nonheight metadata changed'
            if not left:
                break
    max_ascii_error = Decimal(0)
    with asc.open('rb') as a, (out / 'preview.asc').open('rb') as b:
        assert [a.readline() for _ in range(6)] == [b.readline() for _ in range(6)]
        for row, (left, right) in enumerate(zip(a, b, strict=True)):
            l, p = left.split(), right.split()
            assert len(l) == len(p) == 2048
            expected_tokens = l.copy()
            for col in range(2048):
                if (row, col) not in sparse:
                    assert l[col] == p[col]
                    continue
                value = Decimal(l[col].decode()) + sparse[(row, col)]
                expected_tokens[col] = format(value.quantize(Decimal('.000001'), rounding=ROUND_HALF_EVEN), '.6f').encode()
                n = (2047 - row) * 2048 + col
                max_ascii_error = max(max_ascii_error, abs(Decimal(p[col].decode()) - Decimal(candidate[n])))
            assert left == b' '.join(l) + b' \n' and right == b' '.join(expected_tokens) + b' \n'
        assert row == 2047
    assert max_ascii_error < Decimal('.001')
    layer = json.loads((out / 'delta.json').read_text())
    actual_entries = {(e['row_from_north'], e['col_from_west']): Decimal(e['delta_m_exact']) for e in layer['entries']}
    assert len(layer['entries']) == 27 and actual_entries == sparse
    assert layer['completion'] == 'COMPLETE'
    for name, h in layer['outputs'].items():
        assert digest(out / name) == h
    for key in ('asc', 'wrp'):
        assert digest(source[key]['path']) == source[key]['sha256']
    assert (ROOT / 'restored-native.wrp').read_bytes() == (ROOT / 'baseline-native.wrp').read_bytes()
    capture = json.loads((ROOT / 'capture-result.json').read_text())
    assert capture['status'] == 'CAPTURED_AND_FULL_WRP_UNDO_VERIFIED' and capture['undo']['done'] == 3
    result = {'schema': 'baltic-stag-precision-proof-v1', 'status': 'PASS_PRECISION_BRIDGE',
              'native_reference': 'ACTUAL_STAG_BINARY_EXPORTS', 'vertices': len(base), 'changed_vertices': 27,
              'unchanged_vertices_and_bytes': len(base) - 27, 'native_command_checks': native_errors,
              'max_preview_absolute_error_vs_native_m': str(max_ascii_error),
              'max_patched_wrp_delta_error_vs_native_m': str(max_wrp_delta_error),
              'master_header_materials_objects_preserved': True, 'full_undo_wrp_byte_identical': True,
              'source_hashes_unchanged': True, 'computer_use': 'NOT_USED',
              'scope': 'Precise height transfer only; calibration is not product deployment.', 'adversarial': 'PENDING'}
    with (ROOT / 'precision-proof.json').open('x', encoding='utf-8') as f:
        json.dump(result, f, indent=2); f.write('\n')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
