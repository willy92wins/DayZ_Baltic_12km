"""Backup the sole changed deployed mission file; preserve the initial contract."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
from consume import verify_contract
HERE=Path(__file__).resolve().parent
dep=read(ROOT/'deployment.json');c=read(check(dep['contract']))
for row in dep['deployed']+[dep['bridge']]+c['inputs']:check(row)
backup=ROOT/'integration-backup';backup.mkdir(exist_ok=False)
old=MISSION/'init.c';before=pin(old)
for p in (old,Path(dep['contract']['path']),ROOT/'deployment.json'):
    with (backup/p.name).open('xb') as f:f.write(p.read_bytes())
    need(sha(backup/p.name)==sha(p),'BACKUP')
dump(backup/'manifest.json',{'files':[pin(backup/p.name) for p in (old,Path(dep['contract']['path']),ROOT/'deployment.json')]})
need(pin(old)==before,'PRE_WRITE_CHANGED')
source=HERE/'init.c';old.write_bytes(source.read_bytes());need(sha(old)==sha(source),'UPDATED_INIT')
c['init_sha256']=sha(source);new_contract=ROOT/'prepared/contract-r3.json';dump(new_contract,c)
verify_contract(c,read(MISSION/'bridge-input.json'))
dep['contract']=pin(new_contract);dep['deployed']=[pin(Path(p['path'])) for p in dep['deployed']]
dump(ROOT/'deployment-r3.json',dep)
print(json.dumps({'status':'INTEGRATED_AND_SOURCE_REBOUND','backup':str(backup),'init':pin(old),'contract':dep['contract']}))
