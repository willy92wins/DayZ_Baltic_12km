from pathlib import Path
import hashlib,sys,json,os,re
D=Path(os.environ['UNION_T'])
O=Path(os.environ['BALTIC_OUT'])/'outputs'
R=Path(os.environ['RECORRIDO'])
V=Path('X:/BALTIC_WORKSPACE/ObsidianVault/AI')
S=V/'30_Sessions/2026-12-16-baltic-recorrido.md'
read=lambda f:json.loads(f.read_bytes())
def sha(f):
 with f.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def imp(p):
 files=0
 for u in re.findall(r'\]\(<?([^)>]+)>?\)',p.read_text('utf-8-sig')):
  f=p.parent/u.split('#')[0]
  assert f.exists(),(str(p),str(f))
  files+=1
 return files
if __name__=='__main__':
 pkg=read(O/'Baltic-Recorrido.json')
 vis=read(O/'Baltic-Recorrido-Visitas.json')
 assert vis['mapa']==pkg['mapa']
 if vis['fotos_del_zip']:
  assert pkg['mapa']==vis['sesiones'][-1]['paquete']
 else:
  assert all(t['paquete']!=pkg['mapa']for t in vis['sesiones'])
  assert vis['visita_sin_fotos']['estado']=='INCONCLUSIVE' and vis['visita_sin_fotos']['mapa']==pkg['mapa']
 assert sha(O/'Baltic-Recorrido.zip')==pkg['mapa']
 for v in vis['sesiones']:
  k=R/('visita'+v['visita'])
  assert v['cierre']=='CLEAN_TERMINAL'
  assert sha(k/'recibos'/(v['tarea'][:12]+'.json'))==v['recibo']
  assert sha(k/('mini-'+v['tarea'][:12]+'.json'))==v['tarea']
 assert sha(R/'edicion/Recorrido-F.zip')==read(R/'edicion/Recorrido-F.json')['sha256']
 assert sha(R/'edicion/alturas-y-plantas-Y.npz')==pkg['terreno']['edicion']
 for p in (O/'Baltic-Recorrido.md',R/'README.md',S):print(p.name,imp(p))
 for f in (R.parents[1]/'HANDOFF.md',R.parents[1]/'ACTIVE-WORK.md',V/'10_Projects/_estado-proyectos.md'):
  s=f.read_text('utf-8-sig')
  assert s.count('<!-- BALTIC-RECORRIDO16-START -->')==s.count('<!-- BALTIC-RECORRIDO16-END -->')==1
  assert s.index('<!-- BALTIC-RECORRIDO16-START -->')<s.index('<!-- BALTIC-NATURAL15-START -->')
  print(f.name,'actualizado')
 print(pkg['mapa'],[(v['visita'],len(v['sitios']),v['gracia'])for v in vis['sesiones']])
