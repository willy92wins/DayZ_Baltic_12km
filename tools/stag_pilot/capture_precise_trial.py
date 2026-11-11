"""Fixed, bounded native calibration. Never saves the loaded ASC; no UI calls."""
import hashlib
import importlib.util
import json
from pathlib import Path
import time

ROOT = Path(r'E:\DayZ-Baltic-Build\stag-precision-bridge-20261111')
MAP = Path(r'E:\DayZ-Baltic-Build\stag-vision-pilot-20261105\stag_map\baltic_kit7_heights.asc')
SHA = 'cc28b1fc7d5f9c6a07b9c186dd9922e0c3bf1965cf9049c20def2280f830ac1f'
EDITS = [([6912, 6900], 'raise', 0.1234), ([6972, 6852], 'lower', 0.2345), ([7044, 6936], 'raise', 0.0003)]


def main():
    report_path = ROOT / 'capture-result.json'
    if report_path.exists():
        raise RuntimeError('Existing run: inspect instead of retrying writes')
    spec = importlib.util.spec_from_file_location('transport', r'E:\DayZ-Baltic-Build\stag-vision-pilot-20261105\tools\stag_mcp.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    s = m.McpSession('http://127.0.0.1:8766/mcp', 30, m.EvidenceLog(str(ROOT / 'native-calibration')))
    report = {'edits': EDITS, 'status': 'INCOMPLETE', 'accepted': 0}

    def call(name, arguments):
        result = s.request('tools/call', {'name': name, 'arguments': arguments})
        if result.get('isError'):
            raise RuntimeError(result)
        return json.loads(next(c['text'] for c in result['content'] if c['type'] == 'text'))

    def guard(expected_cells):
        b = call('backups', {'action': 'status'})
        e = call('editor_status', {})
        c = call('correction', {'action': 'status'})
        assert Path(b['map']).resolve() == MAP.resolve() and hashlib.sha256(MAP.read_bytes()).hexdigest() == SHA
        assert e['map']['cells'] == [2048, 2048] and e['map']['cell_size'] == 6 and not e['layers']
        assert c['enabled'] and c['protect'] and c['cells'] == expected_cells
        return c

    def export(name):
        target = ROOT / name
        assert not target.exists()
        start = call('wrp_export', {'action': 'export', 'file': str(target), 'template': str(ROOT / 'template-header-probe.wrp')})
        assert start['started']
        for _ in range(60):
            z = call('wrp_export', {'action': 'status'})
            if not z['running'] and z['last'] and Path(z['last']['file']).resolve() == target.resolve():
                assert z['last']['ok'] and z['last']['verified'] and z['last']['error'] is None
                return z
            time.sleep(0.25)
        raise RuntimeError('Export did not settle: do not retry write blindly')

    try:
        s.initialize()
        report['before'] = guard(0)
        report['responses'] = []
        for point, mode, amount in EDITS:
            guard(report['accepted'] * 9)
            result = call('edit_heights', {'points': [point], 'mode': mode, 'amount': amount, 'width': 6, 'fade': 6, 'layer': 'correction'})
            report['accepted'] += 1
            report['responses'].append(result)
            assert result['changed_points'] == 9
        report['edited'] = guard(27)
        report['native_centres'] = [call('correction', {'action': 'at', 'x': p[0], 'y': p[1]}) for p, _, _ in EDITS]
        report['export'] = export('edited-native.wrp')
    finally:
        try:
            if report['accepted']:
                guard(report['accepted'] * 9)
                report['undo'] = call('undo', {'steps': report['accepted'], 'redo': False})
                assert report['undo']['done'] == report['accepted']
                report['restored'] = guard(0)
                report['restored_export'] = export('restored-native.wrp')
                assert (ROOT / 'baseline-native.wrp').read_bytes() == (ROOT / 'restored-native.wrp').read_bytes()
                report['status'] = 'CAPTURED_AND_FULL_WRP_UNDO_VERIFIED' if 'export' in report else 'RESTORED_AFTER_FAILURE'
        finally:
            s.close()
            with report_path.open('x', encoding='utf-8') as f:
                json.dump(report, f, indent=2)
                f.write('\n')
            print(json.dumps({'status': report['status'], 'accepted_edits': report['accepted']}))


if __name__ == '__main__':
    main()
