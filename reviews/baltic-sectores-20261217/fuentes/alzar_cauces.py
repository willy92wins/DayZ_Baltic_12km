from tallar_sur import *
from ahorro import cabecera
def consolidar():
 final=tfin.copy()
 for k in (s13,s14):
  patch=np.load(D/'cauces1'/(k+'-fuente.npz'));ix=patch['idx']
  assert np.all(tfin.ravel()[ix]==final.ravel()[ix])
  final.ravel()[ix]=patch['z']
 return final
def controles(final):
 changed=tfin!=final
 par=np.argwhere(changed)
 pts=np.c_[6*par[:,1],N-6*par[:,0]]
 for k in ('humedal','reserva','apoyos','navegable','tren','firme','isla'):
  assert not campo[k][changed].any(),k
 lotes=read(D/'D1/reparto4.json');rutas=read(D/'D1/llegadas4.json')
 propuestas=[p for l in lotes for p in (l,*l['variantes'])]
 q=np.array([p['p']for p in propuestas])
 d=cKDTree(pts)
 assert len(propuestas)==222 and len(rutas)==14
 destinos=np.min(d.query(q)[0])
 assert destinos>8 and np.array_equal(suelo(q,final),suelo(q,tfin))
 # El punto de referencia P23 queda en el vértice plano contiguo a la intervención. Comprobar la entrada y el borde en su posición real.
 u=next(x for x in lotes if x['id']=='P23');pl=Plano(np.load(D/'cauces1/S13d-fuente.npz')['v'])
 centro=pl.dist(np.asarray(u['p'])[None,:],30).item()
 entorno=pl.dist(equi(np.array(u['tramo']),.09),30).min()
 assert centro>12 and entorno>12
 plan=[np.array(p['p']) for p in rutas.values()]+[np.asarray(l['tramo']) for l in lotes if len(l.get('tramo')or [])>1]
 arr=np.vstack([equi(p,.32)for p in plan])
 acceso=np.min(d.query(arr)[0]);assert np.array_equal(suelo(arr,final),suelo(arr,tfin))
 rutas=caminos();assert len(rutas)==108
 def delta(v):
  a=abs(suelo(v,tfin)-suelo(v,final));return float(np.max(a,initial=0))
 sin_puente=[];cruces=[];plantas=[];orilla=[]
 for k,v in rutas.items():
  p=equi(v,.162)
  if min(d.query(p)[0])>=9.:continue
  if k not in (s13,s14):
   print(k,'itinerario',delta(p));sin_puente.append(delta(p));continue
  o=Curso(k);bloq,test=restringir(o)
  assert not changed.ravel()[bloq].any() and delta(test)<.00001
  tr=~sh.contains_xy(o.tablero,p[:,0],p[:,1])
  cruces.append(dict(id=k,cambio_en_acceso=delta(p[tr]),cambio_en_apoyo=delta(o.pies[:,::2]),cambio_bajo_tablero=delta(p[~tr])))
  plantas.append(delta(o.plantas[:,::2]))
  orilla.append(o.pies[:,::2])
 assert max(sin_puente+plantas+[0.])<.00001 and len(cruces)==2
 assert all(s['cambio_en_acceso']<.00001 and s['cambio_en_apoyo']==0 for s in cruces)
 out=dict(itinerarios=108,con_paso=cruces,nodos=len(pts),xz=pts,previo=tfin[changed],actual=final[changed],maximo=abs(final-tfin).max(),zonas_protegidas=0,propuestas=len(q),llegadas=14,distancia_min_solar=destinos,distancia_acceso=acceso,vegetacion_y=plantas,P23_m=centro,P23_tramo_m=entorno)
 print('Controles',cruces,'propuestas y accesos',destinos,acceso,flush=True)
 return out
def reelevacion(root):
 root.mkdir(parents=True,exist_ok=True)
 src=D/'D1'/WRP.name;dst=root/WRP.name;meta=read(D/'D1/wrp.json')
 assert meta['wrp']==sha(src)=='b8ef26fe7bdfdda0d6aac1f8b875bdeb0fc10d1d51be71465bb09e35816a3d81'
 final=consolidar();v=controles(final)
 ini,sc,cut=cabecera(src);assert np.array_equal(sc['heights'],tfin)
 bloque=lzokay.compress(final[::-1].tobytes());assert lzokay.decompress(bloque,final.nbytes)==final[::-1].tobytes()
 inicio=b''.join({**sc['sections'],'height':bloque}.values())
 if not dst.exists():
  with src.open('rb') as f,dst.open('xb') as g:
   g.write(inicio);f.seek(cut);shutil.copyfileobj(f,g,4<<20)
 a,st,end=cabecera(dst)
 assert np.array_equal(st['heights'],final) and end==len(inicio)
 assert st['offset']==sc['offset']+end-cut and a[:end]==inicio
 # Todo lo que sigue a la matriz de cotas, incluida la tabla completa de objetos, queda idéntico.
 check=hashlib.sha256()
 with src.open('rb')as f,dst.open('rb')as g:
  f.seek(cut);g.seek(end)
  while (b:=f.read(4<<20)):
   assert g.read(len(b))==b;check.update(b)
  assert g.read()==b''
 assert st['names']==sc['names'] and st['materials']==sc['materials']
 v.update(padre=meta['wrp'],cola=check.hexdigest(),despues=sha(dst))
 meta.update(wrp=v['despues'],offset=st['offset'],nodos=int(np.count_nonzero(h!=final)),alturas=code(final.tobytes()),bytes=dst.stat().st_size)
 save(root/'wrp.json',meta);save(root/'control_terreno.json',v)
 if not(root/'altura_prueba.npy').exists():np.save(root/'altura_prueba.npy',final)
 assert np.array_equal(np.load(root/'altura_prueba.npy'),st['heights'])
 print(meta['wrp'],meta['nodos'],meta['bytes'])
if __name__=='__main__':reelevacion(D/sys.argv[1])
