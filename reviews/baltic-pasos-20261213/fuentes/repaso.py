from sellar import *
from cotejar import gtris,original,xyz,comp
from colores import vista_web
import copy
water=P/'agua01'
beds=P/'cantos02'
class Colada(Visual):
 def __init__(self,index,files=None):
  changes={};batches=[]
  for a in read(water/'agua.json'):
   name=Path(a['name']).name
   raw=(water/'native/output'/name).read_bytes() if files is None else files[a['name']]
   assert hashlib.sha256(raw).hexdigest()==a['compiled']
   md=od.ODOL.from_bytes(raw,strict=True);assert not md.lod_errors
   t=trid(md.lods[-1] if index==0 else md.lods[0],np.array(a['pose']),index==0)
   changes[a['oid']]=t
  self.db=dbs[index].db.copy();self.extra=changes
  for a in read(beds/'lechos.json'):
   name=Path(a['name']).name
   raw=(beds/'native/output'/name).read_bytes() if files is None else files[a['name']]
   assert hashlib.sha256(raw).hexdigest()==a['compiled']
   md=od.ODOL.from_bytes(raw,strict=True);assert not md.lod_errors
   mat=np.array(a['pose'])
   tr=gtris(md.lods[-1] if index==0 else md.lods[0])+mat[3]
   batches.append((tr,a['oid']))
  self.replace=batches
 def local(self,key,x,z,r,ids=False):
  if key!='lechos':return super().local(key,x,z,r,ids)
  t,ix=super().local(key,x,z,r,True)
  for tri,oid in self.replace:
   sel=((tri[:,:,::2].min(1)<=[x+r,z+r])&(tri[:,:,::2].max(1)>=[x-r,z-r])).all(1)
   ok=ix!=oid
   t=np.concatenate([t[ok],tri[sel]]);ix=np.r_[ix[ok],np.full(sel.sum(),oid)]
  return (t,ix)if ids else t
def visit(k,g,dbactual):
 c,v=[d.local('laminas',*win[k])for d in dbactual]
 b=dbactual[0].local('lechos',*win[k])
 stats=metrics(k,g,(c,v,b));testsafe(k,g,(c,v,b))
 im=vista_web(dbactual[1],g,win[k],515);im.save(P/(k+'real.png'))
 for num,((w,w0),t,db) in enumerate(zip(stats,(c,v),dbactual)):
  new,into=sides(w,k);oldA,oldB=sides(w0,k)
  print('  cambio',num,'en reserva',round(w.symmetric_difference(w0).intersection(blocked(win[k])).area,7),'perdido',round(w0.difference(w).area,4))
  for d in [.25,.4,.6]:
   print(' ',d,any(p.intersection(oldA).area>1 and p.intersection(oldB).area>1 for p in components(w.buffer(-d))),end=' ')
  print()
if __name__=='__main__':
 dbactual=[Colada(i)for i in [0,1]]
 for k in ['LE','VR']:visit(k,np.load(P/(k+'g.npy')),dbactual)
