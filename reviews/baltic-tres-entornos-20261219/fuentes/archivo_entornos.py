"""Copia independiente sin reemplazar versiones previas. Pruebas separadas por entregas."""
from edicion_entornos import *
from seleccion_entornos import ARM,PREV as VERSION_VISITA13,ORDEN,REPETIDAS,contrapunto,revisar
import hashlib
DEST=ARCH/ARM[:8]
def ficha(p):return dict(sha256=huella(p),bytes=p.stat().st_size)
def validar_directorio():
 DEST.mkdir(exist_ok=True,parents=True)
 assert not any(p.is_symlink()or p.is_junction()for p in (DEST,ARCH))
 assert DEST.resolve().parent==IN.resolve().parent==ARCH.resolve() and DEST.resolve()!=IN.resolve()
def fuente(rt):
 m=read(rt/ALB);ed=read(rt/'edicion.json')
 assert m['mapa']==ARM==ed['mapa'] and m['mundo']==ed['mundo']
 assert m['padre']==MAP and sha(IN/MAN0)==PIN==sha(FASE/MAN0)
 assert ed['anterior']==OLD['edicion'] and ed['mundo_y_config_y_malla']==3 and ed['contrastados']==3473 and ed['modelos']==1385
 assert ed['hitos']==sha(rt/'Baltic-Hitos.json')==sha(OUT/'Baltic-Hitos.json')
 assert m['malla_sin_regenerar'] and m['malla']==OLD['malla'] and m['zip_releido']
 assert m['fichero']=='Baltic-Entornos.zip' and ed['fichero']=='Baltic-Edicion.zip'
 return m,ed
def copia(rt,arte):
 if not __debug__:raise RuntimeError('Usar Python sin -O para validar la entrega')
 m,ed=fuente(rt)
 validar_directorio()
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
 for n,h in OLD['material_entrega'].items():
  if n.endswith('.blend'):anadir(IN/n,h['sha256'])
 assert len([n for n in control if n.endswith('.blend')])==6
 for k in IDS:
  sh0=read(arte/k/'inspeccion.json')
  anadir(arte/k/(k+'_Entorno.blend'),sh0['saved_file_sha256'])
 anadir(F/'LEEME-edicion.md',sha(F/'LEEME-edicion.md'),'EDICION.md')
 anadir(rt/'registro_plaza.json',sha(rt/'registro_plaza.json'))
 assert len(control)==14
 save(E/'material.json',control)
 print(len(control),'archivos',sum(v['bytes']for v in control.values()))
def archivar(rt,sec,con,material):
 m=read(rt/ALB)
 hit=read(rt/'Baltic-Hitos.json')
 assert hit['mapa']==m['mapa']==ARM and hit['mundo']==m['mundo'] and hit['integrados']==['M01',*IDS] and not hit['reservados_en_esta_rama']
 assert hit['entorno_m01']['sha']==sha(rt/'registro_plaza.json')
 before=read(IN/'Baltic-Hitos.json')
 for a,b in zip(before['lotes'],hit['lotes']):
  for n in ('id','path','sha','matrix'):assert a['registro'][n]==b['registro'][n]
 for c in ('testigo','intervencion'):
  p=sec/c
  ent=read(p/'entrada.json');rec=read(p/'recibo.json');plan=read(p/'sector.json')
  assert ent['input']==rec['entrada'] and rec['codigo']==0 and rec['registro']==sha(p/'binarize.log')
  assert ent['objetos']==(6182 if c=='testigo'else 6185)
  assert rec['salida']==m['terreno']['testigo'if c=='testigo'else 'zona']
  assert plan['original']==OLD['mundo'] and len(plan['toca'])==3 and not plan['cambios']
  for n in ('entrada.json','sector.json','recibo.json','binarize.log'):put(E/c/n,(p/n).read_bytes())
 for folder,names in [(rt,'registro_plaza cartografia'),(sec,'registro seleccion wrp pasos'),(con,'pieza'),(material,'materia')]:
  for n in names.split():put(E/(n+'.json'),(folder/(n+'.json')).read_bytes())
 put(E/'compilacion.json',(rt/ALB).read_bytes())
 put(E/'modelos.log',(con/'native/motor.log').read_bytes())
 r=read(E/'registro.json');w=read(E/'wrp.json')
 assert m['terreno']==w and w['base']==OLD['mundo'] and w['wrp']==m['mundo']
 assert w['red']==OLD['terreno']['red'] and w['exteriores']==65533 and not w['banderas']['persistente']
 assert w['objetos']==OLD['terreno']['objetos']+3 and w['altas']==len(r)==3
 assert w['nodos']==w['movidos']==w['xyz']==0 and w['alturas']==OLD['terreno']['alturas']
 assert hit['entornos']==r and all(s['id']==19402539+i for i,s in enumerate(r))
 p=read(E/'pasos.json')
 assert p['entrada']==m['mundo'] and p['terreno']==w['alturas']
 assert sum(len(h['revision']['itinerarios'])for h in p['entornos'].values())==17
 assert sum(len(h['revision']['pasos'])for h in p['entornos'].values())==10
 assert sha(E/'modelos.log')==read(E/'pieza.json')['log'] and sha(E/'materia.json')==read(E/'pieza.json')['materia']
 print('Piezas y sectores verificados',len(r),w['objetos'],flush=True)
