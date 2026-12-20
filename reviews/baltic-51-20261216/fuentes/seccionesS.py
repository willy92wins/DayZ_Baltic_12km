from sOrillasODOL import *
from seccionesR import decide,encode,h0
from verRiosR import incluye
pro=S/'perfiles'
@lru_cache(120)
def original(i):
 if i in catalog:return prim(i)
 if i in abrigo():return complemento(i)
 if str(i)in cubre():return prev(i)
 return tablaS(i)
def build():
 doc=read(S/'Baltic-Riberas51.json')
 zones=read(root/'perfiles/indice.json')['zonas']
 assert doc['mundo']==sha(S/'baltic_trial.wrp')and doc['control_final']==sha(S/'orillasS.json')
 assert doc['padre']==A['mapa']==read(root/'perfiles/indice.json')['base']
 for i,p in ed.items():
  r=doc['modelos_leidos'][str(i)]
  assert r['despues']==sha(S/'native/output'/Path(nombre(i)).name)
  assert r['antes']==code(data(model(i)))
  assert sha(p)==sha(S/'geo'/p.name)
 pro.mkdir(exist_ok=True,parents=True)
 guias=['ZHEL','ZEST','T102','T104','T101','SUYDA','SABA','TOS1','ORE3','ORE4','LY3','MGAS','VRUDA']
 focos=[('LYC','Lyuta · Cauce entre dos curvas',3159.,4138.,58.,760),('ZT','Zhelcha · Brazo inferior',1409.,1126.,53.,720),('TI','Tigoda · Remanso norte',11276.,6555.5,40.,680),('MGC','Mgá · Lengua oriental',11132.,8727.,28.,540),('VCA','Vruda · Borde exterior',5111.,5814.,22.,480),('SU','Suyda · Paso completo',8431.,7560.,44.,680)]
 z={v['id']:v for v in zones}
 for k,name,x,y,L,n in focos:
  z[k]=dict(id=k,title=name,x=x,z=y,side=L,n=n)
 out=[]
 for k,r in z.items():
  file=pro/(k+'.json')
  if k not in guias and k not in [f[0]for f in focos]:
   assert not any(i in ed for i in otrosS(r['x'],r['z'],r['side']/2+1.)),k
   enlace(root/'perfiles'/file.name,file);out.append(r);continue
  if file.exists():
   rec=read(file)
   out.append({f:v for f,v in rec.items()if f not in ('g0','g1')})
   continue
  x,y,L,n=r['x'],r['z'],r['side'],r['n']
  ground[:]=h0
  ids0=otrosS(x,y,.51*L+.6)
  if k in guias:ids0.extend(incluye(k))
  a=scene(x,y,L,n,original,ids0)
  cambios()
  b=scene(x,y,L,n,orilla,ids0)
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
