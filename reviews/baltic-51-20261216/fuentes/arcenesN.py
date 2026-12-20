from ayudaN7 import *
sholders={'COMUNA':[*range(19399028,19399035),19399036],'A12W':list(range(19398380,19398385)),'A12E':[19398358]}
def plan(k):
 x,z,L=parcelas[k];ids=sholders[k]
 b={'COMUNA':.517,'A12E':.563,'A12W':.598}[k]
 d=obra(k,round(L/.136))
 t=shell0(k,d,fields(k,d),b)
 tree=cKDTree([pos(i)[::2]for i in ids])
 dist,idx=tree.query(t.mean(1)[:,::2])
 mx=0.
 print(k,len(t),'alcance',round(dist.max(),2))
 for j,i in enumerate(ids):
  q=t[idx==j]
  if not len(q):continue
  rn=q-pos(i)
  l=odol(i).lods[1]
  count=len(l.named_selections)
  print(i,len(q),count,len(q)+count,round(np.abs(rn).max(),2))
  assert len(q)+count<4089
  target=D/'Napa'/f'{i}.npy'
  if not target.is_file():
   with target.open('xb') as f:np.save(f,q)
  else:assert np.array_equal(q,np.load(target))
if __name__=='__main__':
 aplicar()
 for k in sholders:plan(k)
