"""Edición acumulada y contraste de cada ruta del mapa. Standalone de edición, nunca en Addons."""
from paquete_hitos import *
from edicion_plaza import zipadd,final,checkzip
import gc
EDIT='Baltic-Edicion.zip'
def grupos(root,sector,parte,capa):
 m=read(root/(NOMBRE+'.json'));pub=read(root/'Baltic-Hitos.json');idt=read(E/'identidades.json')
 assert m['zip_releido']and m['padre']==MAP and m['malla_sin_regenerar'] and m['mundo']==pub['mundo'] and m['mapa']==pub['mapa']
 assert len(pub['integrados'])==4 and not pub['reservados_en_esta_rama']
 assert pub['entorno_m01']['sha']==sha(root/'registro_plaza.json')
 repo,add=insumos(sector,capa)
 assert not add and {k:sha(p)for k,p in repo.items()}==m['pbo'][PBO]['recursos']
 assert len(repo)==18 and len(read(sector/'registro.json'))==3
 mods={}
 def track(path,data,h=None):
  assert path not in mods
  mods[path]=data,h
 track('hitos/Baltic-Hitos.json',root/'Baltic-Hitos.json')
 track('hitos/registro_plaza.json',root/'registro_plaza.json')
 track('hitos/config/config.cpp',CFG/'config.cpp',m['plantillas'])
 track('hitos/config/config.bin',CFG/'config.bin',m['config'])
 track('hitos/mundo/'+WRP,repo[WRP],m['mundo'])
 track('hitos/origen/Baltic-Hitos.json',IN/'Baltic-Hitos.json',OLD['material_entrega']['Baltic-Hitos.json']['sha256'])
 track('hitos/paquete.json',root/(NOMBRE+'.json'))
 for name in ('identidades','partida'):track('hitos/'+name+'.json',E/(name+'.json'))
 for k in ('registro','wrp','pasos','seleccion'):track('hitos/'+k+'.json',sector/(k+'.json'))
 for k in ('testigo','intervencion'):
  for u in ('entrada.json','sector.json','recibo.json',WRP,'nativo/output/'+WRP):
   track('hitos/'+k+'/'+u,sector/k/u)
 for k in ('firma','lugares','nodos','cambios'):track('hitos/terreno/'+k+'.json',parte/(k+'.json'))
 track('hitos/terreno/capas.json',capa/'capas.json')
 track('hitos/terreno/altura.npy',parte/'altura.npy')
 track('hitos/PLAN.md',R/'PLAN.md')
 track('hitos/LEEME.md',F/'LEEME-edicion.md')
 for k in ('eje_hitos','identidad_hitos','parcelario','cotas_hitos','entorno_hitos','senderos','arbolado','sector_hitos','mundo_hitos','suelos_hitos','accesos_hitos','paquete_hitos','registro_hitos','edicion_hitos'):
  track('hitos/fuentes/'+k+'.py',F/(k+'.py'))
 for k,v in read(capa/'capas.json')['capas'].items():track('suelo/'+WORLD+'/'+k,repo[k],v['despues'])
 for k in IDS:
  pre=CODE[k];info=idt['edificios'][k]
  for n,h in info['editable'].items():
   if n.endswith('.paa'):
    assert info['inventario'][n]==h
    continue
   folder='mlod/' if n.endswith('.p3d')else 'material/fuentes/'if n.endswith('.rvmat')else 'hitos/proyecto/'
   track(folder+pre+'/'+n,AUTOR/pre/n,h)
  for n,h in info['inventario'].items():
   ruta=('odol/'if n.endswith('.p3d')else 'material/')+pre+'/'+n
   track(ruta,PRJ/pre/n,h)
 return m,mods
