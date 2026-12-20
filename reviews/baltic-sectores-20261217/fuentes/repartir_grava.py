from abanico import *
from territorio_detalle import hidrografia
def unir(p,a,b):
 # Conservar todos los vértices del anillo e interpolar la cinta entre bocas. El eje nunca invade las rodadas.
 ni=np.maximum(1,np.ceil(leng(np.diff(p,axis=0))/3.)).astype(int)
 p=np.vstack([np.linspace(u,v,j,endpoint=False)for (u,v),j in zip(pairwise(p),ni)]+[p[-1:]])
 q=p[:,::2];d=unit(np.diff(q,axis=0));s=cum(q)
 nr=unit((np.array(a['p'][0])-p[0])[::2])
 sig=np.sign(cruza(d[0],nr))
 st=np.vstack([nr,sig*perp(orientar(p)),unit((np.array(b['p'][0])-p[-1])[::2])])
 assert min(np.min(cruza(d,st[:-1])*sig),np.min(cruza(d,st[1:])*sig))>.77
 normal=ff.x3(st,np.zeros(len(st)))
 def blend(u):
  v=np.clip(1.-u/5.,0.,1.);return v*v*(3.-2.*v)
 f=blend(s);g=blend(s[-1]-s);mid=1.-f-g
 assert min(mid)>=-1.e-7
 w=mid*(.184+.024*np.sin(.25*q[:,0]+.39*q[:,1]))+a['ancho']*f+b['ancho']*g
 r=p.copy();r[:,1]-=.004
 crown=p+w[:,None]*normal-.018*mid[:,None]*ff.UP
 pie=crown+(.88+.082*mid[:,None])*normal-.44*ff.UP
 anchor=crown-ff.UP*np.maximum(.85,p[:,1]-suelo(q,tfin)+.44)[:,None]
 for k,end0 in [(0,a),(-1,b)]:
  assert np.max(abs(p[k]-np.array(arr[end0['otros']]['p'][0])))<.0001
  assert leng(crown[k]-end0['p'][0])<.0001 and leng(pie[k]-end0['p'][1])<.0001
  crown[k],pie[k],anchor[k]=np.asarray(end0['p'])
 # Comprobación de pliegues, material de borde y caída al terreno con la malla de contacto inmóvil.
 cot=suelo(pie[:,::2],tfin);espesor=pie[:,1]-cot
 for i in [r,crown,pie]:assert sh.LineString(i[:,::2]).is_simple
 for prim,seg in [(r,crown),(crown,pie)]:
  assert (cruza(np.diff(prim[:,::2],axis=0),(seg-prim)[:-1,::2])*sig>.0001).all()
  assert (cruza(np.diff(seg[:,::2],axis=0),(seg-prim)[1:,::2])*sig>.0001).all()
 return np.stack([r,crown,pie,anchor],1),normal,espesor
def nueva(lod,dato,normal,org):
 # UV en la misma fase que el árido adyacente. El pie inferior vuelve al punto enterrado del borde de la calzada.
 tr=[];P=dato-org
 for j in [0,1,2]:
  o=P[:,j:j+2].reshape(-1,3)
  uv=(o[:,::2]+np.remainder(org[::2],2.))*.5
  idx=len(lod.faces);dst=len(lod.points)
  faces=[f for k in range(0,len(o)-2,2)for f in [(k,k+1,k+2),(k+1,k+3,k+2)]]
  # El sentido de la cara interior es el opuesto al de las dos fajas superiores.
  ff.block(lod,o,faces,ff.GRAVEL,uv,orient=(-ff.UP if j==2 else ff.UP))
  start=len(lod.facenormals)
  for n in normal:
   for z in range(j,j+2):
    nv=ff.UP+np.array([.01,.115,.56,.67])[z]*n
    if j==2:nv=unit(n-.17*ff.UP)
    lod.facenormals.append(tuple(-unit(nv)))
  for face in lod.faces[idx:]:
   t=vertex(lod,face);vec=unit(np.cross(t[1]-t[0],t[2]-t[0]))
   assert (vec[1]<-.21 if j<2 else vec[1]>.10),vec
   for v in face.vertices:
    n=v.point_index-dst
    v.normal_index=n+start
    assert 0<=n<len(o)
   tr.append(t)
 return np.array(tr)
def medir(grupos):
 pista=Plano(fisico());wet=hidrografia()
 allr=[];span=[];cruces=[];agua=[]
 for n,gr in grupos.items():
  faces=[]
  for p,a,b in gr:
   dato,norm,es=unir(p,a,b)
   allr.append(dato);span.extend(es)
   v=dato[:,:3,::2]
   faces.extend([sh.Polygon(np.vstack([v[k],v[k+1,::-1]]))for k in range(len(v)-1)])
  assert all(t.is_valid for t in faces),n
  solape=sum(s.area for s in faces)-sh.union_all(faces).area
  assert solape<.001,(n,solape)
  plan=sh.union_all(faces)
  for k in pista.tree.query(plan,predicate='intersects'):
   g=plan.intersection(pista.pol[k])
   if g.area>.00001:cruces.append([n,g.area])
  for k in wet.tree.query(plan,predicate='intersects'):
   g=plan.intersection(wet.pol[k])
   if g.area>.001:agua.append([n,g.area])
 allr=np.vstack(allr);p=allr[:,:3].reshape(-1,3)
 print(len(grupos),len(allr),'altura sobre referencia',np.round(np.percentile(p[:,1]-suelo(p[:,::2],tfin),[0,50,100]),3))
 print('intersección',len(cruces),sorted(cruces,key=lambda x:-x[1])[:4],len(agua),agua[:4])
 print('pie alto',np.round(np.percentile(span,[0,50,97,100]),3),np.sum(np.array(span)>.018))
 if cruces:print('m2',sum(x[1]for x in cruces))
 return cruces,agua
if __name__=='__main__':medir(dict(grupos_lote()))
