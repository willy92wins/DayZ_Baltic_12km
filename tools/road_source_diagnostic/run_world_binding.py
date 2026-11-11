"""Outer deadline/retirement using the previously reviewed supervisor."""
from pathlib import Path
import hashlib
import importlib.util
import json
import sys

BASE = Path(r'E:/DayZ-Baltic-Build/baltic-resume-20261111')
HERE = Path(__file__).parent


def main(arm):
    if arm not in ('control', 'candidate'):
        raise ValueError('ARM')
    helper = BASE/'direct-native-execution/execution-source/run_direct.py'
    data = helper.read_bytes()
    if hashlib.sha256(data).hexdigest() != '8dd8e9d5793ddc9209bd099634f7211d48fd937187b83c6848b12b6b8a86976c':
        raise ValueError('HELPER_PIN')
    spec = importlib.util.spec_from_file_location('supervisor', helper)
    core = importlib.util.module_from_spec(spec)
    exec(compile(data, str(helper), 'exec'), core.__dict__)
    pins = json.loads((HERE/'frozen-sha256.json').read_bytes())
    required = {'debug_process.py', 'native_chain.py', 'probe_world_binding.py',
                'run_world_binding.py', 'native-pins.json'}
    if not required <= set(pins):
        raise ValueError('INCOMPLETE_FROZEN_MANIFEST')
    for name, sha in pins.items():
        if core.hashrow(HERE/name)['sha256'] != sha:
            raise ValueError('FROZEN_PIN')
    out = HERE/('run-'+arm)
    out.mkdir(exist_ok=False)
    rec = core.run([sys.executable, '-I', '-B', '-X', 'utf8', str(HERE/'probe_world_binding.py'), arm],
                   str(HERE), out/'diagnostic', 1250, 2684354560, BASE/('world-inheritance-'+arm))
    report = BASE/('world-inheritance-'+arm)/'report.json'
    value = json.loads(report.read_bytes()) if report.is_file() else {}
    result = {'status': value.get('status', 'INCONCLUSIVE_NO_REPORT'), 'terrain_acceptance': False,
              'supervisor': rec, 'report': core.hashrow(report) if report.is_file() else None}
    if rec['rc'] != 0 or rec['reason'] is not None or not rec['owned_retired']:
        result['status'] = 'INCONCLUSIVE'
    core.save(out/'result.json', result)
    print(json.dumps({'status': result['status'], 'seconds': rec['seconds'], 'owned_retired': rec['owned_retired']}), flush=True)
    return 0 if result['status'] == 'WORLD_BINDING_AND_NATIVE_CHAIN_VERIFIED' else 2


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1]))
