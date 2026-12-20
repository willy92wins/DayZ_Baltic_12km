from piezas import *
def distance(t,u):
 assert len(t)==len(u),(len(t),len(u))
 d,idx=cKDTree(u.mean(1)).query(t.mean(1))
 assert len(set(idx.tolist()))==len(t)
 e=np.linalg.norm(t[:,:,None,:]-u[idx][:,None,:,:],axis=3)
 return e.min(2).max()
def native():
 a=raw.copy();changes={}
 t,source=layers()
 for r in read(P/'final/models.json'):
  i=r['oid'];s=P/'final/native/output'/Path(r['name']).name
  assert sha(s)==r['compiled'] and hashlib.sha256(data(model(i))).hexdigest()==r['original']
  obj=od.ODOL.from_bytes(s.read_bytes(),strict=True)
  assert not obj.lod_errors and np.max(np.abs(xyz(obj.model_info.bounding_center)))<1.e-6
  decoded=materialize(obj,pose(i),model(i))
  delta={}
  for k in ('vista','agua','grava','gravaV'):
   key=k+'id';hit=a[key]==i
   expected=np.vstack([a[k][hit],source[i] if k.startswith('grava') else patches.get(i,np.empty((0,3,3)))])
   delta[k]=float(distance(decoded[k],expected))
   assert delta[k]<.00003,(i,k,delta[k])
   a[k]=np.vstack([a[k][~hit],decoded[k]])
   a[key]=np.r_[a[key][~hit],np.full(len(decoded[k]),i)]
  print(i,len(decoded['grava']),max(delta.values()))
  changes[i]=dict(distancia=delta,triangulos={k:len(u)for k,u in decoded.items()})
 save(P/'real.json',changes)
 np.savez(P/'real.npz',**a)
if __name__=='__main__':native()
