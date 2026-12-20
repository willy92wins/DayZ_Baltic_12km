from excavar import *
from dibujo import show
def gaps(k,g,db,tag=True):
 a=db.visible;origdb=dbs[a];x,z,r=win[k]
 t,b=crop(k,db);t0,b0=crop(k,origdb)
 bound=sh.box(x-r+4,z-r+4,x+r-4,z+r-4);errors={}
 for typ,v in [('hoja',t),('pie',b)]:
  if not len(v):continue
  q=exterior(v,bound,.065)
  if typ=='hoja':
   ch=heights(t,q)-np.maximum(suelo(g,*q.T),heights(b,q))
   old=heights(t0,q)-np.maximum(suelo(grid,*q.T),heights(b0,q))
  else:
   ch=heights(b,q)-suelo(g,*q.T)
   old=heights(b0,q)-suelo(grid,*q.T)
  bad=ch>np.maximum(.003,old+.003)
  errors[typ]=dict(n=int(bad.sum()),max=float(np.maximum(0,(ch-np.maximum(0,old))).max(initial=0)))
  if bad.any() and tag:
   print(typ,a,'fallos',bad.sum(),round(ch[bad].max(),4),'zonas',[(int(x),int(sum(bad&(q[:,0]//3==x//3))))for x in np.unique(q[bad,0]//3)*3][:20])
   ok=bad&(ch>.03)
   if ok.any():print('  muestras',np.c_[q[ok],ch[ok]][::max(1,ok.sum()//5)][:6].round(2).tolist())
 return errors
def checksu(g):
 for db in dbs:print(gaps('SU',g,db))
 from dibujo import plan
 q=plan(dbs[1],g,8430,7563,30,576)
 q.save(P/'su0.png')
if __name__=='__main__':
 checksu(np.load(P/'su0.npy'))
 for k in ('LE','SA'):
  for db in dbs:print(k,gaps(k,np.load(P/(k+'1.npy')),db))
