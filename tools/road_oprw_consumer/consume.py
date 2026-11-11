"""Read-only, externally pinned acceptance of the compiled Baltic pilot data."""
from pathlib import Path
import hashlib
import json
import os
import sys
import time
import types


def require(value, reason):
    if not value:
        raise ValueError(reason)


def read_pin(record, deadline, cap=67108864):
    path = Path(record['path'])
    for part in (path, *path.parents):
        require(not part.is_symlink() and not getattr(part.lstat(), 'st_file_attributes', 0) & 1024, 'REPARSE')
    ident = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns)
    before = ident(path.stat())
    require(0 <= record['bytes'] <= cap and before[2] == record['bytes'], 'PIN_SIZE')
    with path.open('rb') as stream:
        require(ident(os.fstat(stream.fileno())) == before, 'IDENTITY')
        data = stream.read(cap+1)
        require(ident(os.fstat(stream.fileno())) == before, 'IDENTITY')
    require(ident(path.stat()) == before and time.monotonic() < deadline, 'IDENTITY_OR_DEADLINE')
    require(len(data) == record['bytes'] and hashlib.sha256(data).hexdigest() == record['sha256'], 'PIN')
    return data


def load_reader(code):
    modules = {}
    for name in ('lzo_prefix', 'reader'):
        path = Path(__file__).with_name(name+'.py').resolve()
        module = types.ModuleType(name)
        module.__file__ = str(path)
        if name == 'reader':
            module.lzo = modules['lzo_prefix']
        exec(compile(code[path], str(path), 'exec'), module.__dict__)
        modules[name] = module
    return modules['reader']


def consume(contract, output, contract_sha256):
    start = time.monotonic()
    deadline = start+60
    require(contract['schema'] == 'baltic-oprw32-pilot-v1', 'CONTRACT_SCHEMA')
    require(not output.exists(), 'CONSUMED')
    expected_code = {Path(__file__).with_name(n).resolve() for n in ('consume.py', 'reader.py', 'lzo_prefix.py')}
    require(len(contract['code']) == 3 and {Path(r['path']).resolve() for r in contract['code']} == expected_code, 'CODE_SET')
    code = {Path(record['path']).resolve(): read_pin(record, deadline, 1048576)
            for record in contract['code']}
    require(contract['source_manifest']['sha256'] == 'b7d335883f33629f8e9fc1f1b98018dadb2cb95541a33a643f6805a3bcb3d1c6', 'C1B_AUTHORITY')
    source_manifest = json.loads(read_pin(contract['source_manifest'], deadline, 8388608))
    pair = json.loads(read_pin(contract['pair'], deadline, 1048576))
    require(pair['status'] == 'NATIVE_PAIR_VERIFIED_SEMANTIC_CONSUMER_PENDING', 'NATIVE_PAIR')
    native_pins = {row['path']: (row['bytes'], row['sha256']) for row in pair['artifacts']}
    for row in pair['evidence']:
        read_pin(row, deadline, 33554432)
    reader = load_reader(code)
    require([x['arm'] for x in contract['arms']] == ['control', 'candidate'], 'ARMS')
    require([x['ids'] for x in contract['arms']] == [[], [19394564, 19394565, 19394566]], 'PILOT_IDS')
    results = []
    for arm in contract['arms']:
        source_rows = [row for row in source_manifest['files'] if row['scope'] == arm['arm'] and
                       row['dest'] == 'dayz_baltic_12km_dev/tb/narva_trial/baltic_trial.wrp']
        require(len(source_rows) == 1, 'SOURCE_MANIFEST_ROW')
        source_row = source_rows[0]
        require((arm['source']['bytes'], arm['source']['sha256']) == (source_row['bytes'], source_row['sha256']) and
                Path(arm['source']['path']) == Path(source_manifest['output'])/arm['arm']/'root'/source_row['dest'], 'SOURCE_PROVENANCE')
        require(native_pins.get(arm['compiled']['path']) == (arm['compiled']['bytes'], arm['compiled']['sha256']), 'COMPILED_PROVENANCE')
        source = read_pin(arm['source'], deadline)
        native = read_pin(arm['compiled'], deadline)
        a, b = reader.source(source, deadline), reader.compiled(native, deadline)
        require(tuple(a['dims']) == tuple(contract['dims']), 'CONTRACT_GRID')
        result = reader.compare(a, b, arm['ids'])
        results.append({'arm': arm['arm'], 'source': arm['source'], 'compiled': arm['compiled'], **result})
    for record in [contract['pair'], contract['source_manifest'], *pair['evidence'], *contract['code'],
                   *(row for arm in contract['arms'] for row in (arm['source'], arm['compiled']))]:
        read_pin(record, deadline)
    require(results[0]['height_sha256'] == results[1]['height_sha256'], 'PAIR_HEIGHTS')
    require(time.monotonic() < deadline, 'DEADLINE')
    final = {'status': 'COMPILED_PILOT_DATA_VERIFIED', 'terrain_acceptance': False,
             'contract_sha256': contract_sha256,
             'runtime_pivot_acceptance': False, 'roadnet_geometry_acceptance': False,
             'visual_acceptance': False, 'results': results, 'seconds': time.monotonic()-start,
             'limits': ['ENFI payload semantics not assessed', 'packed Roadnet IDs retained opaque',
                        'offset trees range checked, spatial interpretation not assessed',
                        'resource names compared case-insensitively with normalized slash separators',
                        'geography and sound trees traversed structurally only',
                        'mountains checked for finite values only',
                        'map-info bounds checked finite, not compared with transformed model bounds',
                        'Roadnet points, types and cell assignment not geometrically accepted',
                        'persistent and subdiv bytes hashed, semantics not assessed',
                        'engine pivots, collisions and gameplay require next gates']}
    output.mkdir(exist_ok=False)
    (output/'result.json').write_text(json.dumps(final, indent=2), encoding='utf-8')
    return final


if __name__ == '__main__':
    path = Path(sys.argv[1])
    record = {'path': str(path), 'bytes': path.stat().st_size, 'sha256': sys.argv[2]}
    c = json.loads(read_pin(record, time.monotonic()+10, 1048576))
    result = consume(c, Path(sys.argv[3]), record['sha256'])
    print(json.dumps({'status': result['status'], 'seconds': result['seconds']}), flush=True)
