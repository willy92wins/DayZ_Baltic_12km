from ladera import *
import _winapi
from collections import defaultdict
def unit(u):
 t=np.linalg.norm(u)
 assert t>1.e-7
 return u/t
def faceN(a):
 return unit(np.cross(a[1]-a[0],a[2]-a[0]))
def desplazar(h,s,b):
 # Sólo los índices que comparte una de las caras alteradas. Respetar orientación de cada nivel.
 if s!=1:
  candidates=[f for f in h.faces if 'gravel'in f.texture]
  assert len(candidates)==1520 and all(grava(f.texture) for f in candidates if s==0)
  assert all(v.point_index>=819 for f in h.faces if 'gravel' not in f.texture for v in f.vertices)
 else:candidates=h.faces
 old=pts(h)
 new=old.copy();new[:,1]=np.float32(old[:,1]-b)
 ix=np.flatnonzero(b)
 assert np.all(new[ix,1]<old[ix,1])and np.array_equal(new.min(0),old.min(0))and np.array_equal(new.max(0),old.max(0))
 for j in ix:h.points[j].coords=tuple(new[j])
 normals=set()
 for f in candidates:
  if any(b[v.point_index]>0 for v in f.vertices):
   normals.update(v.normal_index for v in f.vertices)
 assert all(v.normal_index not in normals for f in h.faces if s!=1 and 'gravel' not in f.texture for v in f.vertices)
 store=defaultdict(list);cross=[]
 for f in candidates:
  subset={v.normal_index for v in f.vertices}&normals
  if not subset:continue
  t=[v.point_index for v in f.vertices];assert len(t)==3
  n0=faceN(old[t]);n1=faceN(new[t])
  assert n0@n1>.91
  cross.append(n0@n1)
  if s==1:
   j,=subset
   dot=np.array(h.facenormals[j])@n0
   assert abs(dot)>.99999,(dot,n0,h.facenormals[j])
   q=n1*np.sign(dot)
  else:q=n1*np.sign(n1[1])*(1 if s==3 else -1)
  for j in subset:store[j].append(q)
 for j,nn in store.items():
  expected=unit(np.sum(nn,axis=0))
  assert expected@h.facenormals[j]>.91
  h.facenormals[j]=tuple(np.float32(expected))
 return dict(vertices=len(ix),normales=len(normals),max_giro_grados=round(float(np.degrees(np.arccos(min(cross)))),2))
def crear(root):
 f=Frente();m=f.m;info={}
 for j in [0,1,3]:
  h=m.lods[j];d=np.zeros(len(h.points))
  if j==1:d[:]=np.tile(f.d.ravel()[f.idx],(1,2)).ravel()
  else:d[:819]=f.d.ravel()
  info[str(j)]=desplazar(h,j,d)
 print(info,flush=True)
 a=emit(m)
 src=put(root/'project/tramos'/f.name,a)
 k=py.P3D(io.BytesIO(a));h,g,me,rd=k.lods
 assert emit(k)==a
 p=pts(rd)[:819];gg=pts(g).reshape(-1,6,3)
 assert np.array_equal(p,pts(h)[:819])and np.max(abs(p[f.idx]-gg[:,:3]))<.000002 and np.max(abs(gg[:,3:]-gg[:,:3]+[0,.36,0]))<.000002
 assert np.max(abs((p+f.p)[f.idx]-f.post))<.0000005
 ref=msource(SPEC)
 for idx,(l,n) in enumerate(zip(k.lods,ref.lods)):
  if idx==2:assert emit(l)==emit(n);continue
  for x,y in zip(l.points,n.points):
   assert x.coords[::2]==y.coords[::2]
   x.coords=y.coords
  l.facenormals=n.facenormals
  assert emit(l)==emit(n)
 assert emit(k)==f.b
 assert np.all(pts(rd)[:,::2]==pts(ref.lods[3])[:,::2])
 for key in ('mezcla.json','project/'+mat,'project/'+mask,'pesos/vruda16_mask.png'):put(root/key,(I/key).read_bytes())
 if not (root/'native.log').is_file():
  tejer._winapi=_winapi
  native(root)
 assert (root/'native/output'/f.name).is_file()
 for i in siteids:
  if i==SPEC:continue
  for pref in ['project/tramos','native/output']:
   rel=Path(pref)/Path(model(i)).name
   put(root/rel,(I/rel).read_bytes())
 r=read(I/'remapeo.json')
 row=r[str(SPEC)]
 row.update(base_I=code(f.b),resto_I=row.pop('resto'),despues=sha(src),resto=code(a[first(a)[1]:]),repliegue=info)
 save(root/'remapeo.json',r)
 print('MLOD',code(a),flush=True)
if __name__=='__main__':crear(D/sys.argv[1])
