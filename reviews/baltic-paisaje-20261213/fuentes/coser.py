from enlaces import *
import core as cc,subprocess as sp, _winapi, shutil
import scipy.spatial as spatial
targets=[16817939,16822599]
def finales():
 a,M,o=ondisk(16831542)
 edge=trid(o.lods[-1],M,True)
 points=np.unique(edge.reshape(-1,3),axis=0)
 A=points[points[:,2].argmin()];B=points[points[:,0].argmax()]
 assert np.abs(A[1]-B[1])<.00001
 return A,B
def add_pliussa():
 t,ids=nearby('laminas',2016,5136)
 q=area(t)
 pieces=[]
 for x in range(1998,2028,6):
  for z in range(5100,5148,6):
   if x==1998 and z!=5112:continue
   if z<5112 and x!=2010:continue
   if (x==2004 and z>=5136)or(x==2022 and z<5124):continue
   rect=sh.box(x,z,x+6,z+6)
   if q.covers(rect):continue
   assert rect.intersection(q).area==0.
   a,b,c,d=[[x,2.45,z+6],[x+6,2.45,z+6],[x+6,2.45,z],[x,2.45,z]]
   pieces.extend([[a,c,b],[a,d,c]])
 return np.array(pieces)
def add_tosna():
 a,b=finales()
 k=a[::2];m=b[::2]
 ring=[k,m,[10056,8603],[10062,8598],[10068,8598],[10074,8592],[10074,8586],[10068,8586],[10068,8592],[10062,8592],[10062,8586],[10062,8580],[10062,8574],[10062,8568],[10056,8574],[10050,8580],[10044,8586],[10038,8592]]
 polygon=sh.Polygon(ring)
 assert polygon.is_valid
 # Triangulate clipped cells against the surveyed stream lip. The existing lip stays a single flush edge.
 pieces=[]
 for z in range(8568,8608,3):
  for x in range(10038,10074,3):
   poly=sh.box(x,z,x+3,z+3).intersection(polygon)
   if poly.area<.0001:continue
   for face in sh.get_parts(sh.constrained_delaunay_triangles(poly)):
    if face.area>1e-8:pieces.append(sh.get_coordinates(face)[:3])
 faces=np.array(pieces)
 # Distance to the seam is measured along the actual normal of the inclined gravel edge.
 n=(m-k)[::-1]*[1,-1]/np.linalg.norm(m-k)
 proj=(faces-k)@n
 d=([10062,8592]-k)@n
 v=np.clip(1.-proj/d,0.,1.)
 y=1.4+(a[1]-1.4)*v*v*(3.-2*v)
 out=np.stack([faces[:,:,0],y,faces[:,:,1]],axis=2)
 t,_=nearby('laminas',10053,8595)
 q=area(out)
 assert q.symmetric_difference(polygon).area<1e-6 and q.intersection(area(t)).area<1e-5
 # Close submillimetre rounding along the central span without moving the two lip supports.
 inner=(abs(proj)<1.e-6)&(np.linalg.norm(faces-k,axis=2)>.1)&(np.linalg.norm(faces-m,axis=2)>.1)
 out[:,:,0][inner]-=.00007*n[0]
 out[:,:,2][inner]-=.00007*n[1]
 out[:,:,1][inner]-=.00002
 return out
def orient(a):
 t=np.array(a,copy=True);u=t[:,1]-t[:,0];v=t[:,2]-t[:,0];sign=u[:,0]*v[:,2]-u[:,2]*v[:,0]
 assert abs(sign).min()>1e-6
 t[sign<0]=t[sign<0,::-1]
 return t
