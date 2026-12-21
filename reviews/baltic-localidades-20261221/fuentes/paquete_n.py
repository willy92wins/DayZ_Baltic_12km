"""Consolidación de los barrios, las aldeas y los destinos. La vegetación trasladada conserva su identificador."""
from obra_n import *
import paquete20 as pack
from copy import deepcopy
def referencias(root):
 p=T/root
 return p/'final'/WRP,read(p/'seleccion.json'),read(p/'wrp.json')
def fuentes_mapa(info):
 p=info.get('placa')
 pins=dict(M['archivos'])
 repl={}
 if p:
  n=p['archivo'];assert n=='baltic_water_v30.pbo'and p['modelo'].startswith('baltic_water_v30/')
  src=T/p['carpeta']/n
  assert p['pbo_anterior']==pins[n]==sha(BASE/n)and sha(src)==p['pbo']
  pins[n]=p['pbo'];repl[n]=src
 return pins,repl
def localizar(w,info):
 p=info.get('placa')
 if p:
  for pieza in (p,p.get('huerta'),p.get('margen')):
   if not pieza:continue
   j=w.n.index(pieza['modelo'])
   a,=w.obj[w.obj['model']==j]
   assert a['ids']==pieza['oid'] and np.array_equal(a['matrix'].reshape(4,3),pieza['pose'])
def cargar_w(nativo):
 f,info,a=referencias(nativo)
 assert a['base']==WP and info['origen']==WP
 assert q.vv.LARGE_MODEL_INVENTORIES.setdefault(a['catalogo'],a['inventario'])==a['inventario']
 w=ens.Mundo(f)
 assert code(w.buf)==a['wrp']and code(w.h.tobytes())==info['terreno']==a['alturas']
 assert np.array_equal(w.h,zona_alturas(info))
 localizar(w,info)
 assert code(w.carretera)==A['red']==a['red']
 return w

