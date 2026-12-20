"""Paquete de edición acumulada, leído de vuelta y cruzado con las entradas del mod jugado."""
from paquete_entornos import *
from edicion_plaza import zipadd,final
import hashlib
EDIT='Baltic-Edicion.zip'
SRC=('solar_base relevar pavimentos soleras tonos_patio rodadura carteleras material_patio mobiliario cultural capitania terminal bordes conjunto zonas mundo_entornos pasos_entornos paquete_entornos registro_entornos estudio_entornos escena_entornos edicion_entornos').split()
def huella(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def grupos(root,sector,con,mat,pal):
 m=read(root/ALB);pub=read(root/'Baltic-Hitos.json')
 assert m['zip_releido']and m['padre']==MAP and m['malla_sin_regenerar'] and m['mundo']==pub['mundo'] and m['mapa']==pub['mapa']
 assert len(pub['integrados'])==4 and not pub['reservados_en_esta_rama']
 assert pub['entorno_m01']['sha']==sha(root/'registro_plaza.json')
 repo,add=insumos(sector,con,mat)
 assert len(repo)==1 and len(add)==13 and {k:sha(p)for k,p in (repo|add).items()}==m['pbo'][PBO]['recursos']
 assert len(pub['entornos'])==len(read(sector/'registro.json'))==3
 mods={}
 def track(path,data,h=None):
  assert path not in mods and data.is_file(),path
  mods[path]=data,h
 track('entornos/Baltic-Hitos.json',root/'Baltic-Hitos.json')
 track('entornos/registro_plaza.json',root/'registro_plaza.json')
 track('entornos/mundo/'+WRP,repo[WRP],m['mundo'])
 track('entornos/paquete_previo_a_visita.json',root/ALB)
 for k in ('registro','wrp','pasos','seleccion'):track('entornos/'+k+'.json',sector/(k+'.json'))
 for k in ('testigo','intervencion'):
  for u in ('entrada.json','sector.json','recibo.json',WRP,'nativo/output/'+WRP):
   track('entornos/'+k+'/'+u,sector/k/u)
 for k in ('PLAN.md','fuentes/LEEME-edicion.md'):
  track('entornos/'+('PLAN.md'if k.startswith('P')else 'LEEME.md'),R/k)
 for k in SRC:track('entornos/fuentes/'+k+'.py',F/(k+'.py'))
 for k in (*IDS,'tabla'):
  track('entornos/datos/'+k+'.json',DAT/(k+'.json'))
 track('entornos/pieza.json',con/'pieza.json')
 track('entornos/materia.json',mat/'materia.json')
 src=read(con/'pieza.json')['ficheros'];db=read(mat/'materia.json')
 for u in pub['entornos']:
  key=u['path'];nombre=Path(key).stem
  track('mlod/'+key,con/'project'/key,src[nombre]['mlod'])
  track('odol/'+key,add[SUB+'/'+nombre+'.p3d'],u['sha'])
 for o,t,g in [('paa','paa','paa'),('rvmat','mat','bin')]:
  for n,a in db[t].items():
   nombre=n+'.'+o
   track('material/'+PREFIJO+'/'+nombre,add[SUB+'/'+nombre],a[g])
   if o=='rvmat':track('material/fuentes/'+PREFIJO+'/'+nombre,mat/'texto'/nombre,a['cpp'])
 for n,h in db['src'].items():track('entornos/texturas/'+n,pal/'texturas'/n,h)
 return m,mods
def comprobar_edicion(p):
 with zipfile.ZipFile(p)as z:
  idx=json.loads(z.read('sha256.json'))
  assert list(idx)+['sha256.json']==z.namelist()
  for k,h in idx.items():
   with z.open(k) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==h,k
  return idx
def editar(root,sector,con,mat,pal):
 if not __debug__:raise RuntimeError('No desactivar los contrastes')
 m,mods=grupos(root,sector,con,mat,pal)
 print('Edición de partida',OLD['edicion'][:10],len(mods),flush=True)
 a=IN/OLD['archivo_edicion']
 assert huella(a)==OLD['edicion']
 p=root/EDIT;idx={}
 if not p.exists():
  with zipfile.ZipFile(a) as prev,zipfile.ZipFile(p,'x',allowZip64=True)as z:
   def add(k,b,h=None):zipadd(z,idx,k,b,h)
   hist=json.loads(prev.read('sha256.json'));header=json.loads(prev.read('fuente.json'))
   assert list(hist)+['sha256.json']==prev.namelist()and header['entrega']==MAP and header['terreno_final']==OLD['mundo']
   assert header['registro_actual']=='hitos/Baltic-Hitos.json'and len(hist)==5431
   assert not set(hist)&set(mods)
   for i,(n,b)in enumerate(hist.items()):
    pref='control/'+MAP[:8]+'/'if n=='fuente.json'else ''
    add(pref+n,prev.read(n),b)
    if i%1000==0:print('Conservadas',i+1,flush=True)
   for n,(b,h) in mods.items():add(n,b,h)
   info=dict(header,padre=MAP,mundo_padre=OLD['mundo'],actualiza=MAP,edicion_que_sustituye=OLD['edicion'],entrega=m['mapa'],terreno_final=m['mundo'],edicion_anterior=OLD['edicion'],registro_actual='entornos/Baltic-Hitos.json',config_actual='hitos/config/config.cpp',wrp_actual='entornos/mundo/'+WRP,suelo_actual='hitos/terreno/capas.json',plaza='entornos/registro_plaza.json',proximo='entornos/Baltic-Hitos.json',malla=m['malla'],malla_sin_regenerar=True,nota='Leer entornos/LEEME.md y entornos/Baltic-Hitos.json. Para las matrices vigentes de la plaza usar entornos/registro_plaza.json. Tres entornos nuevos sobre el terreno de hitos. San Petersburgo queda como última ciudad, con su metro pendiente de planificación conjunta.')
   add('fuente.json',enc(info));final(z,idx)
 print('Releyendo',p.stat().st_size,flush=True)
 check=comprobar_edicion(p)
 if idx:assert check==idx
 idx=check
 with zipfile.ZipFile(a)as prev,zipfile.ZipFile(p)as z:
  hist=json.loads(prev.read('sha256.json'));nueva=json.loads(z.read('fuente.json'))
  assert nueva['entrega']==m['mapa'] and nueva['terreno_final']==m['mundo'] and len(idx)==len(hist)+len(mods)+1
  for n,h in hist.items():assert idx[('control/'+MAP[:8]+'/' if n=='fuente.json'else '')+n]==h
  for n,(file,h) in mods.items():
   assert idx[n]==huella(file)and (not h or h==idx[n]),n
 odol={k[5:]for k in idx if k.startswith('odol/')}
 mlod={k[5:]for k in idx if k.startswith('mlod/')}
 assert odol==mlod and len(odol)==1385 and {u['path']for u in read(sector/'registro.json')}<=odol
 metas={k.split('/',1)[1]:v for k,v in idx.items()if k.startswith(('odol/','suelo/'+WORLD+'/','material/'))and not k.startswith('material/fuentes/')}
 assert len(metas)==OLD['edicion_contrastes']+13,len(metas)
 metas[WORLD+'/'+WRP]=idx['entornos/mundo/'+WRP]
 metas[WORLD+'/config.bin']=idx['hitos/config/config.bin']
 metas[WORLD+'/'+NM]=OLD['malla']
 path=root/m['fichero']
 assert huella(path)==m['mapa']
 control={}
 regs,tabla=auditar(path,*insumos(sector,con,mat),control=control)
 assert regs==m['archivos']and tabla==m['pbo']
 for k,v in metas.items():assert control[k]==v,k
 recibo=dict(mapa=m['mapa'],mundo=m['mundo'],anterior=OLD['edicion'],fichero=EDIT,sha=huella(p),bytes=p.stat().st_size,modelos=len(odol),recursos=len(idx),contrastados=len(metas)-3,mundo_y_config_y_malla=3,componentes=len(control),hitos=sha(root/'Baltic-Hitos.json'))
 save(root/'edicion.json',recibo);print(recibo,flush=True)
if __name__=='__main__':editar(*(Z/n for n in sys.argv[1:]))