def model(oid,add,root):
 n,M,o=ondisk(oid)
 assert np.array_equal(M[:3],np.eye(3)) and np.count_nonzero(fijos['model']==names.index(n))==1
 old=trid(o.lods[-1],M,True);vis=trid(o.lods[0],M)
 assert area(old).symmetric_difference(area(vis)).area<1e-6
 p=orient(np.concatenate([old,add]))-M[3]
 v=orient(np.concatenate([vis,add]))-M[3]
 bounds=area(p).bounds
 obj=p31.build_model(p.tolist(),bounds,v.tolist())
 # Author the same graded surface in visual and physical LOD. Default P31 flattens every contact.
 heights={}
 for tri in p:
  for x,y,z in tri:
   key=(round(x,6),round(z,6))
   assert abs(heights.setdefault(key,y)-y)<1e-5
 for pt in obj.lods[-1].points:
  x,_,z=pt.coords
  pt.coords=(x,round(heights[(x,z)],6),z)
 # Symmetric anchors retain the old OPRW origin despite the enlarged envelope.
 extent=np.max(np.abs(np.vstack([v,p]).reshape(-1,3)),axis=0)
 extent=np.maximum(extent,[.05,.001,.05])
 for lod in (obj.lods[0],obj.lods[2]):
  if lod.resolution==1e15:lod.points.clear()
  for signs in [(-1,-1,-1),(-1,1,1),(1,1,-1),(1,-1,1)]:
   point=py.Point();point.coords=tuple(extent*signs);lod.points.append(point)
 dest=root/n
 buf=io.BytesIO();obj.write(buf)
 dest.write_bytes(buf.getvalue())
 print(oid,len(old),len(add),bounds)
 return dict(name=n,oid=oid,source=sha(dest),triangles=len(p),old=len(old),pose=M)
def hacer(folder):
 P=folder/'project';out=folder/'native'
 root=P/'baltic_water_v30';root.mkdir(parents=True,exist_ok=True)
 for k in ['bin','Core','DZ']:
  target=(V/'proyecto04'/k).resolve(strict=True)
  if not (P/k).exists():_winapi.CreateJunction(str(target),str(P/k))
  assert target.samefile(P/k)
 rows=[model(i,t,P)for i,t in zip(targets,[add_pliussa(),add_tosna()])]
 (out/'output').mkdir(parents=True)
 resources=out/'resources/water';resources.mkdir(parents=True)
 cmd=cc.directory_command(P,out,P/rows[0]['name'])
 cmd[6]='-textures='+str(resources);cmd[-1]='*.p3d'
 assert sha(cmd[0])==read(B/'inputs.json')['compiler']
 save(folder/'author.json',dict(entradas=rows,cmd=cmd))
 with (out/'native.log').open('wb') as log:
  result=sp.run(cc.raw_command(cmd),executable=cmd[0],cwd=P,stdin=sp.DEVNULL,stdout=log,stderr=sp.STDOUT,creationflags=sp.CREATE_NO_WINDOW)
 assert not result.returncode
 for row in rows:
  p=out/'output'/Path(row['name']).name
  ob=od.ODOL.from_bytes(p.read_bytes(),strict=True)
  assert ob.version==56 and not ob.lod_errors
  t=trid(ob.lods[-1],row['pose'],True);viz=trid(ob.lods[0],row['pose'])
  print(p.name,len(t),len(viz),t.min((0,1)),t.max((0,1)))
  assert len(t)==row['triangles']==len(viz)
  original=ondisk(row['oid']);before=trid(original[2].lods[-1],original[1],True)
  assert area(before).difference(area(t)).area<.0001
  assert area(t).symmetric_difference(area(viz)).area<.0005
  def canonical(v):
   def vertexsort(q):return tuple(sorted(tuple(x) for x in q))
   return np.array(sorted(vertexsort(q)for q in v))
  assert np.max(abs(canonical(t)-canonical(viz)))<1.e-5
  row['compiled']=sha(p);row['area']=area(t).area;row['extra']=area(t).area-area(before).area
  np.save(folder/(str(row['oid'])+'.npy'),t)
 save(folder/'agua.json',rows)
if __name__=='__main__':hacer(A/sys.argv[1])
