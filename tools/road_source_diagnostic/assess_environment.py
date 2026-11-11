"""Read current contract anchors; report drift without repinning legacy data."""
import hashlib
import importlib.util
import json
from pathlib import Path
import time

HERE = Path(__file__).resolve().parent
ROOT = Path(r'E:\DayZ-Baltic-Build\baltic-resume-20261111')
spec = importlib.util.spec_from_file_location('reader', HERE / 'source_reader.py')
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)


def main():
    out = ROOT / 'environment-drift'
    out.mkdir(exist_ok=False)
    contract = ROOT / 'backup/contract.json'
    original = contract.read_bytes()
    assert hashlib.sha256(original).hexdigest() == '5ced8364a0a844bfb1baa27d8fb6e98278360be144751720db5fdbd97f5d4636'
    c = json.loads(original)
    until = time.monotonic() + 60
    rows = []
    r.canonical(c, until)
    entries = [c['c1b'], c['c1b_consumer'], *c['tool_files'], *c['tools'].values(),
               c['include'], c['exclude'], c['preflight'], c['preflight_original'],
               c['os_helper'], *c['evidence']]
    for old in entries:
        got = r.read_hash(old['path'], 67108864, until)
        rows.append({'path': old['path'], 'expected': old, 'observed': got,
                     'content_match': (old['bytes'], old['sha256']) == (got['bytes'], got['sha256']),
                     'identity_match': 'identity' not in old or old['identity'] == got['identity']})
    result = {'status': 'ANCHORS_OBSERVED_NO_REPIN', 'rows': rows,
              'changed_content': [x['path'] for x in rows if not x['content_match']],
              'changed_identity': [x['path'] for x in rows if not x['identity_match']],
              'legacy_contract_unchanged': hashlib.sha256(contract.read_bytes()).hexdigest() == hashlib.sha256(original).hexdigest(),
              'source_trees_read': False, 'native_launch': False}
    (out / 'result.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps({k: v for k, v in result.items() if k != 'rows'}), flush=True)


if __name__ == '__main__':
    main()
