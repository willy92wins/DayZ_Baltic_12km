from sector16 import *
import paquete20 as pack
from copy import deepcopy
NOMBRE='Baltic-Entornos'
MAN=NOMBRE+'.json'
ADJ='registro_entornos.json'
def referencias(root):
 p=T/root
 return p/'final'/WRP,read(p/'seleccion.json'),read(p/'wrp.json')
def cargar_w(nativo):
 f,info,a=referencias(nativo)
 assert a['base']==WP and info['origen']==WP
 assert q.vv.LARGE_MODEL_INVENTORIES.setdefault(a['catalogo'],a['inventario'])==a['inventario']
 w=ens.Mundo(f)
 assert code(w.buf)==a['wrp']and code(w.h.tobytes())==A['alturas']==a['alturas']
 assert code(w.carretera)==A['red']==a['red']
 return w
def ajustar(w,nativo,r,met):
 # El WRP se ordena de nuevo dentro de las celdas que cambian. Registrar el índice real por ID.
 orden=w.obj['ids'].argsort()
 ids=w.obj['ids'][orden];assert (ids[1:]>ids[:-1]).all()
 cambio,=read(T/nativo/'ajustes.json')
 v=read(T/nativo/'seleccion.json')['cartelera']
 h=read(ANT/'Baltic-Hitos.json')
 def reg(x):
  if isinstance(x,list):return [reg(y)for y in x]
  if not isinstance(x,dict):return x
  m={k:reg(y)for k,y in x.items()}
  if {'id','indice','path','matrix'}<=set(m):
   i=m['id'];j=int(orden[np.searchsorted(ids,i)])
   ob=w.obj[j];assert ob['ids']==i and w.n[ob['model']]==m['path']
   if i==cambio['id']:
    from banqueta20 import D
    x,y,z=v['origen']
    m.update(matrix=cambio['matrix'],origen=v['origen'],rumbo=v['rumbo'],local=[*D.inv([x,z]),y-D.y])
   assert np.array_equal(ob['matrix'],np.array(m['matrix'],dtype='f'))
   m.update(indice=j,modelo=int(ob['model']))
   if 'tesela'in m:m['tesela']=int(ens.tile(ob['matrix']))
  return m
 archivos={}
 for name in ('registro_cuatro.json','registro_kingisepp.json','registro_plaza.json'):
  d=reg(read(ANT/name));archivos[name]=sha(save(r/name,d))
 for k in ('registro','registros','entornos','solares','cuatro','exterior','entorno','capas_m01','reloj','kingisepp','modelos_kingisepp','calle_kingisepp','referencias_kingisepp','accesos_kingisepp','borde_patio','sustituciones','integrados','oficios'):
  if k in M:met[k]=reg(M[k])
 def fijar(z):
  for k in ('cuatro','kingisepp','entorno','entorno_m01'):
   if k in z and isinstance(z[k],dict)and isinstance(z[k].get('registro'),str)and z[k]['registro']in archivos:
    z[k]['sha']=archivos[z[k]['registro']]
 h=reg(h)
 met['oficios'][5].update(centro=v['origen'],rumbo=v['rumbo'],implantacion=v)
 regnuevo=reg(read(T/nativo/'registro.json'))
 archivos[ADJ]=sha(save(r/ADJ,regnuevo))
 met.update(altas=len(regnuevo),indices=archivos,ajustes=[cambio])
 met['ambiente']=dict(registro=ADJ,sha=archivos[ADJ],lugares=read(T/nativo/'seleccion.json')['lugares'],incorporados=len(regnuevo))
 fijar(met)
 h.update(mapa=met['mapa'],mundo=met['mundo'],estado=met['estado'],actualiza=MP,padre=MP,oficios=met['oficios'],ambiente=met['ambiente'])
 fijar(h)
 save(r/'Baltic-Hitos.json',h)
def empaquetar(caja,nativo,piso):
 r=T/caja;assert r.parent==T and caja.startswith('entrega')
 r.mkdir(exist_ok=True,parents=True)
 file,info,wr=referencias(nativo)
 assert sha(file)==wr['wrp'] and wr['red']==A['red'] and wr['nodos']==0 and wr['vias']==A['vias']
 assert wr['objetos']==A['objetos']+len(info['nuevos'])
 lote=T/info['piezas'];assert sha(lote/'piezas.json')==info['lote']
 repo={WRP:file}
 add={'hitos20/'+n+'.p3d':lote/'native/output'/(n+'.p3d')for n in sorted(read(lote/'piezas.json')['ficheros'])}
 assert len(add)==16
 suelo=read(T/piso/'capas.json');assert suelo['antes']==MP and suelo['union']>0
 for n,c in suelo['capas'].items():
  assert c['exterior']==0 and c['antes']==code(contenido(PBO,n))
  p=T/piso/'capas'/n
  assert sha(p)==c['despues'] and n not in repo and n.startswith('data/layers/')
  repo[n]=p
 save(r/'capas.json',suelo)
 pack.PINS=M['archivos'];pack.ANT=M;pack.pbo_en=lambda base,n:base/n
 path=r/(NOMBRE+'.zip')
 if not path.exists():
  print('Empaquetando',path,flush=True)
  with zipfile.ZipFile(path,'x',zipfile.ZIP_DEFLATED,compresslevel=5)as z:pack.armar(z,repo,add,BASE)
 control={}
 files,todas=pack.auditar(path,repo,add,BASE,control)
 assert control[WORLD+'/'+WRP]==wr['wrp']and control[WORLD+'/'+q.NM]==M['malla']and control[WORLD+'/config.bin']==M['config']
 assert set(control)>={WORLD+'/'+k for k in repo|add}and {n for n in files if files[n]!=M['archivos'][n]}=={PBO}
 for o in info['nuevos']+info['cambios']:
  if o['path'].startswith('dz/'):assert sha(DZ/o['path'])==o['sha']
  else:assert control[o['path']]==o['sha']
 save(r/'contenido.json',control)
 print('Recursos',len(control),'incluidos',flush=True)
 met={k:M[k]for k in ('malla','malla_generada_con_mundo','malla_corresponde_a_este_mundo','malla_sin_regenerar','navegacion','mod','plantillas','config')}
 assert met['malla_sin_regenerar'] and not met['malla_corresponde_a_este_mundo']
 met.update(mundo=wr['wrp'],terreno=wr,unidad=NOMBRE,fecha='2026-12-20',estado='Entornos de los dieciséis oficios',actualiza=MP,padre=MP,paquete_origen=M['fichero'],mapa=sha(path),fichero=path.name,archivos=files,pbo=todas,bytes=path.stat().st_size,zip_releido=True,probado_en_servidor=False,probado_en_cliente=False)
 met['hierba']=dict(fase=piso,origen=MP,capas=sha(r/'capas.json'),archivos=len(suelo['capas']),solapes=suelo['union'])
 w=cargar_w(nativo)
 ajustar(w,nativo,r,met)
 save(r/MAN,met)
 print('Candidato',met['mapa'],met['mundo'],met['bytes'],flush=True)
if __name__=='__main__':empaquetar(*sys.argv[1:])
