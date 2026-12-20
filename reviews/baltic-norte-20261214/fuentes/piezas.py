from taludes import *
import continuous_stream_pilot_v31 as st31
from modelar import _winapi
from collections import defaultdict
def toe():
 # A shallow gravel tongue just under the native leaf bed, rolling off into the pool.
 # Its top stays below the existing flow and the contact layer; both sheets are unchanged.
 x=np.array([1424.75,1425.34,1425.90,1426.48,1427.18,1427.9,1428.67,1429.27,1429.97,1430.34,1430.67])
 a=np.array([-2.20,-1.47,-.66,-.32,-.05,.14,.42,.71,1.,1.37,1.96])
 X=x[None,:]+.064*np.cos(2.27*x[None,:]+a[:,None]*2.02)
 Z=1153.21+.0656*(X-1424.90)+a[:,None]
 points=np.stack([X,Z],axis=2).reshape(-1,2)
 grade=np.interp(a,[-2.2,-1.5,-.46,.0,.42,.71,1,1.37,1.96],[2.12,2.4,2.835,2.867,2.786,2.680,2.536,2.452,2.19])
 val=grade[:,None]+.025*np.sin(3.21*X+Z)+.034*np.sin(1.7*X-1.11*Z)+.031*np.cos(2.61*Z)
 over=heights(raw['agua'],points).reshape(X.shape)
 val=np.minimum(val,over-.113)
 val[:,[0,-1]]=np.minimum(val[:,[0,-1]],Y(points).reshape(X.shape)[:,[0,-1]]-.16)
 v=np.stack([X,val,Z],axis=2)
 t=[]
 for j in range(len(a)-1):
  for k in range(len(x)-1):
   t.append([v[j,k],v[j+1,k],v[j+1,k+1]])
   t.append([v[j,k],v[j+1,k+1],v[j,k+1]])
 return np.array(t)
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
 extra=patches.get(i,np.empty((0,3,3)))
 if i==16817669:
  f=Path(os.environ['BALTIC_Z'])/'visita/mlod'/Path(model(i)).name
  assert sha(f)=='b94d65d0fe18cd985e0fd7996dd9209055a90b8b83c14ece46d8e517d2fb4cbd'
  assert hashlib.sha256(data(model(i))).hexdigest()=='a4971a7b5be62a81ee31a11d119c09b35e676562c1d64f6a41a450fc177992dd'
  m=py.P3D(io.BytesIO(f.read_bytes()));assert not len(extra)
 else:
  phy,vis=[orient(np.vstack([raw[n][raw[n+'id']==i],extra]))-pos for n in ('agua','vista')]
  m=p31.build_model(phy.tolist(),shapearea(phy).bounds,vis.tolist())
  z={}
  for x,y,w in phy.reshape(-1,3):assert abs(z.setdefault((round(x,6),round(w,6)),y)-y)<1.e-5
  for pt in m.lods[-1].points:
   x,_,w=pt.coords;pt.coords=(x,round(z[x,w],6),w)
 visible,phys,mem,rw=m.lods
 add(visible,t,pos,N);add(rw,t,pos,N,True)
 blocks(phys,t,pos);phys.properties['autocenter']='0';assert len(phys.selections)<500
 extent=np.maximum(np.max(np.abs(points(visible)),axis=0),np.max(np.abs(points(phys)),axis=0))+.045
 mem.points.clear()
 for lod in (visible,mem):
  for signs in [(-1,-1,-1),(-1,1,1),(1,1,-1),(1,-1,1)]:
   pt=py.Point();pt.coords=tuple(extent*signs);lod.points.append(pt)
 return m,dict(grava=len(t),piezas=len(phys.selections),agua_nueva=len(extra)),t
def layers():
 t,out=make();a=toe()
 assert shapearea(a).intersection(shapearea(t)).area==0
 t=np.vstack([t,a]);out[16817669]=np.vstack([out[16817669],a])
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
