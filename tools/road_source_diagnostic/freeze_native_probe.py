"""Freeze the reviewed one-shot native execution without launching it."""
import hashlib
import json
from pathlib import Path

WORK = Path(__file__).resolve().parents[2]
ROOT = Path(r'E:\DayZ-Baltic-Build\baltic-resume-20261111')


def main():
    directory = ROOT / 'native-execution'
    source = WORK / 'tools/road_native_probe'
    review = WORK / 'reviews/baltic-native-probe-20261111'
    receipt = json.loads((review / 'receipt.json').read_bytes())
    assert receipt['exit_code'] == 0 and not receipt['is_error']
    assert not receipt['source_changes'] and not receipt['permission_denials']
    assert (review / 'reception.md').is_file()
    frozen = directory / 'execution-source'
    frozen.mkdir(exist_ok=False)
    names = ['probe_native.py', 'observe_native.py', 'run_native.py', 'test_native.py',
             'contract.json', 'oracle.json', 'oracle-c1c1.json', 'logger-fixture.xml',
             'preflight-original.py', 'preflight-local.py']
    pins = {}
    for name in names:
        data = (source / name).read_bytes()
        (frozen / name).write_bytes(data)
        pins[name] = hashlib.sha256(data).hexdigest()
        assert hashlib.sha256((frozen / name).read_bytes()).hexdigest() == pins[name]
    (directory / 'frozen-sha256.json').write_text(json.dumps(pins, indent=2), encoding='utf-8')
    cfg = {'out': str(directory / 'run'), 'contract': str(frozen / 'contract.json'),
           'contract_sha256': pins['contract.json']}
    for role, name in [('producer', 'probe_native.py'), ('consumer', 'observe_native.py')]:
        cfg[role] = {'path': str(frozen / name), 'bytes': (frozen / name).stat().st_size,
                     'sha256': pins[name]}
    (directory / 'config-final.json').write_text(json.dumps(cfg, indent=2), encoding='utf-8')
    for name in ['review.md', 'receipt.json', 'reception.md']:
        (directory / name).write_bytes((review / name).read_bytes())
    (directory / 'PLAN-final.md').write_bytes((WORK / 'plans/baltic-native-probe-20261111.md').read_bytes())
    print(json.dumps({'frozen': str(frozen), 'contract_sha256': pins['contract.json']}))


if __name__ == '__main__':
    main()
