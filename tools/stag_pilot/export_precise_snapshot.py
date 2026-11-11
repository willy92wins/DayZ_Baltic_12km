"""Capture an immutable STAG WRP snapshot without UI or saving the loaded ASC.

python -I export_precise_snapshot.py SOURCE_JSON EXPECTED_LOADED_ASC TEMPLATE_1WZD OUT_WRP --baseline
Omit --baseline for the edited capture. Keep the editor stable during each capture:
the before/after comparison sees only the editor's rounded summary, not concurrent
submillimetre changes. This is not an atomic editing transaction.
Height-only bridge: object layers must be absent. The 1WZD template supplies only
snapshot materials; Baltic's original metadata is preserved by precise_bridge.py.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import time

import numpy as np


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('source', 'expected_map', 'template', 'output'):
        p.add_argument(name, type=Path)
    p.add_argument('--baseline', action='store_true')
    a = p.parse_args()
    receipt_path = Path(str(a.output) + '.capture.json')
    if a.output.exists() or receipt_path.exists():
        raise ValueError('capture output already exists')
    source_raw = a.source.read_bytes()
    source = json.loads(source_raw)
    if source['schema'] != 'stag-pilot-source-v1' or digest(source['asc']['path']) != source['asc']['sha256'] or digest(a.expected_map) != source['asc']['sha256']:
        raise ValueError('source identity mismatch')
    if a.template.read_bytes()[:4] != b'1WZD':
        raise ValueError('capture template must be 1WZD')
    template_sha = digest(a.template)
    # Native export has no exclusive-write option. Give it a new, owned directory
    # and publish the validated result with xb, never over another writer's file.
    stage = Path(str(a.output) + '.capture-work')
    stage.mkdir(exist_ok=False)
    native_path = stage / 'snapshot.wrp'
    transport_path = Path(r'E:\DayZ-Baltic-Build\stag-vision-pilot-20261105\tools\stag_mcp.py')
    bridge_path = Path(__file__).with_name('precise_bridge.py')
    runtime_hashes = {str(p): digest(p) for p in (transport_path, bridge_path)}
    spec = importlib.util.spec_from_file_location('transport', transport_path)
    transport = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(transport)
    session = transport.McpSession('http://127.0.0.1:8766/mcp', 30,
                                  transport.EvidenceLog(str(stage / 'mcp')))

    def call(name, arguments):
        r = session.request('tools/call', {'name': name, 'arguments': arguments})
        if r.get('isError'):
            raise RuntimeError(r)
        return json.loads(next(c['text'] for c in r['content'] if c['type'] == 'text'))

    def observe():
        state = call('editor_status', {})
        loaded = call('backups', {'action': 'status'})
        correction = call('correction', {'action': 'status'})
        if Path(loaded['map']).resolve() != a.expected_map.resolve() or state['layers']:
            raise ValueError('wrong loaded map or object layers present')
        if digest(a.expected_map) != source['asc']['sha256']:
            raise ValueError('loaded ASC changed on disk')
        if a.baseline and correction['cells']:
            raise ValueError('baseline has native corrections')
        return {'map': state['map'], 'correction': correction}

    report = {'status': 'INCOMPLETE', 'source_sha256': hashlib.sha256(source_raw).hexdigest(),
              'source_asc_sha256': source['asc']['sha256'], 'template_sha256': template_sha,
              'runtime_file_sha256': runtime_hashes, 'bridge_module_used': a.baseline,
              'stability_check_scope': 'ROUNDED_EDITOR_SUMMARY_ONLY'}
    try:
        report['server'] = session.initialize()
        report['before'] = observe()
        start = call('wrp_export', {'action': 'export', 'file': str(native_path.resolve()), 'template': str(a.template.resolve())})
        if not start['started']:
            raise RuntimeError('native export did not start')
        for _ in range(60):
            z = call('wrp_export', {'action': 'status'})
            if not z['running'] and z['last'] and Path(z['last']['file']).resolve() == native_path.resolve():
                if not (z['last']['ok'] and z['last']['verified'] and not z['last']['error']):
                    raise RuntimeError(z['last'])
                texture_source = z['last'].get('texture_source', '')
                prefix = 'from template '
                if not texture_source.startswith(prefix) or Path(texture_source[len(prefix):]).resolve() != a.template.resolve():
                    raise ValueError('native export did not use the requested template')
                report['native_result'] = z
                break
            time.sleep(.25)
        else:
            raise RuntimeError('native export unsettled; inspect instead of retrying')
        report['after'] = observe()
        if report['after'] != report['before'] or a.source.read_bytes() != source_raw or digest(a.template) != template_sha or digest(source['asc']['path']) != source['asc']['sha256'] or any(digest(Path(p)) != h for p, h in runtime_hashes.items()):
            raise ValueError('observed editor summary or inputs drifted')
        raw = native_path.read_bytes()
        if a.baseline:
            # Same complete-grid baseline gate as the consumer, no lossy ASC roundtrip.
            spec2 = importlib.util.spec_from_file_location('bridge', bridge_path)
            bridge = importlib.util.module_from_spec(spec2)
            spec2.loader.exec_module(bridge)
            _, grid = bridge.asc_grid(Path(source['asc']['path']).read_bytes())
            _, native, _ = bridge.wrp_grid(raw, b'1WZD')
            if not np.array_equal(native, grid[::-1].astype('<f4')):
                raise ValueError('native baseline differs from full original')
        with a.output.open('xb') as f:
            f.write(raw)
        report['output_sha256'] = hashlib.sha256(raw).hexdigest()
        report['status'] = 'CAPTURE_COMPLETE'
    except Exception as exc:
        report['error'] = f'{type(exc).__name__}: {exc}'
        raise
    finally:
        session.close()
        with receipt_path.open('x', encoding='utf-8') as f:
            json.dump(report, f, indent=2)
            f.write('\n')
        print(json.dumps({k: report[k] for k in ('status', 'output_sha256', 'error') if k in report}))


if __name__ == '__main__':
    main()
