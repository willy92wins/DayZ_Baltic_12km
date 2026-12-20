"""Preparar una copia íntegra del nuevo paquete y dejar constancia de cada archivo."""
from edicion_k import *
from sector_k import CONTEXTO
def ficha(p):return dict(sha256=huella(p),bytes=p.stat().st_size)

def validar_directorio(m):
 destino=ARCH/m['mapa'][:8]
 assert re.fullmatch('[a-f0-9]{64}',m['mapa']) and m['mapa']!=MAP
 destino.mkdir(exist_ok=True,parents=True)
 assert not any(p.is_symlink()or p.is_junction()for p in (destino,ARCH))
 assert destino.resolve().parent==IN.resolve().parent==ARCH.resolve() and destino.resolve()!=IN.resolve()
 return destino
def fuente(rt):
 m=read(rt/ALB);ed=read(rt/'edicion.json')
 assert m['mapa']==ed['mapa'] and m['mundo']==ed['mundo']
 assert m['padre']==MAP and sha(IN/MAN0)==PIN==sha(PREV/MAN0)
 assert ed['anterior']==ANT['edicion'] and ed['mundo_y_config_y_malla']==3 and ed['contrastados']==3522 and ed['modelos']==1400
 assert ed['hitos']==sha(rt/'Baltic-Hitos.json')
 assert m['malla_sin_regenerar'] and m['malla']==ANT['malla'] and m['zip_releido']
 assert m['fichero']=='Baltic-Kingisepp.zip' and ed['fichero']=='Baltic-Edicion.zip'
 return m,ed
def copia(rt,arte):
 if not __debug__:raise RuntimeError('Usar Python sin -O para validar la entrega')
 m,ed=fuente(rt)
 DEST=validar_directorio(m)
 control={}
 def anadir(p,h,n=None):
  out=DEST/(n or p.name)
  assert out.resolve().parent==DEST.resolve() and out.name not in control and not out.is_symlink()
  if not out.exists():
   b=hashlib.sha256()
   with p.open('rb') as fi,out.open('xb')as fo:
    while data:=fi.read(4<<20):
     if fo.write(data)!=len(data):raise OSError(str(out))
     b.update(data)
   assert b.hexdigest()==h,out
  assert out.stat().st_size==p.stat().st_size and not out.samefile(p)
  control[out.name]=ficha(out)
  assert control[out.name]['sha256']==h,out
  print('Leído',out.name,out.stat().st_size,h[:12],flush=True)
 for n,h in [(m['fichero'],m['mapa']),(ed['fichero'],ed['sha']),('Baltic-Hitos.json',ed['hitos'])]:anadir(rt/n,h)
 for n,h in ANT['material_entrega'].items():
  if n.endswith('.blend'):anadir(IN/n,h['sha256'])
 assert len([n for n in control if n.endswith('.blend')])==9
 for k in KM:
  sh0=read(E/'escenas_finales'/k/'inspeccion.json')
  anadir(arte/k/(k+'_Kingisepp.blend'),sh0['saved_file_sha256'])
 for nom,dest in [('LEEME-edicion.md','EDICION.md'),('Ver-Kingisepp.ps1','Ver-Kingisepp.ps1')]:
  anadir(F/nom,sha(F/nom),dest)
 for n in ('registro_plaza.json','registro_kingisepp.json'):anadir(rt/n,sha(rt/n))
 assert len(control)==18
 save(E/'material.json',control)
 print(len(control),'archivos',sum(v['bytes']for v in control.values()))
def archivar(rt,sec,mat,piso):
 m,ed=fuente(rt)
 hit=read(rt/'Baltic-Hitos.json')
 assert hit['mapa']==m['mapa'] and hit['mundo']==m['mundo'] and hit['integrados']==[*ANT['integrados'],*KM]and not hit['reservados_en_esta_rama']
 assert hit['entorno_m01']['sha']==sha(rt/'registro_plaza.json')
 assert hit['kingisepp']['sha']==sha(rt/'registro_kingisepp.json')
 before=read(IN/'Baltic-Hitos.json')
 for a,b in zip(before['lotes'],hit['lotes']):
  for n in ('id','path','sha','matrix'):assert a['registro'][n]==b['registro'][n]
 for c in ('testigo','intervencion'):
  p=sec/c
  ent=read(p/'entrada.json');rec=read(p/'recibo.json');plan=read(p/'sector.json')
  assert ent['input']==rec['entrada'] and rec['codigo']==0 and rec['registro']==sha(p/'binarize.log')
  assert ent['objetos']==(24518 if c=='testigo'else 24609)
  assert rec['salida']==m['terreno']['testigo'if c=='testigo'else 'zona']
  assert plan['original']==ANT['mundo'] and plan['entorno']==CONTEXTO and len(plan['toca'])==17
  for n in ('entrada.json','sector.json','recibo.json','binarize.log'):put(E/c/n,(p/n).read_bytes())
  if m['terreno']['simbolos']['marcas']:
   for n in ('entrada.json','sector.json','recibo.json','binarize.log'):put(E/'radio3'/c/n,(Z/'ventana6'/c/n).read_bytes())
 pre=read(sec/'seleccion.json')
 obra=Z/pre['obra']
 for folder,names in [(rt,'registro_plaza registro_kingisepp Baltic-Hitos edicion niveles'),(sec,'registro seleccion wrp'),(obra,'obra verde recorridos vereda'),(Z/'suelos1','capas')]:
  for n in names.split():put(E/(n+'.json'),(folder/(n+'.json')).read_bytes())
 for k in ('clases.json','config.cpp','config.bin'):put(E/'cfg'/k,(obra/'cfg'/k).read_bytes())
 for c,l,p in zip(('edificios','entorno'),pre['lotes'],(mat,piso)):
  put(E/c/'motor.log',(Z/l/'native/motor.log').read_bytes())
  put(E/c/'pieza.json',(Z/l/'pieza.json').read_bytes())
  put(E/c/'materia.json',(p/'materia.json').read_bytes())
  assert sha(E/c/'motor.log')==read(E/c/'pieza.json')['log'] and sha(E/c/'materia.json')==read(E/c/'pieza.json')['materia']
 put(E/'compilacion.json',(rt/ALB).read_bytes())
 r=read(E/'registro.json');w=read(E/'wrp.json')
 assert m['terreno']==w and w['base']==ANT['mundo'] and w['wrp']==m['mundo']
 assert w['red']==ANT['terreno']['red'] and w['exteriores']==65536-len(w['teselas'])
 assert w['objetos']==ANT['terreno']['objetos']+91 and w['altas']==len(r)==91
 assert w['nodos']==0 and w['movidos']==w['xyz']==149 and w['alturas']==ANT['terreno']['alturas']
 assert r==read(E/'registro_kingisepp.json')and all(s['id']==ALTA0+i for i,s in enumerate(r))
 p=read(E/'recorridos.json')
 assert p['geometria']==read(E/'obra.json')['geometria']and len(p['rutas'])==8
 assert p['junta']['n']==412 and p['junta']['max_m']<.005
 for f in ('Baltic-Hitos.json','registro_kingisepp.json','niveles.json'):put(OUT/f,(E/f).read_bytes())
 print('Conservado',m['mapa'],m['mundo'],len(r),w['objetos'],flush=True)
if __name__=='__main__':{'copia':copia,'evidencia':archivar}[sys.argv[1]](*(Z/n for n in sys.argv[2:]))
