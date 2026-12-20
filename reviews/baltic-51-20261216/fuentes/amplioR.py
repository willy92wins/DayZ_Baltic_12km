from censoR import *
fold=D/'anilloR'
def discos():
 ids=set()
 for k,(x,z,l)in zonesR.items():ids.update(zones(x,z,l*.5+14.))
 return ids-set(catalog)
def guardar():
 fold.mkdir(exist_ok=True)
 full=discos();rows={}
 print(len(full),'cercanos')
 for i in sorted(full):
  f=fold/(str(i)+'.npz')
  if not f.exists():
   b=odol(i)
   assert not b.lod_errors
   ss=geom(i,b)
   np.savez(f,*ss)
  with np.load(f)as a:
   ts=[a[k]for k in a.files if len(a[k])]
   if not ts:continue
   pts=np.vstack(ts)[:,:,::2]
   m=[k for k,(x,z,l)in zonesR.items()if len(clipped(np.vstack(ts),x,z,l*.5+13.))]
   if m:rows[str(i)]=dict(id=i,modelo=model(i),sha=code(data(model(i))),fichero=sha(f),usar=m)
 save(fold/'informe.json',rows)
 print('Solapes',len(rows),flush=True)
def abrigo():
 return {int(i):r for i,r in read(fold/'informe.json').items()}
@lru_cache(None)
def vecinosR(k):
 x,z,L=zonesR[k]
 return list(set([i for i,v in abrigo().items()if k in v['usar']]+list(extra(x,z,L+24.))+list(newIds if k in ('GIRO25','AL25','BA25')else [])))
@lru_cache(140)
def complemento(i):
 if i in catalog:return actual(i)
 f=fold/(str(i)+'.npz')
 assert sha(f)==abrigo()[i]['fichero']
 with np.load(f)as a:return [a[k]for k in a.files]
def cuadro(k,st=.085,plus=8.,fn=complemento):
 x,z,L=zonesR[k];q=L+2*plus;n=int(np.ceil(q/st))
 return scene(x,z,q,n,fn,vecinosR(k))
def test():
 cambiar(bajo)
 old=read(D/'censoR.json')
 agg={}
 for k in zonesR:
  if not any(k in v['usar']for v in abrigo().values()):continue
  d=cuadro(k,.071 if k!='GIRO25'else .09,6.)
  a=defects(d,k);agg[k]=a
  if old[k]!=a:print(k,a['angulos'][:1],a['talud_m2'],a['expuesto'][:2],a['borde_m'])
 save(fold/'completo.json',agg)
if __name__=='__main__':guardar();test()
