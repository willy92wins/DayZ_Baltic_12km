"""Mapa de prueba autónomo de los once encargos. Conservar los 26 PBO anteriores y el interior no editado del mundo."""
from fusion_o import *
import paquete20 as pack
from datetime import date
ADJ='registro_once.json'
def indexar(w,nativo,r,met):
 orden=np.argsort(w.obj['ids'])
 ids=w.obj['ids'][orden];assert (ids[1:]>ids[:-1]).all()
 assert not read(nativo/'ajustes.json')
 def actualizar(x):
  if isinstance(x,list):return [actualizar(q0)for q0 in x]
  if not isinstance(x,dict):return x
  m={k:actualizar(q0)for k,q0 in x.items()}
  if {'id','indice','path','matrix'}<=set(m):
   u=m['id'];j=int(orden[np.searchsorted(ids,u)])
   o=w.obj[j];assert o['ids']==u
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
 for k in ('registro','registros','entornos','solares','cuatro','exterior','entorno','capas_m01','reloj','kingisepp','modelos_kingisepp','calle_kingisepp','referencias_kingisepp','accesos_kingisepp','borde_patio','sustituciones','integrados','oficios','ambiente','viviendas','barrios','ajustes','ciudades','nucleos'):
  if k in M:met[k]=actualizar(M[k])
 docs=read(nativo/'once.json')
 assert docs['mundo']==met['mundo']and docs['antes']==WP
 reg=docs['nuevos']
 assert len(reg)==11 and reg==actualizar(reg)
 for d in reg:
  assert w.obj[d['indice']]['ids']==d['id'] and d['clase'].lower()==clase(d['ref']).lower()
 assert ADJ not in M['indices']
 archivos[ADJ]=sha(guardar(r/ADJ,reg))
 met.update(altas=len(reg),indices=archivos)
 met['once']=dict(registro=ADJ,sha=archivos[ADJ],edificios=9,exteriores=2,encargos=REFS,plantillas=read(E/'parcelas.json')['plantillas'],conservados=docs['conservados'])
 met['integrados']=M['integrados']+REFS
 assert len(set(met['integrados']))==23
 fijar(met)
 h=actualizar(read(ANT/'Baltic-Hitos.json'))
 assert h['mapa']==MP and h['mundo']==WP
 h.update(mapa=met['mapa'],mundo=met['mundo'],estado=met['estado'],actualiza=MP,padre=MP,integrados=met['integrados'],once=met['once'],barrios=met['barrios'],ciudades=met['ciudades'],nucleos=met['nucleos'])
 fijar(h)
 guardar(r/'Baltic-Hitos.json',h)
 print('Referencias previas',previos,'objetos en la intervención',len(reg),flush=True)
def lote(caja):
 assert re.fullmatch('entrega[0-9]{2}',caja)
 return T/caja
def archivos():
 rutas={n:original(n) for n in M['archivos']}
 pins=dict(M['archivos'])
 for k in REFS:
  o=dato(k);n=pref(k)+'.pbo'
  assert n not in pins
  rutas[n]=carpeta(k)/n
  pins[n]=o['pbo']
 assert len(pins)==len(set(n.lower()for n in pins))==38
 return rutas,pins
def construir(caja,caso,piso):
 r=lote(caja);nativo=area(caso)
 w=final(caso)
 wr=read(nativo/'wrp.json')
 r.mkdir(exist_ok=True,parents=True)
 cfg=read(E/'requisitos.json')
 repo={WRP:nativo/'final'/WRP,'config.bin':CFG/'config.bin'}
 assert cfg['config']==sha(repo['config.bin']) and cfg['plantillas']==sha(CFG/'config.cpp')
 assert re.fullmatch('pisos[0-9]{2}',piso)
 suelo=read(T/piso/'capas.json');dentro=read(T/piso/'pisos.json')
 assert suelo['antes']==dentro['padre']==MP and suelo['union']>0 and dentro['capas']==sha(T/piso/'capas.json')
 assert len(dentro['cobertura'])==46 and all(n and not resto for n,mx,resto in dentro['cobertura'].values())
 with original(PBO).open('rb') as fb:
  for n,c in suelo['capas'].items():
   assert n not in repo and n.startswith('data/layers/') and n.endswith('.paa') and not c['exterior']
   assert c['antes']==code(q.get(fb,tabla(PBO)[n]))
   repo[n]=T/piso/'capas'/n
   assert sha(repo[n])==c['despues']
 guardar(r/'capas.json',suelo)
 guardar(r/'pisos.json',dentro)
 rutas,pins=archivos()
 pack.ANT=M;pack.PINS=pins;pack.pbo_en=lambda base,n:rutas[n]
 path=r/(NOM+'.zip')
 if not path.exists():
  print('Empaquetando',path,flush=True)
  with zipfile.ZipFile(path,'x',zipfile.ZIP_DEFLATED,compresslevel=5,allowZip64=True)as z:pack.armar(z,repo,{},T)
 ctrl={};files,todas=pack.auditar(path,repo,{},T,ctrl)
 assert len(files)==38 and {k for k in files if files[k]!=pins[k]}=={PBO}
 origen=read(ANT/'contenido.json')
 assert ctrl[WORLD+'/'+WRP]==wr['wrp']and ctrl[WORLD+'/'+q.NM]==M['malla']and ctrl[WORLD+'/config.bin']==cfg['config']
 assert set(origen)<set(ctrl)and {k for k in origen if ctrl[k]!=origen[k]}=={WORLD+'/'+v for v in repo}
 aportados={}
 for k in REFS:
  d=dato(k);n=pref(k)+'.pbo'
  assert d['pbo']==files[n]
  aportados.update({pref(k)+'/'+v:pin for v,pin in d['compilados'].items()})
  todas[n].update(antes=None,conservados=0,agregados=list(d['compilados']),origen=d['zip'])
  guardar(r/'modelos'/(k+'.json'),d)
 assert {n:ctrl[n]for n in ctrl if n not in origen}==aportados
 guardar(r/'contenido.json',ctrl)
 print('Recursos',len(ctrl),'incorporados',len(aportados),'anteriores cambiados',len(repo),flush=True)
 met={k:M[k]for k in ('malla','malla_generada_con_mundo','malla_corresponde_a_este_mundo','malla_sin_regenerar','navegacion','mod','hierba')}
 assert met['malla_sin_regenerar'] and not met['malla_corresponde_a_este_mundo']
 met.update(mundo=wr['wrp'],terreno=wr,unidad=NOM,fecha=date.today().isoformat(),estado='Nueve edificios, una báscula para carros de grano y un colmenar',actualiza=MP,padre=MP,paquete_origen=M['fichero'],mapa=sha(path),fichero=path.name,archivos=files,pbo=todas,bytes=path.stat().st_size,zip_releido=True,probado_en_servidor=False,probado_en_cliente=False,plantillas=cfg['plantillas'],config=cfg['config'])
 met['hierba']=dict(fase=piso,origen=MP,capas=sha(r/'capas.json'),pisos=sha(r/'pisos.json'),archivos=len(suelo['capas']),solapes=suelo['union'])
 indexar(w,nativo,r,met)
 guardar(r/MAN,met)
 print('Mapa de prueba',met['mapa'],met['mundo'],met['bytes'],flush=True)
if __name__=='__main__':construir(*sys.argv[1:])
