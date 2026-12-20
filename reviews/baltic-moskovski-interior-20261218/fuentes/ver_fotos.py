"""Trae solo las fotos que el controlador ya ha cerrado y firmado."""
from pathlib import Path
import sys,json,re
stage=sys.argv[1]
assert re.fullmatch('visita[0-9][0-9]',stage)
p=Path('E:/codex-tmp/baltic-moskovski-1812/taller')/stage/'banco'
sys.path.insert(0,str(p))
import enlace as e
mini,j,pin,script,code,rel=e.job('views')
q=e.ps(f"""$file=Join-Path $base '{rel}/frames.jsonl'
if(Test-Path -LiteralPath $file){{Get-Content -LiteralPath $file -Encoding utf8}}""")
for row in q.splitlines():
 a=json.loads(row)
 if not re.fullmatch('V[0-9][0-9]',a['site'])or not re.fullmatch(r'capture_\d{8}_\d{6}_\d{3}\.jpg',a['source']):raise ValueError('nombre')
 src=e.fetch(rel+'/images/'+a['source'],a['sha'])
 print(a['site'],a['stable_candidate'],a['source'],flush=True)
