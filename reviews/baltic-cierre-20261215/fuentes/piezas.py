from canalT import *
import continuous_stream_pilot_v31 as st31
from modelar import _winapi
from collections import defaultdict
def normals(t):
 ns=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);assert np.min(ns[:,1])>1.e-6
 ns/=np.linalg.norm(ns,axis=1)[:,None]
 d=defaultdict(lambda:np.zeros(3))
 for tri0,q in zip(t,ns):
  for p in tri0:d[tuple(p)]+=q
 return {k:v/np.linalg.norm(v) for k,v in d.items()}
def add(l,t,pos,N,road=False):
 v,ix=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
 uv=v[:,::2]/2.34-np.floor(pos[::2]/2.34)
 off=len(l.facenormals)
 st31.add_mesh(l,v-pos,ix.reshape(-1,3),fj.BED if road else fj.GRAVEL,'',upward_normal=road,uv=uv)
 for j,q in enumerate(v):l.facenormals[off+j]=tuple((1 if road else -1)*N[tuple(q)])
def build(i,t,N):
 M=pose(i);pos=M[3];assert np.array_equal(M[:3],np.eye(3))
 phy=orient(raw['agua'][raw['aguaid']==i])-pos
 surface=orient(visual(i))
 # Match stream section and longitudinal UV on the open end. Pond below the start of the slope.
 seam=(surface[:,:,0].min(axis=1)>11401.2799)
 m=p31.build_model(phy.tolist(),shapearea(phy).bounds,(surface[~seam]-pos).tolist())
 z={}
 for x,y,w in phy.reshape(-1,3):assert abs(z.setdefault((round(x,6),round(w,6)),y)-y)<1.e-5
 for pt in m.lods[-1].points:
  x,_,w=pt.coords;pt.coords=(x,round(z[x,w],6),w)
 visible,phys,mem,rw=m.lods
 if seam.any():
  assert i==19399098
  l=obj(16828130).lods[0]
  q=np.array([xyz(l.vertices[j])for j in [507,508]])+pose(16828130)[-1]
  assert np.max(abs(q[:,1]-(w0+.25)))<1.e-6
  uv0=np.array(l.uv_sets[0].uv_data).reshape(-1,2)[507:509]
  assert np.max(abs(uv0-[[0,0],[1,0]]))<.0003
  a,b=q[:,::2];d=b-a;norm=np.linalg.norm(d)
  side=d/norm;n=side[[1,0]]*[-1.,1.]
  pts,ix=np.unique(surface[seam].reshape(-1,3),axis=0,return_inverse=True)
  dd=pts[:,::2]-a
  uv=np.c_[dd@side/norm,dd@n/24]
  st31.add_mesh(visible,pts-pos,ix.reshape(-1,3),st31.WATER_TEX,st31.WATER_MAT,uv=uv)
 add(visible,t,pos,N);add(rw,t,pos,N,True)
 blocks(phys,t,pos);phys.properties['autocenter']='0';assert len(phys.selections)<500
 extent=np.maximum(np.max(np.abs(points(visible)),axis=0),np.max(np.abs(points(phys)),axis=0))+.045
 mem.points.clear()
 for lod in (visible,mem):
  for signs in [(-1,-1,-1),(-1,1,1),(1,1,-1),(1,-1,1)]:
   pt=py.Point();pt.coords=tuple(extent*signs);lod.points.append(pt)
 return m,dict(grava=len(t),piezas=len(phys.selections),agua_nueva=0,agua_visible=len(surface)),t
def layers():
 t,out,_,_=ribbon()
 return t,out
def compileN(root):
 t,out=layers();N=normals(t)
 models={i:build(i,a,N) for i,a in out.items()}
 assert not root.exists()
 try:bake(root,models)
 finally:
  for k in ('bin','Core','DZ'):
   link=root/'project'/k
   if link.is_junction():
    assert link.samefile((V/'proyecto04'/k).resolve(strict=True))
    os.rmdir(link)
 save(P/'cauces.json',[root.name])
if __name__=='__main__':compileN(P/sys.argv[1])

