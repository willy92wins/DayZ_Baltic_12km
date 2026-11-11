"""Bound one diagnostic process; its exit is not a native acceptance verdict."""
from pathlib import Path
import hashlib
import importlib.util
import json
import sys

BASE = Path(r'E:\DayZ-Baltic-Build\baltic-resume-20261111')
HELPER = BASE/'direct-native-execution/execution-source/run_direct.py'


def main():
    data = HELPER.read_bytes()
    if hashlib.sha256(data).hexdigest() != '8dd8e9d5793ddc9209bd099634f7211d48fd937187b83c6848b12b6b8a86976c':
        raise ValueError('HELPER_PIN')
    spec = importlib.util.spec_from_file_location('frozen_supervisor', HELPER)
    core = importlib.util.module_from_spec(spec)
    exec(compile(data, str(HELPER), 'exec'), core.__dict__)
    root = Path(__file__).parent
    source = root/'probe_preconverted_control.py'
    pins = json.loads((root/'frozen-sha256.json').read_bytes())
    for name, sha in pins.items():
        if core.hashrow(root/name)['sha256'] != sha:
            raise ValueError('FROZEN_PIN')
    out = root/'run'
    out.mkdir(exist_ok=False)
    r = core.run([sys.executable, '-I', '-B', '-X', 'utf8', str(source)], str(root),
                 out/'diagnostic', 1250, 2684354560, BASE/'preconverted-control')
    report = BASE/'preconverted-control/report.json'
    v = json.loads(report.read_bytes()) if report.is_file() else {}
    result = {'status': v.get('status', 'INCONCLUSIVE_NO_REPORT'), 'native_acceptance': False,
              'receipt': r, 'report': core.hashrow(report) if report.is_file() else None}
    core.save(out/'result.json', result)
    print(json.dumps({'status': result['status'], 'native_acceptance': False,
                      'seconds': r['seconds'], 'owned_retired': r['owned_retired']}), flush=True)
    return 0 if r['rc'] == 0 and r['reason'] is None and r['owned_retired'] else 2


if __name__ == '__main__':
    raise SystemExit(main())
