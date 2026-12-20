from calidadN import *
def limites(t):
 edges=np.sort(np.vstack([t[:,[a,b]]for a,b in [(0,1),(1,2),(2,0)]]),axis=1)
 l,n=np.unique(edges,axis=0,return_counts=True)
 assert max(n)<=2
 return l[n==1]
def alternativas(p,t,fijo,large):
 x=p[:,::2]
 dic=collections.defaultdict(set)
 for a,b,c in t.tolist():
  dic[a].update([b,c]);dic[b].update([a,c]);dic[c].update([a,b])
 kinds=collections.defaultdict(list)
 for v,r in dic.items():
  if v in fijo or len(r)>10:continue
  kinds[len(r)].append((v,sorted(r)))
 tree=cKDTree(x)
 out=[];signs=[]
 for count,rows in kinds.items():
  u=np.array([v[0]for v in rows]);r=np.array([v[1]for v in rows])
  d=x[r]-x[u,None];inds=np.argsort(np.arctan2(d[:,:,1],d[:,:,0]),axis=1)
  ring=np.take_along_axis(r,inds,axis=1)
  poly=sh.polygons(x[ring])
  assert sh.is_valid(poly).all()
  parts,owner=sh.get_parts(sh.constrained_delaunay_triangles(poly),return_index=True)
  coords=sh.get_coordinates(parts).reshape(-1,4,2)[:,:3]
  dist,ix=tree.query(coords)
  assert dist.max()<.000001 and len(parts)==len(u)*(count-2)
  length=np.max(np.linalg.norm(coords-np.roll(coords,1,axis=1),axis=2),axis=1)
  bad=np.unique(owner[(length>large)|(sh.area(parts)<.064*length*length)])
  ok=~np.isin(owner,bad)
  if ok.any():out.append(ix[ok]);signs.append(u[owner][ok])
 if not out:return None,None,dic
 return np.vstack(out),np.hstack(signs),dic
def bound(old,new):
 A=sh.polygons(old[:,:,::2]);B=sh.polygons(new[:,:,::2])
 i,j=sh.STRtree(A).query(B)
 # Descartar contactos por una sola arista y recortes de área nula antes de extraer alturas.
 tr=sh.intersection(A[j],B[i])
 use=sh.area(tr)>1.e-9
 pts,k=sh.get_coordinates(tr[use],return_index=True)
 lev=lineal(old[j[use][k]],pts)-lineal(new[i[use][k]],pts)
 meas=np.zeros(len(new));np.maximum.at(meas,i[use][k],np.abs(lev))
 return meas
def reduce(a,tol,large):
 p,ix=np.unique(a.reshape(-1,3),axis=0,return_inverse=True)
 t=ix.reshape(-1,3);l=limites(t);fijo=set(l.ravel())
 for j in range(7):
  b,v,lookup=alternativas(p,t,fijo,large)
  if b is None:break
  dif=bound(a,p[b])
  err=np.zeros(len(p));np.maximum.at(err,v,dif)
  ids=np.unique(v)
  order=ids[np.argsort(err[ids])]
  chosen=set();prohibited=set()
  for m in order:
   if err[m]>tol:break
   if m in prohibited:continue
   chosen.add(m);prohibited.update(lookup[m])
  if not chosen:break
  mask=list(chosen)
  t=np.vstack([t[~np.isin(t,mask).any(1)],b[np.isin(v,mask)]])
  assert np.array_equal(l,limites(t))
  if len(chosen)<4:break
 b=p[t]
 P=sh.polygons(a[:,:,::2]);Q=sh.polygons(b[:,:,::2])
 assert abs(sh.area(P).sum()-sh.area(Q).sum())<1.e-6
 delta=bound(a,b)
 assert np.max(delta)<=tol+.00001
 return b,float(delta.max())
def do(i):
 q=D/'Napa'/f'{i}.npy';a=np.load(q)
 su=i==19400239
 tol=.0084 if su else .019 if i in nuevas['COMUNA']else .024
 size=.79 if su else 2.26
 b,t=reduce(a,tol,size)
 print(i,len(a),len(b),round(t,5),flush=True)
 f=D/'Nfino'/q.name
 if not f.exists():
  with f.open('xb') as z:np.save(z,b)
 else:assert np.array_equal(b,np.load(f))
 save(f.with_suffix('.json'),dict(id=i,origen=sha(q),destino=sha(f),antes=len(a),ahora=len(b),maximo_m=t))
if __name__=='__main__':
 fijar();(D/'Nfino').mkdir(exist_ok=True)
 for i in [19400239,19399028,19398358,*[j for j in ext if j not in (19399028,19398358)]]:
  if not (D/'Nfino'/f'{i}.json').exists():do(i)
