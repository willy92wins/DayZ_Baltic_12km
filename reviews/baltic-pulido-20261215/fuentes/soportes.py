from textura import *
from entrega import lodblocks,check
oldtex=rb'dz\structures\roads\panels\data\concrete_panel_'
newtex=rb'dz\structures_bliss\data\concrete\a_office_001_'
def original(i):
 if i>=19399025:
  group=('baltic-commune-east-junction-native-20261203'if i<19399033 else 'baltic-commune-north-access-native-20261203'if i==19399033 else 'baltic-accesses-20261212/commune-rim'if i==19399034 else 'baltic-accesses-20261212/commune-exits')
 else:group='baltic-tosna-grade-20261203-'+('east' if i<=19398360 else 'west')+'-native'
 d=BASE/group/'models'
 f=d/'project'/model(i);n=d/'native/output'/f.name
 assert f.is_file()and n.is_file()
 ref=n.read_bytes()
 if i>=19399025:ref=ref.replace(oldtex,newtex)
 assert ref==data(model(i)),i
 return f
def setbounds(h,ctr):
 # Anclar el centro del ODOL a su coordenada original sin redondear dos veces.
 v=points(h);lo,hi=v.min(0),v.max(0)
 left=lo.astype('f4').astype(float);right=hi.astype('f4').astype(float)
 for j in range(3):
  if (left[j]+right[j])/2==ctr[j]:continue
  extent=max(hi[j]-ctr[j],ctr[j]-lo[j])
  for extra in (.00005,.00056,.0025,.0067,.0167):
   a=float(np.float32(ctr[j]-extent-extra))
   b=float(np.float32(2*ctr[j]-a))
   if (a+b)/2==ctr[j]:break
  left[j]=a;right[j]=b
 if not np.all(left==lo) or not np.all(right==hi):
  for s in [(-1,-1,-1),(-1,1,1),(1,1,-1),(1,-1,1)]:
   pt=py.Point();pt.coords=tuple(np.where(np.array(s)>0,right,left));h.points.append(pt)
 return (left+right)/2-ctr
def sides(i,root):
 f=original(i);m=py.P3D(io.BytesIO(f.read_bytes()));h=m.lods[0]
 ctr=xyz(obj(i).model_info.bounding_center);p=pose(i)[3]-ctr
 assert np.array_equal(pose(i)[:3],np.eye(3))and not len(h.selections)
 q=points(h)+p
 # Volver a parametrizar únicamente los cantos. Antes el vértice alto y el bajo
 # tenían la misma UV. No tocar los planos del asfalto ni la junta superior.
 count=0;depths=[];segments={}
 for face in h.faces:
  t=q[[a.point_index for a in face.vertices]]
  cross=np.cross(t[1]-t[0],t[2]-t[0]);nx,ny,nz=cross
  if abs(ny)>1e-8 or np.linalg.norm(cross)<1e-8:continue
  a,b=np.unique(t[:,::2],axis=0)
  vec=normal(b-a);key=tuple([*a,*b]);d=segments.setdefault(key,[[],[],np.array([nx,nz])])
  for v,c in zip(face.vertices,t):
   d[int(np.array_equal(c[::2],b))].append(c[1])
   v.uv=(float(np.dot(c[::2]-p[::2],vec)/2.86),float(-c[1]/2.86))
  count+=1
 if count==0:return None
 # Viga de borde algo retranqueada bajo el tablero: sólo sobre el suelo,
 # con los vanos navegables abiertos y el apoyo real de los pilares intacto.
 # La viga se cierra con su propio intradós. En las rampas muy bajas se
 # prolonga hasta enterrarla en el talud en vez de dejar una línea de luz.
 from copy import deepcopy
 beams=0;foot=0
 for (x,z,ex,ez),(at,bt,n) in segments.items():
  a=np.array([x,z]);b=np.array([ex,ez])
  lng=np.linalg.norm(b-a)
  if min(np.ptp(at),np.ptp(bt))<.095 or max(np.ptp(at),np.ptp(bt))>.38 or lng<.024:continue
  inner=normal(n)*.055
  points2=np.array([a+inner,b+inner]);upper=np.array([min(at),min(bt)])
  base=floor(points2);gap=upper-base
  if gap.max()<=-.01:continue
  drop=np.where(gap<.46,np.clip(gap+.095,.034,.55),.214)
  lower=upper-drop
  if np.min(gap)>.14:beams+=1
  if np.any((gap>.0)&(gap<.46)):foot+=1
  depths.extend(drop.tolist())
  A,B=points2
  # El alma y la cara inferior se forman a lo largo de la viga. Mantener el
  # pequeño retranqueo para que la arista genere un segundo plano de sombra.
  q0=np.array([[A[0],upper[0]+.024,A[1]],[B[0],upper[1]+.024,B[1]],[A[0],lower[0],A[1]],[B[0],lower[1],B[1]]])
  q1=q0.copy();q1[:,::2]+=inner*3.1
  vec=normal(b-a)
  for v,norm in [(q0,normal(np.array([*n[:1],0,n[1]]))),(q1,-normal(np.array([*n[:1],0,n[1]]))),(np.vstack([q0[2:],q1[2:]]),np.array([0,1,0]))]:
   first=len(h.points);idx=len(h.facenormals)
   for val in v:
    point=py.Point();point.coords=tuple(val-p);h.points.append(point)
   h.facenormals.append(tuple(norm))
   for tri0 in [(0,1,2),(1,3,2)]:
    face=py.Face(h.points,h.facenormals);face.texture=bed;face.material=''
    w=v[list(tri0)];c=np.cross(w[1]-w[0],w[2]-w[0])
    if c@norm<0:tri0=tri0[::-1]
    for j in tri0:
     vert=py.Vertex(h.points,h.facenormals)
     vert.point_index=first+j;vert.normal_index=idx
     vert.uv=(float((v[j,::2]-p[::2])@vec/2.4),float((v[j,::2]-p[::2])@normal(n)/2.4 if norm[1] else -v[j,1]/2.4))
     face.vertices.append(vert)
    h.faces.append(face)
 err=setbounds(h,ctr)
 if abs(err).max()>0:print('precision',i,err)
 file=root/f.name
 with file.open('xb')as fp:m.write(fp)
 return dict(mlod=sha(file),origen=sha(f),antes=code(data(model(i))),modelo=f.name,verticales=count,vigas=beams,pie=foot,bajada=max(depths or [0.]))
