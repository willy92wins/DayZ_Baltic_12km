from conservar import *
import re
def verify(letter,final=False):
 q=read(O/'Baltic-Vruda.json')
 d=read(O/'Baltic-Vruda-Visitas.json')
 photos=O/'Baltic-Vruda-Fotos'
 ix=read(photos/'indice.json')
 name=q['fichero'];f=O/name
 assert f.stat().st_size==q['bytes'] and sha(f)==d['paquete']==ix['package']==q['mapa']
 assert sha(O/'Baltic-Vruda-Visitas.json')==q['visitas']
 assert d['visitas'][-1]['addons']==q['archivos']
 assert q['mundo']==read(O/'Baltic-Recorrido.json')['mundo']
 assert q['malla']==read(O/'Baltic-Recorrido.json')['malla']
 with zipfile.ZipFile(f)as z:
  assert len(z.infolist())==3
  assert q['ajuste_seco']==read(R/'evidencia'/letter/'salida.json')
  assert (q['fotos_nuevas'],q['lugares_visitados'],q['historial'])==(11,10,261)
  for n,t in q['archivos'].items():
   with z.open('@BalticPondShore/Addons/'+n)as s:assert hashlib.file_digest(s,'sha256').hexdigest()==t
 for h in d['visitas']:
  j=h['mini'][:12];k=R/('visita'+h['visita'])
  a=libro.sample(k,j)
  folder=k/('short-views-'+j)
  install=read(folder/'installed.json')
  ver=read(folder/'checked.json')
  trace=read(folder/'run.json')
  assert ver['completed']and ver['run']==h['run']==trace['run_id']
  assert install==ver['before']and install['addons']==h['addons'] and install['job']==h['mini']
  assert ver['after']['addons']==install['addons'] and ver['after']['files']==install['files']
  assert ver['after']['controller']==install['controller'] and ver['after']['bridge']==install['bridge']
  assert trace['before']==trace['after']and {t['role'] for t in trace['after']['processes']}=={'client','server'}
  assert trace['server_boot']['complete'] and not trace['server_boot']['script_errors'] and not any(trace['server_boot']['missing_files'].values())
  assert h['cierre']['close']['run_retired'] and not h['cierre']['ownedAlive'] and h['cierre']['post_check']['self']=='none'
  assert read(folder/'recuento-rpt.json')['sha256']==ver['rpt']['sha']
  assert set(a)==set(h['candidatas'])
  if h['visita']=='I':assert set(h['encuadres'])-set(a)=={'TPUENTE'} and h['omitidas']=={'TPUENTE':'SURFACE'}
  else:assert len(a)==len(h['encuadres'])
  for site,photo in a.items():
   gallery=next(v['frames']for v in ix['items']if v['id']==site)
   assert any(g['sha']==photo['sha']and g['package']==photo['package']for g in gallery)
  for n,f0 in a.items():
   assert n in h['candidatas']and f0['package']==h['paquete']
  assert h['cierre']==read(k/('short-views-'+j)/'close.json')
  assert h['cierre']['post_check']['matching']==0
 copies=[p for p in O.glob('Baltic-Vruda*')if p.is_file()]
 assert len(copies)>=9
 manifest={str(x.relative_to(O)):sha(x)for x in copies}
 with zipfile.ZipFile(O/'Baltic-Vruda-Fotos.zip')as z:
  allpics=[f0 for t in ix['items']for f0 in t['frames']]
  expect=['Abrir.html','indice.json']+[t['file']for t in allpics]
  assert len(ix['items'])==61 and len(allpics)==ix['total']==len(set(h['sha']for h in allpics))
  assert z.namelist()==expect
  for n in expect:assert sha(photos/n)==code(z.read(n))
  for t in allpics:assert sha(photos/t['file'])==t['sha']
 assert manifest['Baltic-Vruda-Fotos.zip']==q['album']
 ed=R/'edicion'/('Vruda-'+letter+'.zip')
 assert sha(ed)==read(ed.with_suffix('.json'))['sha256']==q['edicion']
 with zipfile.ZipFile(ed) as z:
  pins=json.loads(z.read('sha256.json'));assert len(pins)==1348
  for n,f0 in q['modelos_leidos'].items():
   model=f0['modelo']
   assert pins['odol/'+model]==f0['despues']==code(z.read('odol/'+model))
   assert pins['mlod/'+model]==f0['mlod']==code(z.read('mlod/'+model))
 assert sha(O/'Baltic-Vruda-61.pdf')==read(R/'evidencia'/letter/'control-pdf.json')['archivo']
 if final:
  docs=[O/'Baltic-Vruda.md',R/'README.md',V/'30_Sessions/2026-12-16-baltic-vruda.md']
  states=[W/'HANDOFF.md',W/'ACTIVE-WORK.md',V/'10_Projects/_estado-proyectos.md']
  texts=[]
  for p in states:
   s=p.read_text('utf-8-sig')
   assert s.count('<!-- BALTIC-VRUDA16-START -->')==s.count('<!-- BALTIC-VRUDA16-END -->')==1
   assert s.index('<!-- BALTIC-VRUDA16-START -->')<s.index('<!-- BALTIC-RECORRIDO16-START -->')
   texts.append(s.split('<!-- BALTIC-VRUDA16-START -->')[1].split('<!-- BALTIC-VRUDA16-END -->')[0])
  assert len(set(texts))==1 and q['mapa'][:8]in texts[0]
  for s in [texts[0],*[p.read_text('utf-8-sig')for p in docs]]:
   refs=re.findall(r'\]\(<(.*?)>\)',s)
   assert refs and all(Path(n).is_file()for n in refs)
  copy(D/'revision_final.py',R/'fuentes/revision_final.py')
  put(R/'evidencia'/'entrega-sha256.json',enc(manifest))
 print('Relectura',q['mapa'][:12],len(q['archivos']),'PBO',len(pins),'entradas editables',len(allpics),'fotos',len(ix['items']),'lugares',len(copies),'entregables principales', 'y enlaces verificados'if final else '')
if __name__=='__main__':verify(sys.argv[1],'--final'in sys.argv[2:])
