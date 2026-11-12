from pathlib import Path
import sys,uuid,shutil
WORK=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(WORK/'tools/cap_surface_correction'))
from core import *
import native
UNIT=BASE/'q11-native-slopes-20261112'
OUT=UNIT/'native-r2'
MISSION=native.DAYZ.parent/'DayZServer/mpmissions/BalticQ11SlopesR220261112.BalticTrial'
need(not MISSION.exists(),'EXISTS')
c=read(UNIT/'native-r1/contract.json')
nonce=str(uuid.uuid4());inp=read(UNIT/'native-r1/q11-input.json');inp['m_Nonce']=nonce
dump(OUT/'q11-input.json',inp)
c.update(nonce=nonce,mission=str(MISSION),inputs=[pin(WORK/'tools/q11_native_slopes/init.c'),pin(Path(__file__)),pin(OUT/'q11-input.json'),pin(UNIT/'discovery.json'),pin(OUT/'pre-change.zip')])
dump(OUT/'contract.json',c)
MISSION.mkdir();deployed=[]
for row in c['packages']:
    dst=native.MOD/'Addons'/Path(row['path']).name
    need(sha(dst)==row['sha256'],'PACKAGE');deployed.append(pin(dst))
for src,name in [(WORK/'tools/q11_native_slopes/init.c','init.c'),(OUT/'q11-input.json','q11-input.json')]:
    dst=MISSION/name
    with src.open('rb') as f,dst.open('xb') as g:shutil.copyfileobj(f,g)
    need(sha(src)==sha(dst),'COPY');deployed.append(pin(dst))
for row in c['inputs']+c['runtime']:native.check(row)
dump(OUT/'deployment.json',{'contract':pin(OUT/'contract.json'),'deployed':deployed})
print(json.dumps({'status':'PREPARED_NOT_RUN','nonce':nonce,'mission':str(MISSION)}),flush=True)
