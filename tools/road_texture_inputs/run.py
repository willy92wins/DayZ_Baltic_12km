"""Bound the preparation/consumer processes using the reviewed supervisor."""
from pathlib import Path
import hashlib
import importlib.util
import json
import sys
import time


def main():
    contract = Path(sys.argv[1])
    raw = contract.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    if sha != sys.argv[2]:
        raise ValueError('CONTRACT_PIN')
    c = json.loads(raw)
    helper = c['driver_core']
    data = Path(helper['path']).read_bytes()
    if hashlib.sha256(data).hexdigest() != helper['sha256']:
        raise ValueError('DRIVER_PIN')
    spec = importlib.util.spec_from_file_location('supervisor', helper['path'])
    supervisor = importlib.util.module_from_spec(spec)
    exec(compile(data, helper['path'], 'exec'), supervisor.__dict__)
    for pin in c['scripts'] + c['tools']:
        if supervisor.hashrow(pin['path'])['sha256'] != pin['sha256']:
            raise ValueError('INPUT_PIN')
    out = Path(c['run_output'])
    out.mkdir(exist_ok=False)
    tick = time.monotonic()
    receipts = {}
    for role, seconds in [('prepare', 1540), ('consume', 330)]:
        path = contract.parent / (role+'.py')
        cmd = [sys.executable, '-I', '-B', '-X', 'utf8', str(path), '--contract', str(contract), '--sha', sha]
        r = supervisor.run(cmd, str(out), out/role, seconds, 2684354560, c['output'])
        receipts[role] = r
        if not (r['rc'] == 0 and r['reason'] is None and r['owned_retired']):
            break
    valid = len(receipts) == 2 and all(x['rc'] == 0 and x['reason'] is None and x['owned_retired'] for x in receipts.values())
    consumer = Path(c['output'])/'consumer.json'
    if valid:
        valid = json.loads(consumer.read_bytes())['status'] == 'PRECONVERTED_INPUTS_STRUCTURALLY_VERIFIED'
    result = {'status': 'PRECONVERTED_INPUTS_STRUCTURALLY_VERIFIED' if valid else 'INCOMPLETE',
              'seconds': time.monotonic()-tick, 'contract_sha256': sha, 'receipts': receipts,
              'consumer': supervisor.hashrow(consumer) if consumer.is_file() else None}
    supervisor.save(out/'result.json', result)
    print(json.dumps({k: v for k, v in result.items() if k != 'receipts'}), flush=True)
    return 0 if valid else 2


if __name__ == '__main__':
    raise SystemExit(main())
