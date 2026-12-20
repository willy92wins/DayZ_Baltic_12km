"""Paquete de edición acumulada, leído de vuelta y cruzado con las entradas del mod jugado."""
from paquete_k import *
from edicion_plaza import zipadd,final
import hashlib
EDIT='Baltic-Edicion.zip'
SRC='almacen_k anexos_k barrio_k bases_k calle_k carpinteria_k config_k consulta_k cordon_k cubierta_k despiece_k detalle_k distancia_k enseres_k escena_k estiba_k estudio_k fabrica_k fincas_k fino_k firme_k forma_k kingisepp lectura_king lote_k material_k mercado_k mostrador_k mundo_k oficina_k paleta_k paquete_k pasos_k pasta_k patina_k perfiles_king piezas_k pintura_k pisos_k portada_k revestir_k rotulista_k sector_k senda_k sintesis_k solar_k testigo_k textil_k torno_k uso_k verde_k vista_local_k camaras_k registro_k edicion_k fidelidad_k abrir_vista_k delta_k cierre_tendero_k borde_calle_k despacho_k medir_calle_k segunda_piel_k suelo_calle_k vereda_k entorno_final_k'.split()
def huella(path):
 with path.open('rb',buffering=16*1024**2)as f:return hashlib.file_digest(f,'sha256').hexdigest()
def grupos(root,sector,con,mat,pal):
 m=read(root/ALB);pub=read(root/'Baltic-Hitos.json')
 assert m['zip_releido']and m['padre']==MAP and m['malla_sin_regenerar'] and m['mundo']==pub['mundo'] and m['mapa']==pub['mapa']
 assert len(pub['integrados'])==6 and not pub['reservados_en_esta_rama']
 assert pub['entorno_m01']['sha']==sha(root/'registro_plaza.json')
 repo,add=insumos(sector,con,mat)
 assert len(repo)==10 and len(add)==49 and {k:sha(p)for k,p in (repo|add).items()}==m['pbo'][PBO]['recursos']
 assert len(pub['entornos'])==5 and len(read(sector/'registro.json'))==91
 mods={}
 def track(path,data,h=None):
  assert path not in mods and data.is_file(),path
  mods[path]=data,h
 pre=read(sector/'seleccion.json')
 obra=Z/pre['obra']
 build,ext=(Z/n for n in pre['lotes'])
 track('kingisepp/registro_kingisepp.json',root/'registro_kingisepp.json',pub['kingisepp']['sha'])
 track('kingisepp/Baltic-Hitos.json',root/'Baltic-Hitos.json')
 track('kingisepp/registro_plaza.json',root/'registro_plaza.json')
 track('kingisepp/mundo/'+WRP,repo[WRP],m['mundo'])
 track('kingisepp/paquete_previo_a_visita.json',root/ALB)
 for k in ('registro','wrp','seleccion'):track('kingisepp/'+k+'.json',sector/(k+'.json'))
 for k in ('testigo','intervencion'):
  for u in ('entrada.json','sector.json','recibo.json',WRP,'nativo/output/'+WRP):
   track('kingisepp/'+k+'/'+u,sector/k/u)
 if m['terreno']['simbolos']['marcas']:
  for k in ('testigo','intervencion'):
   for u in ('entrada.json','sector.json','recibo.json',WRP,'nativo/output/'+WRP):
    track('kingisepp/control_radio_3/'+k+'/'+u,Z/'ventana6'/k/u)
 for k in ('PLAN.md','fuentes/LEEME-edicion.md'):
  track('kingisepp/'+('PLAN.md'if k.startswith('P')else 'LEEME.md'),R/k)
 for k in SRC:track('kingisepp/fuentes/'+k+'.py',F/(k+'.py'))
 for n in ['base','replanteo','senda']:track('kingisepp/datos/'+n+'.json',E/(n+'.json'))
 track('kingisepp/datos/calzada_k.npz',DAT/'calzada_k.npz')
 track('kingisepp/terreno/capas.json',Z/'suelos1/capas.json')
 for n in sorted(read(Z/'suelos1/capas.json')['capas']):track('suelo/'+WORLD+'/'+n,repo[n],sha(repo[n]))
 for n in ['obra','verde','recorridos','vereda']:track('kingisepp/'+n+'.json',obra/(n+'.json'))
 for n in ('config.cpp','config.bin','clases.json'):track('kingisepp/config/'+n,obra/'cfg'/n)
 track('kingisepp/niveles.json',root/'niveles.json')
 track('kingisepp/Ver-Kingisepp.ps1',F/'Ver-Kingisepp.ps1')
 for i,(lote,materia,paleta,nom)in enumerate(((build,con,pal,'edificios'),(ext,mat,mat,'entorno'))):
  track('kingisepp/'+nom+'/pieza.json',lote/'pieza.json')
  track('kingisepp/'+nom+'/materia.json',materia/'materia.json')
  src=read(lote/'pieza.json')['ficheros'];db=read(materia/'materia.json')
  for u in read(sector/'registro.json'):
   key=u['path'];nombre=Path(key).stem
   if nombre not in src:continue
   assert u['ref']in MODS and asignar(u['ref'],build,ext)==lote
   track('mlod/'+key,lote/'project'/key,src[nombre]['mlod'])
   track('odol/'+key,add[SUB+'/'+nombre+'.p3d'],u['sha'])
  for o,t,g in [('paa','paa','paa'),('rvmat','mat','bin')]:
   for n,a in db[t].items():
    nombre=n+'.'+o
    track('material/'+PREFIJO+'/'+nombre,add[SUB+'/'+nombre],a[g])
    if o=='rvmat':track('material/fuentes/'+PREFIJO+'/'+nombre,materia/'texto'/nombre,a['cpp'])
  for n,h in db['src'].items():track('kingisepp/texturas/'+n,paleta/'texturas'/n,h)
 assert len([n for n in mods if n.startswith('odol/')])==len(MODS)
 assert all('/dz/'not in n for n in mods)
 return m,mods
