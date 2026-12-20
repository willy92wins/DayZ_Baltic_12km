from mezcla import *
import gc
def first(raw):
 buf=io.BytesIO(raw)
 assert buf.read(12)==b'MLOD'+struct.pack('<2I',257,4)
 lod=py.LOD(buf)
 assert buf.read(4)==b'P3DM'
 return lod,buf.tell()-4
def emit(l):
 b=io.BytesIO();l.write(b);return b.getvalue()
def update(root,i):
 k=at[i];name=model(i)
 base=source(i).read_bytes()
 l,end=first(base);assert emit(l)==base[12:end],i
 # No se reescriben los tres niveles de contacto, memoria y geometría.
 faces=[f for f in l.faces if grava(f.texture.lower())]
 assert len(faces)==len(getgeo(i)[0])>0
 use=np.unique([v.point_index for f in faces for v in f.vertices])
 q=np.array([v.coords for v in l.points],dtype=float)+pos(i)
 q=q[use][:,::2]
 _,_,x,z,width=local(k)
 uv=q/[4.8,-4.8]-np.round(np.array([x,z])/[4.8,-4.8])
 uvb=uv1(k,q)
 m=dict(zip(use,zip(uv.tolist(),uvb.tolist())))
 prev=Counter(f.material for f in faces)
 for face in faces:
  face.material=mat.replace('/','\\')
  for v in face.vertices:
   u0,u1=m[v.point_index]
   v.uv=tuple(u0);v.uv_sets[1]=tuple(u1)
 data0=emit(l)
 out=base[:12]+data0+base[end:]
 p=put(root/'project/tramos'/Path(name).name,out)
 assert data0!=base[12:end] and out.endswith(base[end:])
 assert all(abs(q)<9.99 for q in uv.ravel())
 return dict(id=i,modelo=name,sector=k,antes=code(base),despues=sha(p),resto=code(base[end:]),caras=len(faces),previos=prev,aplicado=mat,uv_min=uvb.min(0).tolist(),uv_max=uvb.max(0).tolist())
def native(root):
 project=root/'project';types=project/'tramos';out=root/'native'
 assert project.resolve()==project and root.parent==D and project.is_dir()
 (out/'output').mkdir(parents=True,exist_ok=True)
 resources=out/'resources/tramos';resources.mkdir(parents=True,exist_ok=True)
 cmd=cc.directory_command(project,out,next(types.glob('*.p3d')));cmd[6]='-textures='+str(resources);cmd[-1]='*.p3d'
 assert sha(cc.BINARIZE)=='0888330b9884c1875515b0f8c753735e3e97e2d61721d972de24f6da2d9dc2f7'
 links=[]
 try:
  for k in ('bin','Core','DZ'):
   t=(V/k).resolve(strict=True);j=project/k
   assert not j.exists() and not j.is_junction()
   _winapi.CreateJunction(str(t),str(j));links.append((j,t));assert j.samefile(t)
  with (root/'native.log').open('xb')as f:
   proc=sp.run(cc.raw_command(cmd),cwd=project,executable=cmd[0],stdin=sp.DEVNULL,stdout=f,stderr=sp.STDOUT,creationflags=sp.CREATE_NO_WINDOW,timeout=600)
   assert proc.returncode==0
 finally:
  for j,t in links:
   assert j.parent==project==project.resolve() and j.is_junction() and j.samefile(t) and j.name in ('bin','Core','DZ')
   os.rmdir(j)
 assert sorted(p.name for p in (out/'output').glob('*.p3d'))==sorted(p.name for p in types.glob('*.p3d'))
 print('Binarize',sha(cc.BINARIZE),flush=True)
def build(root):
 m=read(root/'mezcla.json')
 assert sha(root/'project'/mat)==m['rvmat'] and sha(root/'project'/mask)==m['mascara']
 rows={}
 for i in siteids:
  rows[str(i)]=update(root,i)
  print(i,model(i),rows[str(i)]['caras'],flush=True)
 save(root/'remapeo.json',rows)
 if not (root/'native.log').exists():native(root)
if __name__=='__main__':
 import _winapi
 build(D/sys.argv[1])
