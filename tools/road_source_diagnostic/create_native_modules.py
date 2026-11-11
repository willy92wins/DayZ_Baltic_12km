"""Extract reviewed native helpers and the independent observer into a new unit."""
import ast
import hashlib
import json
from pathlib import Path

WORK = Path(__file__).resolve().parents[2]
ROOT = Path(r'E:\DayZ-Baltic-Build\baltic-resume-20261111')
OLD = Path(r'E:\DayZ-Baltic-Build\shape-repair-20261025\road-c1c1-local-author-20261101')


def main():
    result = json.loads((ROOT / 'current-preparation/run/consumer.json').read_bytes())
    assert result['status'] == 'VERIFIED_PREPARED_PAIR_BYTES_ONLY'
    prior = json.loads((ROOT / 'backup/contract.json').read_bytes())
    pins = {Path(row['path']).name: row['sha256'] for row in prior['evidence']}
    target = WORK / 'tools/road_native_probe'
    target.mkdir(exist_ok=False)
    backup = ROOT / 'native-probe-backup'
    backup.mkdir(exist_ok=False)
    names = ['probe_road_compile_c1c1.py', 'observe_road_compile_c1c1.py']
    for name in names:
        raw = (OLD / name).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == pins[name]
        (backup / name).write_bytes(raw)
    code = (backup / names[0]).read_text(encoding='utf-8')
    tree = ast.parse(code)
    slices = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name in ('mainrun', 'main'):
            continue
        if isinstance(node, ast.If):
            continue
        slices.append(ast.get_source_segment(code, node))
    core = '\n\n'.join(slices) + '\n'
    core = core.replace("project=root/'work'/arm/'root'", "project=Path(c['prepared_root'])/'work'/arm/'root'")
    core = core.replace("root/'fixed/include.lst'", "Path(c['prepared_root'])/'fixed/include.lst'")
    core = core.replace("root/'fixed/exclude.lst'", "Path(c['prepared_root'])/'fixed/exclude.lst'")
    (target / 'native_core.py').write_text(core, encoding='utf-8')
    observer = (backup / names[1]).read_text(encoding='utf-8')
    observer = observer.replace("project=root/'work'/arm/'root'", "project=Path(c['prepared_root'])/'work'/arm/'root'")
    observer = observer.replace("root/'fixed/include.lst'", "Path(c['prepared_root'])/'fixed/include.lst'")
    observer = observer.replace("root/'fixed/exclude.lst'", "Path(c['prepared_root'])/'fixed/exclude.lst'")
    observer = observer.replace("('WORK',root/'work')", "('WORK',Path(c['prepared_root'])/'work')")
    observer = observer.replace("'-I','-X','utf8'", "'-I','-B','-X','utf8'")
    observer = observer.replace("'copy_seconds'", "'input_validation_seconds'").replace("r['seconds']<=930", "r['seconds']<=900")
    observer = observer.replace('start+120', 'start+180')
    anchor = "findings=[];arms={};input_rows=[];canonical(c);"
    binding = "findings=[];arms={};input_rows=[];prepared=readjson(c['prepared_contract']['path'],c['prepared_contract']['sha256']);verified=readjson(c['prepared_verdict']['path'],c['prepared_verdict']['sha256']);require(verified['status']=='VERIFIED_PREPARED_PAIR_BYTES_ONLY' and verified['contract_sha256']==c['prepared_contract']['sha256'] and prepared['root']==c['prepared_root'],'PREPARATION_BINDING');canonical(c);"
    assert anchor in observer
    observer = observer.replace(anchor, binding, 1)
    (target / 'observe_native.py').write_text(observer, encoding='utf-8')
    for name in ['oracle.json', 'oracle-c1c1.json', 'logger-fixture.xml']:
        (target / name).write_bytes((OLD / name).read_bytes())
    # Tests of native gates/receipts, retained with their literal external oracles.
    tests = (OLD / 'test_probe_road_compile_c1c1.py').read_text(encoding='utf-8')
    tests = tests.replace("A=mod('probe_road_compile_c1c1');V=mod('observe_road_compile_c1c1')",
                          "A=mod('probe_native');V=mod('observe_native')")
    tests = tests.replace("'root':str(self.r),'tool_root'", "'root':str(self.r),'prepared_root':str(self.r),'tool_root'")
    tests = tests.replace("'-I','-X','utf8'", "'-I','-B','-X','utf8'")
    tests = tests.replace("'copy_seconds'", "'input_validation_seconds'")
    (target / 'test_native.py').write_text(tests, encoding='utf-8')
    print(json.dumps({'module_directory': str(target), 'source_pins': {n: pins[n] for n in names}}))


if __name__ == '__main__':
    main()
