from cerrar import *
from collections import Counter
import re
r={}
for v in ['obra01','obra03']:
 root=P/v
 cfg=prj=P/'terreno'/world/'config.cpp'
 assert sha(cfg)==read(root/'inputs.json')['project']
 text=cfg.read_text('utf-8',errors='replace').splitlines()
 cfg0=[(i,x.strip())for i,x in enumerate(text,1) if ('class BalticTrial:'in x or 'baltic_trial.wrp'in x)]
 count=Counter()
 patterns=[b"No entry '/CfgWorlds.baltic_trial'",b"No entry '.soundMapAttenCoef'",b"Unknown object class 'pond'",b"PerfWarning"]
 ids=[Path(d['name']).name.encode('ascii') for d in read(P/'cauces/models.json')]
 regs=re.compile(b'|'.join(re.escape(s) for s in patterns))
 names=re.compile(b'|'.join(re.escape(s)for s in ids))
 relevant=[]
 with (root/'native/native.log').open('rb') as f:
  for line in f:
   if not (b'No entry' in line or b"Unknown object" in line or b'PerfWarning'in line):continue
   m=regs.search(line)
   if m:
    count[m.group().decode('ascii')]+=1
    if names.search(line):relevant.append(line.decode('utf-8',errors='replace').strip())
 r[v]=dict(avisos=count,locales=relevant,config=sha(cfg),clase=cfg0)
 print(v,dict(count),len(relevant))
save(P/'avisos.json',r)
copy(P/'avisos.json',e/'mundo/avisos.json')
copy(P/'avisos.py',source/'avisos.py')
