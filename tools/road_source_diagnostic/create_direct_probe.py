import ast
import hashlib
import json
from pathlib import Path

WORK=Path(__file__).resolve().parents[2]
ROOT=Path(r'E:\DayZ-Baltic-Build\baltic-resume-20261111')


def main():
    source=ROOT/'native-execution/execution-source'
    pins=json.loads((ROOT/'native-execution/frozen-sha256.json').read_bytes())
    target=WORK/'tools/road_direct_probe';target.mkdir(exist_ok=False)
    for old,new,omit in [('probe_native.py','probe_direct.py',{'main','mainrun'}),
                         ('observe_native.py','observe_direct.py',{'main','observe'})]:
        raw=(source/old).read_bytes();assert hashlib.sha256(raw).hexdigest()==pins[old]
        code=raw.decode('utf-8');nodes=[]
        for node in ast.parse(code).body:
            if isinstance(node,ast.If) or isinstance(node,ast.FunctionDef) and node.name in omit:continue
            nodes.append(ast.get_source_segment(code,node))
        (target/new).write_text('\n\n'.join(nodes)+'\n',encoding='utf-8')
    (target/'run_direct.py').write_bytes((source/'run_native.py').read_bytes())
    c=json.loads((source/'contract.json').read_bytes());c['schema']='road-direct-binarize.v1'
    c['root']=str(ROOT/'direct-native-probe')
    c['invocation_evidence']=[{'path':str(ROOT/'native-execution'/name),
        'sha256':hashlib.sha256((ROOT/'native-execution'/name).read_bytes()).hexdigest()}
        for name in ['addon-installed-il.txt','binarize-installed-il.txt']]
    (target/'contract.json').write_text(json.dumps(c,indent=2)+'\n',encoding='utf-8')
    destination=ROOT/'direct-native-execution';destination.mkdir(exist_ok=False)
    (destination/'PLAN.md').write_bytes((WORK/'plans/baltic-direct-binarize-20261111.md').read_bytes())
    (destination/'provenance.json').write_text(json.dumps(pins,indent=2),encoding='utf-8')
    print(str(target))


if __name__=='__main__':main()