def album(m):
 visor=read(E/'visor.json')
 assert len(visor['pares'])==22 and not visor['exterior']
 assert visor['anchos']==[1440,1024,768,390,340] and visor['sha256']==sha(OUT/'index.html')
 visits=[revisar('visita13',read(E/'visita13/previa'/ALB)),revisar('visita14',m)]
 assert [q['paquete']for q in visits]==[VERSION_VISITA13,ARM] and [q['fotos']for q in visits]==[19,9]
 assert len(set(u['run']for u in visits))==2
 assert sorted(tuple(p)for p in visor['puntos'])==sorted((w,k)for w in (390,1440)for k in ORDEN)
 inv=read(OUT/'Registro.json');idmap={a['id']:a for a in inv['fotos']}
 assert inv['mapa']==m['mapa']and inv['mundo']==m['mundo'] and len(idmap)==visor['vistas']==41
 assert sorted(visor['pares'])==sorted(inv['pares'])
 for z,p in inv['pares'].items():
  assert contrapunto(idmap[z],idmap[p['ahora']])==p
 for u in visits:
  for k in u['tomas']:
   a=idmap[('R'+k[1:]) if (u==visits[0]and k in REPETIDAS)else k]
   assert a['sesion']==u['run']and a['mapa']==u['paquete']and a['mundo']==u['mundo'] and a['original']==k
 files=read(OUT/'Archivos.json')
 assert files=={a['archivo']:a['sha256']for a in inv['fotos']}
 for item in ('index.html','Registro.json','Archivos.json','Baltic-Hitos.json','Edificios.html','Edificios.csv','Carta.webp','Taller.html'):files[item]=sha(OUT/item)
 for k,o in read(E/'taller/registro.json').items():
  for n,h in o['tomas'].items():files['Taller/'+k+'-'+n+'.png']=h
 for k,h in files.items():
  assert (OUT/k).resolve().is_relative_to(OUT.resolve()) and sha(OUT/k)==h,k
 assert len(files)==59
 album=OUT/'Baltic-Fotos.zip'
 if not album.exists():
  with zipfile.ZipFile(album,'x',zipfile.ZIP_STORED)as ar:
   for k in sorted(files):ar.write(OUT/k,k)
 with zipfile.ZipFile(album)as ar:
  assert sorted(ar.namelist())==sorted(files)
  for k,h in files.items():assert code(ar.read(k))==h,k
 validar_directorio()
 grabar(DEST/album.name,album.read_bytes())
 assert sha(album)==sha(DEST/album.name)
 g=dict(archivo=album.name,firmas='SHA256SUMS.txt',indice=ficha(OUT/'index.html'),portada=ficha(OUT/idmap[inv['portada']]['archivo']),revision=ficha(E/'visor.json'),pares=inv['pares'],zip=ficha(album))
 save(E/'album.json',g);save(E/'visitas.json',visits)
 print('Galería',g['zip'],'y',len(files),'entradas.',flush=True)
if __name__=='__main__':
 op=sys.argv[1]
 if op=='album':album(read(E/'compilacion.json'))
 else:{'sectores':archivar,'copia':copia}[op](*(Z/n for n in sys.argv[2:]))
