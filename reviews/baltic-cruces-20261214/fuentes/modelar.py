from margen import *
import formas as fj
from agrupar import blocks
import _winapi,subprocess as sp,core as cc
sys.modules['py3d']=py
import pond_author_v31 as p31
def layer(l,faces,tex,road=False):
 for tri0 in faces:
  fj.block(l,tri0,[(0,1,2)],tex,tri0[:,::2]/2.25,orient=fj.UP,road=road)
def panel(l,faces,depth=.19):
 for v in faces:
  fj.block(l,np.vstack([v,v-depth*fj.UP]),[(0,1,2),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],'',component=True)
def bank(m,h,pos):
 for l in m.lods:
  if l.resolution<10:layer(l,h-pos,fj.GRAVEL)
  elif abs(l.resolution-3e15)<1e9:layer(l,h-pos,fj.BED,True)
  elif abs(l.resolution-1.e13)<1.e9:
   if np.array_equal(pos,pose(railID)[3]):blocks(l,h,pos)
   else:panel(l,h-pos)
def viaduct():
 n=model(railID);srcfile=F/'via01/project'/n
 assert sha(F/'via01/native/output'/Path(n).name)==hashlib.sha256(data(n)).hexdigest()
 m=py.P3D(io.BytesIO(srcfile.read_bytes()))
 hi,md,lo,phys,mem,rw=m.lods
 a=points(phys).reshape(-1,12,3)
 q=points(rw).reshape(-1,2,3)
 assert np.max(abs(a[:,:2]-q[:-1]+.075*fj.UP))<1e-5
 sole=np.vstack([a[:,3,1],np.r_[a[1:,3,1],a[-1,5,1]]])
 bed=np.r_[a[:,3,1],a[-1,5,1]]
 base=q.mean(1);across=(q[:,1]-q[:,0])/4.44
 assert np.max(abs(np.linalg.norm(across,axis=1)-1))<.0001
 def span(i,w,h):
  c=base[i].copy();c[1]=h
  return np.stack([c-w*across[i],c+w*across[i]])
 footings=[]
 for i in range(5,20):
  rng=[i,i+1]
  top=np.vstack([span(j,2.77,bed[j]+.40)for j in rng])
  bottom=np.vstack([span(j,2.77,bed[j]-.125)for j in rng])
  for l in [hi,md,lo,phys]:
   solid=l==phys
   fj.prism(l,top,.525,''if solid else fj.CON,solid,bottom)
   if not solid:
    for side in (-1,1):
     v=[base[j]+across[j]*side*2.775+fj.UP*(bed[j]-.014-base[j,1]) for j in rng]
     fj.beam(l,v[0],v[1],across[i],.088,.14,fj.IRON)
 # Flared footings and bearings are carried by the dry banks.
 for i in [7,16]:
  axis=across[i];along=base[i+1]-base[i-1];along[1]=0;along/=np.linalg.norm(along)
  v=base[i].copy();v[1]=bed[i]-.07
  def rectangle(y,s,r):
   c=v.copy();c[1]=y
   return np.array([c+a*axis*s+b*along*r for b in (-1,1)for a in (-1,1)])
  top=rectangle(v[1],2.65,.71)
  toe=rectangle(v[1],2.94,1.10)
  xyz=toe+pose(railID)[3]
  low=suelo(suGeo(),*xyz[:,::2].T).min()-.72-pose(railID)[3,1]
  toe[:,1]=min(low,v[1]-.94)
  footings.append((toe+pose(railID)[3]).tolist())
  for l in [hi,md,lo,phys]:
   solid=l==phys
   fj.prism(l,top,1.,''if solid else fj.CON,solid,toe)
   fj.prism(l,rectangle(v[1]+.035,2.78,.93),.27,''if solid else fj.CON,solid)
   fj.prism(l,rectangle(toe[0,1]+.26,3.04,1.19),.38,''if solid else fj.CON,solid)
 h=sleeves(suGeo())
 bank(m,h,pose(railID)[3])
 return m,dict(apoyos=footings,abierto=[7,16],tramos=[5,20],grava=len(h),original=sha(srcfile)),h
