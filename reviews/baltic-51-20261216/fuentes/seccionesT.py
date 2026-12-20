from seccionesS import *
from tLeer import nuevaT,cerca,programaK,T,pasosT
pro=T/'perfiles'
def build():
 doc=read(T/'Baltic-Riberas51.json')
 zones=read(S/'perfiles/indice.json')['zonas']
 assert doc['mundo']==sha(T/'baltic_trial.wrp')and doc['control_final']==sha(T/'orillasT.json')
 assert doc['padre']==A['mapa']==read(S/'perfiles/indice.json')['base']
 pro.mkdir(exist_ok=True,parents=True)
 nuevos=[*pasosT,16826258,16826259]
 for i in nuevos:
  p=doc['modelos_leidos'][str(i)]
  assert p['despues']==sha(T/'native/output'/Path(nombre(i)).name)
 programaK()
 out=[]
 for r in zones:
  k=r['id'];file=pro/(k+'.json')
  if k not in ('KR','KUREYA','ZHEL','ZEST','ZT','SABA'):
   x,z=r['x'],r['z']
   for i in nuevos:
    assert not len(clipped(np.vstack(nuevaT(i)),x,z,r['side']/2+1.)),(k,i)
   enlace(S/'perfiles'/file.name,file);out.append(r);continue
  if file.exists():
   rec=read(file)
   out.append({f:v for f,v in rec.items()if f not in ('g0','g1')})
   continue
  x,y,L,n=r['x'],r['z'],r['side'],r['n']
  ground[:]=h0
  ids0=cerca(x,y,.51*L+.6)
  if k!='ZT':ids0.extend(incluye('KUREYA' if k=='KR' else k))
  a=scene(x,y,L,n,original,ids0)
  cambios()
  b=scene(x,y,L,n,nuevaT,ids0)
  assert np.array_equal(a['x'],b['x']) and np.array_equal(a['z'],b['z'])
  baseH=np.floor(min(a['h'].min(),b['h'].min()))
  params=decide(k,a,b,L)
  assert params['antes']>0 and params['ahora']>0
  o,p=encode(a,baseH);q,after=encode(b,baseH)
  rec=dict(id=k,title=r['title'],x=x,z=y,side=L,n=n,base=float(baseH),old=p,new=after,**params)
  out.append(rec)
  save(file,dict(**rec,g0=o,g1=q))
  print(k,params['variacion'],round((len(o)+len(q))/1024),flush=True)
 assert len(out)==34
 save(pro/'indice.json',dict(paquete=doc['mapa'],base=A['mapa'],zonas=out))
if __name__=='__main__':build()
