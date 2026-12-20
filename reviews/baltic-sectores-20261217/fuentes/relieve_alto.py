from pliussa_alto import *
from ahorro import cabecera
def perfil(root):
 src=D/'cauces3'/WRP.name;dst=root/WRP.name;meta=read(D/'cauces3/wrp.json')
 assert meta['wrp']==sha(src)=='2ddab3b0e4a27353047b4425f6dfc2ad1716781e8569115e0b57bb78d4796cb9'
 prev=np.load(D/'cauces7/altura_prueba.npy');final=np.load(D/'p_alto/altura_prueba.npy')
 assert code(prev.tobytes())==meta['alturas']and code(final.tobytes())==read(D/'p_alto/puntos.json')['alturas']
 changed=prev!=final;rows=np.argwhere(changed);q=np.c_[rows[:,1]*6,N-rows[:,0]*6]
 assert np.all((q[:,0]>5900)&(q[:,0]<6042)&(q[:,1]>1315)&(q[:,1]<1464))
 d=cKDTree(q)
 proteccion={}
 for k in ('humedal','reserva','apoyos','navegable','tren','firme','isla'):
  x=np.argwhere(campo[k]);p=np.c_[x[:,1]*6,N-x[:,0]*6]
  proteccion[k]=float(d.query(p)[0].min())
  assert proteccion[k]>10. and not(campo[k]&changed).any()
 o=Vuelta()
 def control(p):
  assert len(p)>0 and np.array_equal(suelo(p,prev),suelo(p,final))
  return dict(n=len(p),minimo=d.query(p)[0].min())
 plantas=control(o.plantas[:,::2]);palos=control(o.pies[:,::2]);rocas=control(o.quietos)
 sendas=control(np.vstack([equi(p,.16)for p in caminos().values()]))
 a=read(real/'J1/reparto5.json');y=read(real/'J1/llegadas5.json')
 assert len(a)==74 and len(y)==14
 solares=control(np.asarray([l['p']for e in a for l in [e,*e['variantes']]]))
 accesos=control(np.vstack([equi(np.array(p),.16)for p in [v['tramo']for v in a if v.get('clase')!='lancha']+[z['p']for z in y.values()]]))
 assert min(solares['minimo'],accesos['minimo'],sendas['minimo'])>11.
 v=dict(nodos=len(rows),xz=q,previo=prev[changed],actual=final[changed],maximo=abs(final-prev).max(),zonas_protegidas=0,distancia_m=proteccion,plantas=plantas,anclajes=palos,rocas=rocas,sendas=sendas,solares=solares,accesos=accesos)
 print(v['nodos'],v['maximo'],proteccion,plantas,rocas,sendas,solares,accesos,flush=True)
 root.mkdir(exist_ok=True)
 ini,sc,cut=cabecera(src);assert np.array_equal(sc['heights'],prev)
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