def editar(root,sector,parte,capa):
 m,mods=grupos(root,sector,parte,capa)
 print('Edición de partida',OLD['edicion'][:10],flush=True)
 prev_data=(IN/OLD['archivo_edicion']).read_bytes()
 assert code(prev_data)==OLD['edicion']
 f=io.BytesIO();idx={}
 with zipfile.ZipFile(io.BytesIO(prev_data)) as prev,zipfile.ZipFile(f,'w',allowZip64=True)as z:
  def add(k,b,h=None):zipadd(z,idx,k,b,h)
  hist=json.loads(prev.read('sha256.json'));header=json.loads(prev.read('fuente.json'))
  assert list(hist)+['sha256.json']==prev.namelist()and header['entrega']==MAP and header['terreno_final']==OLD['mundo']
  assert header['plaza']=='plaza/registro.json'and len(hist)==5106
  previas={'suelo/'+WORLD+'/'+k:v['antes']for k,v in read(capa/'capas.json')['capas'].items()}
  assert len(previas)==16 and all(hist[k]==v for k,v in previas.items())
  assert set(hist)&set(mods)==set(previas)
  for n,b in hist.items():
   pref='control/b87d5a4f/'if n=='fuente.json' or n in previas else ''
   add(pref+n,prev.read(n),b)
  print('Edición previa',len(hist),flush=True)
  for n,(b,h) in mods.items():add(n,b,h)
  assert all(k in idx and idx[k]!=v for k,v in previas.items())
  info=dict(header,padre=MAP,mundo_padre=OLD['mundo'],actualiza=MAP,edicion_que_sustituye=OLD['edicion'],entrega=m['mapa'],terreno_final=m['mundo'],edicion_anterior=OLD['edicion'],registro_actual='hitos/Baltic-Hitos.json',config_actual='hitos/config/config.cpp',wrp_actual='hitos/mundo/'+WRP,suelo_previo=header['suelo_actual'],suelo_actual='hitos/terreno/capas.json',proximo='hitos/Baltic-Hitos.json',malla=m['malla'],malla_sin_regenerar=True,nota='La integración de los tres edificios incluye las obras anteriores. Para conocer las posiciones vigentes leer hitos/Baltic-Hitos.json. Para editar ver hitos/LEEME.md. Las reservas originales son históricas.')
  add('fuente.json',enc(info));final(z,idx)
 del prev_data
 b=f.getvalue();print('Verificación',len(b),len(idx),flush=True)
 assert checkzip(b)==idx
 odol={k[5:]for k in idx if k.startswith('odol/')}
 mlod={k[5:]for k in idx if k.startswith('mlod/')}
 assert odol==mlod and len(odol)==1382 and set(MODELOS.values())<=odol
 metas={k.split('/',1)[1]:v for k,v in idx.items()if k.startswith(('odol/','suelo/'+WORLD+'/','material/'))and not k.startswith('material/fuentes/')}
 assert len(metas)==OLD['edicion_contrastes']+202,len(metas)
 metas[WORLD+'/'+WRP]=idx['hitos/mundo/'+WRP]
 metas[WORLD+'/config.bin']=idx['hitos/config/config.bin']
 metas[WORLD+'/'+NM]=OLD['malla']
 grabar(root/EDIT,b)
 editsha=code(b);edsz=len(b)
 del f,b
 gc.collect()
 assert sha(root/EDIT)==editsha
 path=root/m['fichero']
 assert sha(path)==m['mapa']
 control={}
 regs,tabla=auditar(path,*insumos(sector,capa),control=control)
 assert regs==m['archivos']and tabla==m['pbo']
 for k,v in metas.items():assert control[k]==v,k
 recibo=dict(mapa=m['mapa'],mundo=m['mundo'],anterior=OLD['edicion'],fichero=EDIT,sha=editsha,bytes=edsz,modelos=len(odol),recursos=len(idx),contrastados=len(metas)-3,mundo_y_config_y_malla=3,componentes=len(control),hitos=sha(root/'Baltic-Hitos.json'))
 save(root/'edicion.json',recibo);print(recibo,flush=True)
if __name__=='__main__':editar(*(Z/n for n in sys.argv[1:]))