class Flujo:
 # Escritura secuencial de ZIP en disco mecánico sin volver al encabezado en cada entrada.
 def __init__(self,f):self.f=f
 def write(self,b):return self.f.write(b)
 def flush(self):self.f.flush()
def comprobar_edicion(p):
 with p.open('rb',buffering=8*1024**2)as raw,zipfile.ZipFile(raw)as z:
  idx=json.loads(z.read('sha256.json'))
  assert list(idx)+['sha256.json']==z.namelist()
  for k,h in idx.items():
   with z.open(k) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==h,k
  return idx
def editar(root,sector,con,mat,pal):
 if not __debug__:raise RuntimeError('No desactivar los contrastes')
 m,mods=grupos(root,sector,con,mat,pal)
 print('Edición de partida',ANT['edicion'][:10],len(mods),flush=True)
 a=IN/ANT['archivo_edicion']
 assert huella(a)==ANT['edicion']
 p=root/EDIT;idx={}
 if not p.exists():
  with a.open('rb',buffering=8*1024**2)as base,zipfile.ZipFile(base) as prev,p.open('xb',buffering=8*1024**2)as dst,zipfile.ZipFile(Flujo(dst),'w',allowZip64=True)as z:
   def add(k,b,h=None):zipadd(z,idx,k,b,h)
   hist=json.loads(prev.read('sha256.json'));header=json.loads(prev.read('fuente.json'))
   assert list(hist)+['sha256.json']==prev.namelist()and header['entrega']==MAP and header['terreno_final']==ANT['mundo']
   assert header['registro_actual']=='entornos/Baltic-Hitos.json'and len(hist)==5510
   capas=read(Z/'suelos1/capas.json')['capas']
   previos={'suelo/'+WORLD+'/'+n:c['antes']for n,c in capas.items()}
   assert set(hist)&set(mods)==set(previos) and len(previos)==8
   assert all(hist[k]==h for k,h in previos.items())
   for i,(n,b)in enumerate(hist.items()):
    pref='control/'+MAP[:8]+'/'if n=='fuente.json'or n in previos else ''
    add(pref+n,prev.read(n),b)
    if i%1000==0:print('Conservadas',i+1,flush=True)
   for n,(b,h) in mods.items():add(n,b,h)
   info=dict(header,padre=MAP,mundo_padre=ANT['mundo'],actualiza=MAP,edicion_que_sustituye=ANT['edicion'],entrega=m['mapa'],terreno_final=m['mundo'],edicion_anterior=ANT['edicion'],registro_actual='kingisepp/Baltic-Hitos.json',config_actual='kingisepp/config/config.cpp',wrp_actual='kingisepp/mundo/'+WRP,suelo_actual='kingisepp/terreno/capas.json',plaza='kingisepp/registro_plaza.json',proximo='kingisepp/Baltic-Hitos.json',malla=m['malla'],malla_sin_regenerar=True,nota='Leer kingisepp/LEEME.md y kingisepp/Baltic-Hitos.json. Para las matrices vigentes de la plaza usar kingisepp/registro_plaza.json. La capa Kingisepp añade sus dos hitos y el barrio. Se conservan las alturas, la calzada y las vías. Las ocho capas de terreno actualizadas incluyen el desgaste de los pasos de Kingisepp. San Petersburgo queda como última ciudad, con su metro pendiente de planificación conjunta.')
   add('fuente.json',enc(info));final(z,idx)
 print('Releyendo',p.stat().st_size,flush=True)
 check=comprobar_edicion(p)
 if idx:assert check==idx
 idx=check
 with zipfile.ZipFile(a)as prev,zipfile.ZipFile(p)as z:
  hist=json.loads(prev.read('sha256.json'));nueva=json.loads(z.read('fuente.json'))
  assert nueva['entrega']==m['mapa'] and nueva['terreno_final']==m['mundo'] and len(idx)==len(hist)+len(mods)+1
  for n,h in hist.items():assert idx[('control/'+MAP[:8]+'/' if n=='fuente.json'or n in mods else '')+n]==h
  for n,(file,h) in mods.items():
   assert idx[n]==huella(file)and (not h or h==idx[n]),n
 odol={k[5:]for k in idx if k.startswith('odol/')}
 mlod={k[5:]for k in idx if k.startswith('mlod/')}
 assert odol==mlod and len(odol)==1400 and {u['path']for u in read(sector/'registro.json')if u['ref']in MODS}<=odol
 metas={k.split('/',1)[1]:v for k,v in idx.items()if k.startswith(('odol/','suelo/'+WORLD+'/','material/'))and not k.startswith('material/fuentes/')}
 assert len(metas)==ANT['edicion_contrastes']+49,len(metas)
 metas[WORLD+'/'+WRP]=idx['kingisepp/mundo/'+WRP]
 metas[WORLD+'/config.bin']=idx['kingisepp/config/config.bin']
 metas[WORLD+'/'+NM]=ANT['malla']
 path=root/m['fichero']
 assert huella(path)==m['mapa']
 control={}
 regs,tabla=auditar(path,*insumos(sector,con,mat),control=control)
 assert regs==m['archivos']and tabla==m['pbo']
 for k,v in metas.items():assert control[k]==v,k
 recibo=dict(mapa=m['mapa'],mundo=m['mundo'],anterior=ANT['edicion'],fichero=EDIT,sha=huella(p),bytes=p.stat().st_size,modelos=len(odol),recursos=len(idx),contrastados=len(metas)-3,mundo_y_config_y_malla=3,componentes=len(control),hitos=sha(root/'Baltic-Hitos.json'))
 save(root/'edicion.json',recibo);print(recibo,flush=True)
if __name__=='__main__':editar(*(Z/n for n in sys.argv[1:]))