def build_w(root):
 types=root/'project/tramos';types.mkdir(parents=True)
 info={}
 for i in [*range(19399025,19399037),*range(19398358,19398385)]:
  if not obj(i).lods[0].faces:continue
  entry=sides(i,types)
  if entry:info[i]=entry
 i=16832289;f=PR/'grava/mlod'/Path(model(i)).name
 assert sha(PR/'grava/odol'/f.name)==code(data(model(i)))
 info[i]=material(i,f,types)
 save(root/'datos.json',info);print(len(info))
 compile_models(root)
 for key,r in info.items():
  f=root/'native/output'/r['modelo'];a=f.read_bytes()
  if key>=19399025:
   b=a.replace(oldtex,newtex);assert a!=b and len(a)==len(b)
   f.write_bytes(b)
def compare(root):
 receipt={}
 for k,r in read(root/'datos.json').items():
  i=int(k);f=root/'native/output'/r['modelo']
  d=f.read_bytes()
  if i==16832289:
   receipt[k]=check(i,d);continue
  a=data(model(i));x=obj(i);y=od.ODOL.from_bytes(d,strict=True)
  assert x.resolutions==y.resolutions and len(x.lods)==3 and not y.lod_errors
  aa=lodblocks(a,x);bb=lodblocks(d,y)
  ctr=xyz(y.model_info.bounding_center)-xyz(x.model_info.bounding_center)
  ok=[s==t for s,t in zip(aa[1:],bb[1:])]
  assert not max(abs(ctr)),i
  for j in (1,2):
   if ok[j-1]:continue
   def proof(l):
    return (l.named_properties,tuple(l.textures),[(s.texture_index,s.get_face_indices(l.faces).tolist() if hasattr(s.get_face_indices(l.faces),'tolist') else list(s.get_face_indices(l.faces))) for s in l.sections],[tuple(xyz(q))for seq in (l.vertices,l.normals)for q in seq],[q.vertex_indices for q in l.faces],[(s.name,s.selected_faces,s.selected_vertices,s.vertex_weights,s.sections)for s in l.named_selections])
   u0,v0=proof(x.lods[j]),proof(y.lods[j])
   assert u0==v0,(i,j,[k for k in range(len(u0)) if u0[k]!=v0[k]])
  v=tri(x.lods[0],pose(i));u=tri(y.lods[0],pose(i))
  assert len(u)>=len(v) and {tuple(t.ravel())for t in v}<={tuple(t.ravel())for t in u},i
  receipt[k]=dict(modelo=model(i),antes=code(a),despues=code(d),caras=len(u),solido_binario=ok[0],roadway_binario=ok[1],bloques_fisicos_sha256=[code(j)for j in bb[1:]])
 print('casos',len(receipt))
 if len(receipt)==len(read(root/'datos.json')):save(root/'inspeccion.json',receipt)
if __name__=='__main__':
 root=P/sys.argv[1]
 if not root.is_dir():build_w(root)
 compare(root)