def orient(a):
 t=np.array(a,copy=True);u=t[:,1]-t[:,0];v=t[:,2]-t[:,0];sign=u[:,0]*v[:,2]-u[:,2]*v[:,0]
 assert abs(sign).min()>1e-6
 t[sign<0]=t[sign<0,::-1]
 return t
def pond(i,extra,gravel):
 M=pose(i)
 assert (fijos['model']==pool[i]['model']).sum()==1 and np.array_equal(M[:3],np.eye(3))
 bands=[]
 for n in ('agua','vista'):
  old=raw[n][raw[n+'id']==i]
  assert shapearea(old).intersection(shapearea(extra)).area<.00001
  bands.append(orient(np.vstack([old,extra]))-M[3])
 phy,vis=bands
 m=p31.build_model(phy.tolist(),shapearea(phy).bounds,vis.tolist())
 z={}
 for x,y,w in phy.reshape(-1,3):assert abs(z.setdefault((round(x,6),round(w,6)),y)-y)<1.e-5
 for pt in m.lods[-1].points:
  x,_,w=pt.coords;pt.coords=(x,round(z[x,w],6),w)
 bank(m,gravel,M[3])
 extent=np.maximum(np.max(np.abs(np.vstack([phy,vis,gravel-M[3]]).reshape(-1,3)),axis=0),[.05,.001,.05])
 extent[1]+=.25
 for lod in (m.lods[0],m.lods[2]):
  if lod.resolution==1.e15:lod.points.clear()
  for signs in [(-1,-1,-1),(-1,1,1),(1,1,-1),(1,-1,1)]:
   pt=py.Point();pt.coords=tuple(extent*signs);lod.points.append(pt)
 # Use the same non-centred coordinates for visual, geometry and roadway.
 m.lods[1].properties['autocenter']='0'
 return m,dict(grava=len(gravel),nuevas=len(extra),total=len(phy)),gravel
def bake(root,models):
 project=root/'project';types=project/'tramos';types.mkdir(exist_ok=False,parents=True)
 for k in ('bin','Core','DZ'):
  target=(V/'proyecto04'/k).resolve(strict=True)
  _winapi.CreateJunction(str(target),str(project/k));assert target.samefile(project/k)
 rows=[]
 for i,(m,meta,h)in models.items():
  n=model(i);path=types/Path(n).name
  assert (fijos['model']==pool[i]['model']).sum()==1
  with path.open('xb') as f:m.write(f)
  h0=hashlib.sha256(data(n)).hexdigest()
  np.save(root/(str(i)+'.npy'),h)
  rows.append(dict(oid=i,name=n,source=sha(path),original=h0,pose=pose(i),medidas=meta,caras=[len(l.faces)for l in m.lods]))
  print(i,path.name,rows[-1]['caras'])
 out=root/'native';(out/'output').mkdir(parents=True)
 resources=out/'resources/tramos';resources.mkdir(parents=True)
 cmd=cc.directory_command(project,out,path)
 cmd[6]='-textures='+str(resources);cmd[-1]='*.p3d'
 assert sha(cmd[0])==read(B/'inputs.json')['compiler']
 save(root/'author.json',dict(compiler=sha(cmd[0]),modelos=rows))
 with (root/'native.log').open('wb')as f:
  x=sp.run(cc.raw_command(cmd),cwd=project,executable=cmd[0],stdin=sp.DEVNULL,stdout=f,stderr=sp.STDOUT,creationflags=sp.CREATE_NO_WINDOW)
 print(x.returncode);assert not x.returncode
 for row in rows:
  p=out/'output'/Path(row['name']).name
  row['compiled']=sha(p);md=od.ODOL.from_bytes(p.read_bytes(),strict=True)
  assert not md.lod_errors
  print(row['oid'],row['compiled'][:8],xyz(md.model_info.bounding_center),[(len(lod.faces),[hex(sec.special)for sec in lod.sections][:4]) for lod in md.lods])
 save(root/'models.json',rows)
if __name__=='__main__':
 g,bank0,extra=zWest()
 bake(P/sys.argv[1],{railID:viaduct(),16817686:pond(16817686,extra,bank0)})
