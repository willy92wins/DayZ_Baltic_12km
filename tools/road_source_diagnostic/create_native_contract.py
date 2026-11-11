"""Bind a new native probe to the independently verified preparation."""
import ast
import copy
import hashlib
import json
from pathlib import Path

WORK = Path(__file__).resolve().parents[2]
ROOT = Path(r'E:\DayZ-Baltic-Build\baltic-resume-20261111')
OLD = Path(r'E:\DayZ-Baltic-Build\shape-repair-20261025\road-c1c1-local-author-20261101')


def record(path):
    data = path.read_bytes()
    return {'path': str(path), 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}


def main():
    dst = WORK / 'tools/road_native_probe'
    directory = ROOT / 'native-execution'
    directory.mkdir(exist_ok=False)
    prep_path = ROOT / 'current-preparation/execution-source/contract.json'
    prep = json.loads(prep_path.read_bytes())
    verdict_path = ROOT / 'current-preparation/run/consumer.json'
    verdict = json.loads(verdict_path.read_bytes())
    assert verdict['status'] == 'VERIFIED_PREPARED_PAIR_BYTES_ONLY'
    assert verdict['contract_sha256'] == record(prep_path)['sha256']
    c = json.loads((OLD / 'contract.json').read_bytes())
    c['schema'] = 'road-current-native-probe.v1'
    c['root'] = str(ROOT / 'native-probe')
    c['prepared_root'] = prep['root']
    c['prepared_contract'] = record(prep_path)
    c['prepared_verdict'] = record(verdict_path)
    c['prepared_receipt'] = record(ROOT / 'current-preparation/run/result.json')
    for key in ['source_stage', 'c1b', 'c1b_consumer', 'tools', 'tool_files', 'canonical_preflight']:
        c[key] = copy.deepcopy(prep[key])
    for key, name in [('include', 'include.lst'), ('exclude', 'exclude.lst'),
                      ('preflight', 'preflight-local.py')]:
        row = record(Path(prep['root']) / 'fixed' / name)
        assert (row['bytes'], row['sha256']) == (c[key]['bytes'], c[key]['sha256'])
        c[key] = row
    c['caps'].pop('copy_seconds')
    c['caps'].update(input_validation_seconds=180, producer_seconds=900,
                     observe_seconds=180, total_seconds=1080)
    with (dst / 'contract.json').open('x', encoding='utf-8') as stream:
        stream.write(json.dumps(c, indent=2) + '\n')
    for name, pin in [('preflight-original.py', '9f8786a5f37b6b2abbd206bce51d4cad44d58536e766b97fd93bae692804c9a7'),
                      ('preflight-local.py', '812e68aa2744428b3fce1b8016b552252e13244fa37eec7084e42763ab446646')]:
        data = (OLD / name).read_bytes()
        assert hashlib.sha256(data).hexdigest() == pin
        with (dst / name).open('xb') as stream:
            stream.write(data)
    # Retain the already reviewed supervisor helpers, with no historical main.
    previous = ROOT / 'current-preparation/execution-source/run_current.py'
    code = previous.read_text(encoding='utf-8')
    pins = json.loads((ROOT / 'current-preparation/frozen-sha256.json').read_bytes())
    assert record(previous)['sha256'] == pins['run_current.py']
    nodes = []
    for node in ast.parse(code).body:
        if isinstance(node, ast.If) or isinstance(node, ast.FunctionDef) and node.name == 'main':
            continue
        nodes.append(ast.get_source_segment(code, node))
    with (dst / 'run_native.py').open('x', encoding='utf-8') as stream:
        stream.write('\n\n'.join(nodes) + '\n')
    (directory / 'PLAN.md').write_bytes((WORK / 'plans/baltic-native-probe-20261111.md').read_bytes())
    (directory / 'provenance.json').write_text(json.dumps({'supervisor_source': record(previous),
        'prior_contract': record(OLD / 'contract.json'), 'prepared_contract': c['prepared_contract'],
        'native_contract': record(dst / 'contract.json')}, indent=2), encoding='utf-8')
    print(json.dumps({'native_contract': record(dst / 'contract.json')}))


if __name__ == '__main__':
    main()
