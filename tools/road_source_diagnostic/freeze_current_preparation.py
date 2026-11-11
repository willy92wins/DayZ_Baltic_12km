import hashlib
import json
from pathlib import Path

WORK = Path(__file__).resolve().parents[2]
ROOT = Path(r'E:\DayZ-Baltic-Build\baltic-resume-20261111')


def main():
    source = WORK / 'tools/road_current_preparation'
    directory = ROOT / 'current-preparation'
    frozen = directory / 'execution-source'
    frozen.mkdir(exist_ok=False)
    names = ['prepare_current.py', 'consume_current.py', 'run_current.py',
             'test_current.py', 'contract.json', 'oracles.json', 'oracle-extension.json']
    pins = {}
    for name in names:
        raw = (source / name).read_bytes()
        (frozen / name).write_bytes(raw)
        digest = hashlib.sha256(raw).hexdigest()
        assert hashlib.sha256((frozen / name).read_bytes()).hexdigest() == digest
        pins[name] = digest
    (directory / 'frozen-sha256.json').write_text(json.dumps(pins, indent=2), encoding='utf-8')
    config = {'out': str(directory / 'run'), 'contract': str(frozen / 'contract.json'),
              'contract_sha256': pins['contract.json']}
    for role, name in [('producer', 'prepare_current.py'), ('consumer', 'consume_current.py')]:
        config[role] = {'path': str(frozen / name), 'bytes': (frozen / name).stat().st_size,
                        'sha256': pins[name]}
    (directory / 'config-final.json').write_text(json.dumps(config, indent=2), encoding='utf-8')
    for name in ('review.md', 'receipt.json', 'reception.md', 'suite-final.log'):
        (directory / name).write_bytes((WORK / 'reviews/baltic-current-preparation-20261111' / name).read_bytes())
    (directory / 'PLAN-final.md').write_bytes((WORK / 'plans/baltic-current-preparation-20261111.md').read_bytes())
    print(json.dumps({'contract_sha256': pins['contract.json'], 'frozen': str(frozen)}))


if __name__ == '__main__':
    main()
