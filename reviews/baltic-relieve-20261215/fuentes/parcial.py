from mapa import *
import sys
box=D/'visitaP'
sys.path.insert(0,str(box))
import enlace as e
base='short-views-c88eebedd4aa'
plan=read(box/'mini-c88eebedd4aa.json')
with zipfile.ZipFile(box/('items-'+plan['files_pin'][:12]+'.zip'))as z:
 init=z.read('init.c').decode()
 lines=init.splitlines();j=next(j for j,k in enumerate(lines) if 'OCCUPANCY'in k)
 print(*lines[j-4:j+2],sep='\n')
files=json.loads(e.ps("""$p=Join-Path $base 'short-views-c88eebedd4aa'
@(Get-ChildItem -LiteralPath $p -File -Recurse|ForEach-Object {[pscustomobject]@{key=$_.FullName.Substring($p.Length+1).Replace('\\','/');pin=(Get-FileHash -LiteralPath $_.FullName).Hash.ToLowerInvariant()}})|ConvertTo-Json -Compress"""))
out={}
for f in files:
 name=f['key'];h=f['pin']
 if name in ['close.json','run.json','frames.jsonl','installed.json','events.jsonl',plan['mission']['log']] or name.startswith('images/capture_'):
  p=e.fetch(base+'/'+name,h);out[name]=h
print('archivos',len(out))
save(box/base/'huellas_parciales.json',out)
print([r['source']for r in map(json.loads,(box/base/'frames.jsonl').read_bytes().splitlines()) if not r['stable_candidate']])
