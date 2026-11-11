"""Single-use reader execution under the previously exercised outer supervisor."""
from pathlib import Path
import hashlib
import importlib.util
import json
import sys

BASE = Path(r'E:/DayZ-Baltic-Build/baltic-resume-20261111')
HERE = Path(__file__).parent


def main():
    helper = BASE/'direct-native-execution/execution-source/run_direct.py'
    raw = helper.read_bytes()
    if hashlib.sha256(raw).hexdigest() != '8dd8e9d5793ddc9209bd099634f7211d48fd937187b83c6848b12b6b8a86976c':
        raise ValueError('SUPERVISOR_PIN')
    spec = importlib.util.spec_from_file_location('outer', helper)
    core = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(helper), 'exec'), core.__dict__)
    pins = json.loads((HERE/'frozen-sha256.json').read_bytes())
    if not {'reader.py','lzo_prefix.py','consume.py','run.py','contract.json'} <= set(pins):
        raise ValueError('FROZEN_SET')
    for name, sha in pins.items():
        if core.hashrow(HERE/name)['sha256'] != sha:
            raise ValueError('FROZEN_PIN')
    root = HERE.parent
    output = root/'consumed'
    if output.exists():
        raise ValueError('CONSUMED')
    rec = core.run([sys.executable,'-I','-B','-X','utf8',str(HERE/'consume.py'),
                    str(HERE/'contract.json'),pins['contract.json'],str(output)],
                   str(HERE),root/'run',90,2147483648,output)
    path = output/'result.json'
    result = json.loads(path.read_bytes()) if path.is_file() else {}
    status = result.get('status','INCONCLUSIVE_NO_CONSUMER')
    if rec['rc'] != 0 or rec['reason'] is not None or not rec['owned_retired'] or result.get('contract_sha256') != pins['contract.json']:
        status = 'INCONCLUSIVE'
    final = {'status':status,'supervisor':rec,'contract_sha256':pins['contract.json'],
             'consumer':{'path':str(path),**core.hashrow(path)} if path.is_file() else None}
    core.save(root/'result.json',final)
    print(json.dumps({'status':status,'seconds':rec['seconds'],'owned_retired':rec['owned_retired']}),flush=True)
    return 0 if status=='COMPILED_PILOT_DATA_VERIFIED' else 2


if __name__=='__main__':raise SystemExit(main())
