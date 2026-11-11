"""Freeze and bound the read-only continuation; never invokes Binarize."""
from pathlib import Path
import hashlib
import importlib.util
import json
import sys

BASE=Path(r'E:/DayZ-Baltic-Build/baltic-resume-20261111')
HERE=Path(__file__).parent


def main():
    helper=BASE/'direct-native-execution/execution-source/run_direct.py'
    data=helper.read_bytes()
    if hashlib.sha256(data).hexdigest()!='8dd8e9d5793ddc9209bd099634f7211d48fd937187b83c6848b12b6b8a86976c':
        raise ValueError('HELPER_PIN')
    spec=importlib.util.spec_from_file_location('outer',helper)
    core=importlib.util.module_from_spec(spec);exec(compile(data,str(helper),'exec'),core.__dict__)
    root=BASE/'world-inheritance-consumption-r2'
    frozen=root/'execution-source';frozen.mkdir(parents=True,exist_ok=False)
    for name in ('consume_saved_control.py','native_chain.py'):
        source=HERE/name
        with (frozen/name).open('xb') as f:f.write(source.read_bytes())
        if core.hashrow(source)['sha256']!=core.hashrow(frozen/name)['sha256']:raise ValueError('COPY_PIN')
    control=BASE/'world-inheritance-control'
    execution=BASE/'world-inheritance-execution/execution-source'
    paths={'report':control/'report.json','trace':control/'process/control/completion.json',
           'manifest':control/'input-manifest.json','outer':execution/'run-control/result.json',
           'execution_pins':execution/'frozen-sha256.json','reader':frozen/'consume_saved_control.py'}
    contract={'inputs':{k:{'path':str(p),**core.hashrow(p)} for k,p in paths.items()},
              'chain_sha256':core.hashrow(frozen/'native_chain.py')['sha256']}
    core.save(frozen/'contract.json',contract)
    pin=core.hashrow(frozen/'contract.json')['sha256']
    rec=core.run([sys.executable,'-I','-B','-X','utf8',str(frozen/'consume_saved_control.py'),
                  str(frozen/'contract.json'),pin],str(frozen),root/'run',240,2147483648,
                 BASE/'world-inheritance-control-consumed')
    resultpath=BASE/'world-inheritance-control-consumed/result.json'
    result=json.loads(resultpath.read_bytes()) if resultpath.is_file() else {}
    status=result.get('status','INCONCLUSIVE_NO_CONSUMER')
    if rec['rc']!=0 or rec['reason'] is not None or not rec['owned_retired']:status='INCONCLUSIVE'
    final={'status':status,'supervisor':rec,'consumer':{'path':str(resultpath),**core.hashrow(resultpath)} if resultpath.is_file() else None,
           'contract_sha256':pin}
    core.save(root/'result.json',final)
    print(json.dumps({'status':status,'seconds':rec['seconds'],'owned_retired':rec['owned_retired']}),flush=True)
    return 0 if status=='SAVED_CONTROL_OUTPUTS_VERIFIED' else 2


if __name__=='__main__':raise SystemExit(main())
