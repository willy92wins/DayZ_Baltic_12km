"""Paquete de terreno íntegro. Preserva el orden y las matrices originales, incluida la vegetación."""
from casas_s import *
from dependencia_s import CFG
import paquete20 as pack
from copy import deepcopy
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

def registrar(w,nativo,r,met):
 def confirmar(x):
  if isinstance(x,list):return sum(confirmar(y)for y in x)
  if not isinstance(x,dict):return 0
  if {'id','indice','path','matrix'}<=set(x):
   ob=w.obj[x['indice']]
   assert ob['ids']==x['id'] and w.n[ob['model']]==x['path']
   assert np.array_equal(ob['matrix'],np.array(x['matrix'],dtype='f'))
   if 'modelo'in x:assert x['modelo']==int(ob['model'])
   if 'tesela'in x:assert x['tesela']==int(ens.tile(ob['matrix']))
   return 1
  return sum(confirmar(y)for y in x.values())
 archivos={};cotejos={}
 for name,pin in M['indices'].items():
  assert sha(ANT/name)==pin
  outdata(r/name,(ANT/name).read_bytes());archivos[name]=sha(r/name)
  assert archivos[name]==pin
  cotejos[name]=confirmar(read(r/name));assert cotejos[name]>0
 casas=read(T/nativo/'registro.json')
 assert confirmar(casas)==len(casas)==2 and {t['id']for t in casas}==set(OBJ)
 archivos[ADJ]=sha(save(r/ADJ,casas))
 met.update(altas=0,indices=archivos,ajustes=casas)
 met['viviendas']=dict(registro=ADJ,sha=archivos[ADJ],localidades=[t['localidad']for t in casas],requisito=read(E/'dependencia.json')['requisito'],referencias=cotejos)
 h=read(ANT/'Baltic-Hitos.json')
 assert h['mapa']==MP and h['mundo']==WP
 h.update(mapa=met['mapa'],mundo=met['mundo'],estado=met['estado'],actualiza=MP,padre=MP,viviendas=met['viviendas'])
 save(r/'Baltic-Hitos.json',h)
def empaquetar(caja,nativo):
 r=T/caja;assert r.parent==T and caja.startswith('entrega')
 r.mkdir(exist_ok=True,parents=True)
 file,info,wr=referencias(nativo)
 assert sha(file)==wr['wrp']and wr['red']==A['red']and wr['nodos']==wr['movidos']==0 and wr['vias']==A['vias']
 assert wr['objetos']==A['objetos']and not info['nuevos'] and wr['clases_sustituidas']==2
 cfg=read(E/'dependencia.json')
 assert sha(CFG/'config.bin')==cfg['config'] and sha(CFG/'config.cpp')==cfg['plantillas']==info['plantillas']
 repo={WRP:file,'config.bin':CFG/'config.bin'}
 pack.PINS=M['archivos'];pack.ANT=M;pack.pbo_en=lambda base,n:base/n
 path=r/(NOMBRE+'.zip')
 if not path.exists():
  print('Empaquetando',path,flush=True)
  with zipfile.ZipFile(path,'x',zipfile.ZIP_DEFLATED,compresslevel=5)as z:pack.armar(z,repo,{},BASE)
 control={}
 files,todas=pack.auditar(path,repo,{},BASE,control)
 assert control[WORLD+'/'+WRP]==wr['wrp']and control[WORLD+'/'+q.NM]==M['malla']and control[WORLD+'/config.bin']==cfg['config']
 assert {n for n in files if files[n]!=M['archivos'][n]}=={PBO}
 origen=read(ANT/'contenido.json')
 assert control.keys()==origen.keys()and {k for k in control if control[k]!=origen[k]}=={WORLD+'/'+v for v in repo}
 for o in info['cambios']:
  assert o['path'].startswith('dz/')and o['path']not in control and sha(DZ/o['path'])==o['sha']
 save(r/'contenido.json',control)
 print('Recursos',len(control),'incluidos',flush=True)
 met={k:deepcopy(M[k])for k in list(M)[:list(M).index('carpeta')]}
 assert met['malla_sin_regenerar'] and not met['malla_corresponde_a_este_mundo']
 met.update(mundo=wr['wrp'],terreno=wr,unidad=NOMBRE,fecha='2026-12-20',estado='Casas de Ust-Luga y Begunitsy',actualiza=MP,padre=MP,paquete_origen=M['fichero'],mapa=sha(path),fichero=path.name,archivos=files,pbo=todas,bytes=path.stat().st_size,zip_releido=True,probado_en_servidor=False,probado_en_cliente=False,plantillas=cfg['plantillas'],config=cfg['config'])
 assert sha(ANT/'capas.json')==met['hierba']['capas']
 outdata(r/'capas.json',(ANT/'capas.json').read_bytes())
 w=cargar_w(nativo)
 registrar(w,nativo,r,met)
 save(r/MAN,met)
 print('Candidato',met['mapa'],met['mundo'],met['bytes'],flush=True)
if __name__=='__main__':empaquetar(*sys.argv[1:])