def indexar(w,nativo,r,met):
 orden=np.argsort(w.obj['ids'])
 ids=w.obj['ids'][orden];assert (ids[1:]>ids[:-1]).all()
 ajustes=read(T/nativo/'ajustes.json')
 mov={v['id']:v for v in ajustes}
 def actualizar(x):
  if isinstance(x,list):return [actualizar(q0)for q0 in x]
  if not isinstance(x,dict):return x
  m={k:actualizar(q0)for k,q0 in x.items()}
  if {'id','indice','path','matrix'}<=set(m):
   u=m['id'];j=int(orden[np.searchsorted(ids,u)])
   o=w.obj[j];assert o['ids']==u
   if u in mov:
    d=mov[u]
    assert m['path']==d.get('prevpath',d['path']) and np.array_equal(d['antes'],m['matrix'])
    m.update(path=d['path'],sha=d['sha'],matrix=d['matrix'])
    if 'raiz'in m:m['raiz']=d['raiz']
   assert w.n[o['model']]==m['path'] and np.array_equal(o['matrix'],np.asarray(m['matrix'],'f')),m.get('ref')
   # En una frontera exacta de 48 m usar el grupo nativo que almacena el objeto y su símbolo.
   h=int(np.searchsorted(w.limobj,j,side='right')-1)
   t=int(ens.orden[h]);previsto=int(ens.tile(o['matrix']))
   if t!=previsto:
    ix=np.asarray(o['matrix'][9::2],float)
    borde=np.array([t%256,t//256])
    assert np.all((borde*48<=ix)&(ix<=(borde+1)*48)) and (ix%48==0).any(),(u,ix,t,previsto)
    assert int(o['ids'])in w.grupo(h)['ids']
    if u>=19403997:
     from contraste_n import simbolos
     assert any(struct.unpack_from('<II',b)[1]==u for b in simbolos(w.trozo(h),w.grupo(h)))
   m.update(indice=j,modelo=int(o['model']),tesela=t)
  return m
 archivos={}
 previos=0
 for n,pin in M['indices'].items():
  assert sha(ANT/n)==pin
  v=actualizar(read(ANT/n));archivos[n]=sha(save(r/n,v));previos+=len(v)
 def fijar(z):
  for k,o in z.items():
   if k=='terreno':continue
   if isinstance(o,dict)and isinstance(o.get('registro'),str)and o['registro']in archivos:
    o['sha']=archivos[o['registro']]
 for k in ('registro','registros','entornos','solares','cuatro','exterior','entorno','capas_m01','reloj','kingisepp','modelos_kingisepp','calle_kingisepp','referencias_kingisepp','accesos_kingisepp','borde_patio','sustituciones','integrados','oficios','ambiente','viviendas','barrios','ajustes','ciudades'):
  if k in M:met[k]=actualizar(M[k])
 reg=read(T/nativo/'registro.json')
 assert reg==actualizar(reg)
 datos=reg+ajustes
 assert len(datos)==len({o['id']for o in datos})
 for x in datos:
  o=w.obj[x['indice']];assert o['ids']==x['id']and np.array_equal(o['matrix'],x['matrix'])and w.n[o['model']]==x['path']
 archivos[ADJ]=sha(save(r/ADJ,datos))
 edificios=[x for x in reg if 'salidas'in x]
 assert {v['k']for v in edificios}==set(MAYORES+VILLAS+list(PIEZAS))-{'P02','P12'}
 assert {v['k']for v in reg}==set(BLOQUE)
 assert set(mov)=={v['id']for v in ajustes if 'antes'in v and v['uso']=='trasplante'}
 assert ADJ not in M['indices']
 met.update(altas=len(reg),indices=archivos)
 met['nucleos']=dict(registro=ADJ,sha=archivos[ADJ],localidades=NOMBRES,edificios=len(edificios),detalle=collections.Counter(o['uso']for o in reg),reservas=[encargo(k).ficha()for k in SOL],equipos=[equipo(k)for k in EQUIPOS],trasplantes=len(ajustes),registros_previos=previos)
 esc=read(T/nativo/'seleccion.json')
 if 'ribera'in esc:met['nucleos'].update(ribera=esc['ribera'],placa=esc['placa'],linderos=esc['linderos'])
 fijar(met)
 h=actualizar(read(ANT/'Baltic-Hitos.json'))
 assert h['mapa']==MP and h['mundo']==WP
 h.update(mapa=met['mapa'],mundo=met['mundo'],estado=met['estado'],actualiza=MP,padre=MP,barrios=met['barrios'],ciudades=met['ciudades'],nucleos=met['nucleos'])
 fijar(h)
 save(r/'Baltic-Hitos.json',h)
 print('Referencias previas',previos,'objetos en la intervención',len(datos),flush=True)
def empaquetar(caja,nativo,piso):
 r=T/caja;assert r.parent==T and caja.startswith('entrega')
 r.mkdir(exist_ok=True,parents=True)
 file,info,wr=referencias(nativo)
 assert sha(file)==wr['wrp']and wr['red']==A['red'] and wr['vias']==A['vias'] and wr['nodos']==len(info['nodos']) and wr['alturas']==info['terreno']
 assert wr['objetos']==A['objetos']+len(info['nuevos'])
 assert sha(CFG/'config.bin')==M['config'] and sha(CFG/'config.cpp')==M['plantillas']==info['plantillas']
 assert MODS(info['nuevos']+info['cambios'])
 repo={WRP:file}
 suelo=read(T/piso/'capas.json');assert suelo['antes']==MP and suelo['union']>0
 for n,c in suelo['capas'].items():
  assert c['exterior']==0 and c['antes']==code(contenido(PBO,n))
  p=T/piso/'capas'/n
  assert sha(p)==c['despues'] and n not in repo and n.startswith('data/layers/')
  repo[n]=p
 save(r/'capas.json',suelo)
 pack.PINS,repoagua=fuentes_mapa(info);pack.ANT=M;pack.pbo_en=lambda base,n:repoagua.get(n,base/n)
 path=r/(NOMBRE+'.zip')
 if not path.exists():
  print('Empaquetando',path,flush=True)
  with zipfile.ZipFile(path,'x',zipfile.ZIP_DEFLATED,compresslevel=5)as z:pack.armar(z,repo,{},BASE)
 control={}
 files,todas=pack.auditar(path,repo,{},BASE,control)
 assert control[WORLD+'/'+WRP]==wr['wrp']and control[WORLD+'/'+q.NM]==M['malla']and control[WORLD+'/config.bin']==M['config']
 assert {n for n in files if files[n]!=M['archivos'][n]}=={PBO,*repoagua}
 extra=set()
 if repoagua:
  v=info['placa'];n=v['archivo'];piezas=(v,v['huerta'],v['margen'])
  extra={k['modelo']for k in piezas}
  assert len(extra)==3 and all(control[k['modelo']]==k['compiled']for k in piezas)
  assert files[n]==v['pbo']and todas[n]['conservados']==v['conservados']+len(extra)
  todas[n].update(antes=v['pbo_anterior'],conservados=v['conservados'],modificados=len(extra),recursos={Path(k['modelo']).name:k['compiled']for k in piezas})
 origen=read(ANT/'contenido.json')
 assert control.keys()==origen.keys()and {k for k in control if control[k]!=origen[k]}=={WORLD+'/'+v for v in repo}|extra
 if repoagua:assert all(origen[k['modelo']]==k['anterior']for k in piezas)
 assert not any(o['path']in control for o in info['nuevos']+info['cambios'])
 save(r/'contenido.json',control)
 print('Recursos',len(control),'incluidos, cambiados',len(repo)+len(extra),flush=True)
 met={k:M[k]for k in ('malla','malla_generada_con_mundo','malla_corresponde_a_este_mundo','malla_sin_regenerar','navegacion','mod','plantillas','config')}
 assert met['malla_sin_regenerar'] and not met['malla_corresponde_a_este_mundo']
 met.update(mundo=wr['wrp'],terreno=wr,unidad=NOMBRE,fecha='2026-12-21',estado='26 núcleos, 14 aldeas y 21 puntos de interés antes de San Petersburgo',actualiza=MP,padre=MP,paquete_origen=M['fichero'],mapa=sha(path),fichero=path.name,archivos=files,pbo=todas,bytes=path.stat().st_size,zip_releido=True,probado_en_servidor=False,probado_en_cliente=False)
 met['hierba']=dict(fase=piso,origen=MP,capas=sha(r/'capas.json'),archivos=len(suelo['capas']),solapes=suelo['union'])
 w=cargar_w(nativo)
 indexar(w,nativo,r,met)
 save(r/MAN,met)
 print('Candidato',met['mapa'],met['mundo'],met['bytes'],flush=True)
if __name__=='__main__':empaquetar(*sys.argv[1:])
