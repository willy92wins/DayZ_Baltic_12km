from libro import *
from collections import Counter
import shutil
R=Path(os.environ['PULIDO']);E=Path('E:/codex-tmp/baltic-pulido-1512')
root=P/'remate/agua'
proof=R/'evidencia'
def transfer(src,dst):
 assert src.is_file()and src.resolve()!=dst.resolve()
 dst.parent.mkdir(exist_ok=True,parents=True)
 if not dst.exists():
  with src.open('rb') as f,dst.open('xb') as g:shutil.copyfileobj(f,g,4<<20)
 expected=sha(src);assert sha(dst)==expected,dst
 return expected
def early():
 for v in ('agua','mundo','corriente'):
  src=P/'acabado'/v
  for f in src.glob('*.json'):
   if 'Pruebas' not in f.name:transfer(f,proof/v/f.name)
  if (src/'mascara').is_dir():
   for f in (src/'mascara').rglob('*'):
    if f.is_file():transfer(f,proof/v/f.relative_to(src))
 for tag in ('canal01','pilares01','caja03','enlaces02'):
  for f in (P/tag).glob('*.json'):
   if f.name!='web.json':transfer(f,proof/tag/f.name)
 for n in ('Baltic-Ribera.zip','Baltic-Ribera.json'):
  print(n,transfer(P/'acabado/agua'/n,O/n),flush=True)
 for f in (E/'caja01').glob('*.json'):transfer(f,proof/'caja01'/f.name)
 assert read(proof/'caja01/Baltic-Ribera.json')['mapa']==read(P/'visitaD/geo-views.json')['package']
 for n in ('survey.npz','siluetas.json','ruta.json','revisar_anterior.cjs'):
  if (E/n).is_file():transfer(E/n,R/'fuentes'/n)
def keep(k,phase):
 v=P/k;j=read(v/'geo-views.json')['pin'][:12];ev=v/('short-views-'+j)
 a=read(v/('mini-'+j+'.json'));graph=a['graph']
 meta=read(proof/phase/'Baltic-Ribera.json')
 assert meta['archivos']==graph['addons'] and meta['mapa']==graph['package']
 assert meta['mundo']==graph['wrp']and meta['malla']==graph['navigation']
 c=read(ev/'close.json');receipt=read(v/'recibos'/(j+'.json'))
 assert c['released']['ok'] and c['close']['graceful'] and not c['ownedAlive']and not c['pending']and not c['degraded']
 assert c['post']['self']=='none'and not c['post']['matching']and c['post']['ok']
 for f in v.rglob('*'):
  if f.is_file()and f.suffix.lower()in('.py','.json','.jsonl','.log','.jpg','.zip'):
   transfer(f,R/k/f.relative_to(v))
 pics=sample(R/k,j)
 print(k,receipt['verdict'],len(pics),flush=True)
 return dict(paquete=graph['package'],mundo=graph['wrp'],malla=graph['navigation'],pbo=graph['addons'],trabajo=receipt['job'],indice=receipt['index_sha256'],sesion=receipt['run'],veredicto=receipt['verdict'],cierre=c['close']['stop_method'],liberado=c['released']['ok'],procesos_propios=c['ownedAlive'],terminal=receipt['terminal'],recibo=sha(v/'recibos'/(j+'.json')),fotos_validas=list(pics),omitidas=[q['id']for q in a['mission']['views']if q['id']not in pics])
def final():
 visits={v:keep(v,phase)for v,phase in [('visitaD','caja01'),('visitaG','enlaces02'),('visitaH','agua'),('visitaJ','remate/agua')]}
 for f in P.iterdir():
  if f.is_file() and f.suffix in('.py','.cjs','.html','.json','.npz'):transfer(f,R/'fuentes'/f.name)
 for n in ('web.json','web-1440.png','web-390.png'):transfer(root/n,proof/n)
 gallery=read(root/'fotos/indice.json')
 versions=Counter(k['frames'][0]['version']for k in gallery['items'])
 count=sum(len(k['frames']) for k in gallery['items'])
 active=visits['visitaJ']
 assert active['paquete']==gallery['package']==sha(O/'Baltic-Ribera.zip')
 assert set(k['id']for k in gallery['items'])==set().union(*(s['fotos_validas']for s in visits.values()))
 for k in gallery['items']:
  last=next(s for s in reversed(list(visits.values())) if k['id']in s['fotos_validas'])
  assert k['frames'][0]['package']==last['paquete']
  for f in k['frames']:assert transfer(root/'fotos'/f['file'],O/'Baltic-Ribera-Fotos'/f['file'])==f['sha']
 transfer(root/'fotos/indice.json',O/'Baltic-Ribera-Fotos/indice.json')
 transfer(root/'fotos/indice.json',proof/'indice.json')
 artifacts={}
 for key in ('Baltic-Ribera.zip','Baltic-Ribera.json','Baltic-Ribera.html','Baltic-Ribera-Fotos.zip'):
  artifacts[key]=transfer(root/key,O/key)
 meta=read(root/'Baltic-Ribera.json')
 report=dict(paquete=gallery['package'],fecha='2026-12-15',alcance='Visitas en primera persona en el portátil. El manifiesto de compilación se generó antes de abrir el juego.',servidor=True,cliente=True,visitas=visits,puntos=len(gallery['items']),fotos=count,comparativas=count-len(gallery['items']),puntos_por_paquete=versions,galeria=read(root/'web.json'),archivos_sha256=artifacts,uniones={k:q['vertedero']for k,q in meta['modelos_leidos'].items()if q.get('vertedero')},limites=['La galería usa la última visita válida de cada lugar. El identificador de cada foto indica la versión exacta.','La prueba visual es estática. Se conservó la malla y no se repitieron conducción, rutas ni lancha.'])
 for tgt in (proof,O):write(tgt/'Baltic-Ribera-Pruebas.json',enc(report))
 print(artifacts,versions,count,flush=True)
if __name__=='__main__':{'early':early,'final':final}[sys.argv[1]]()
