from sellar import *
from cotejar import mlod,gtris,rows,original,xyz,fac,mls,points,comp
def coords(i,source,m):
 ctr=xyz(source.model_info.bounding_center)
 offset=centers(i)[1][3]-ctr
 return ctr,offset
def normals(l,old):
 new=points(l);fx=np.array([[v.point_index for v in f.vertices]for f in l.faces])
 ix=np.array([[v.normal_index for v in f.vertices]for f in l.faces])
 touched=np.unique(ix[(old[fx]!=new[fx]).any((1,2))])
 def direction(q):
  poly=q[fx]
  cv=np.cross(poly[:,1]-poly[:,0],poly[:,2]-poly[:,0])
  ns=np.zeros((len(l.facenormals),3))
  for col in ix.T:np.add.at(ns,col,cv)
  return ns/np.maximum(np.linalg.norm(ns,axis=1)[:,None],1e-10)
 ns=direction(new);ref=direction(old)
 signs=np.sign((np.array(l.facenormals)*ref).sum(1));assert np.min(abs(signs[touched]))>0
 for t in touched:l.facenormals[t]=tuple(ns[t]*signs[t])
def replace(k,i,m,so):
 ctr,off=coords(i,so,m)
 l=m.lods[1];old=points(l).reshape(-1,6,3)
 a=old[:,:3].copy();t=gravel(k,a+off)-off
 delta=np.around(t[:,:,1]-a[:,:,1],6)
 for j in [0,1,3]:
  orig=fac(m.lods[j])
  assert comp(orig-ctr,gtris(so.lods[j]))[0]<.00001
  if j==1:continue
  assert comp(fac(m.lods[j],True)-ctr,gtris(so.lods[j],False))[0]<.00001
  assert comp(orig,a)[0]<.00001
 # All faces of each triangular solid get identical vertical offsets per column.
 # Authoring uses the same offset for the two rendered surfaces and collision.
 moved={}
 for point,dy in zip(a.reshape(-1,3),delta.ravel()):
  if abs(dy)>.000002:
   tag=tuple(point);assert moved.setdefault(tag,dy)==dy
 for j in [0,1,3]:
  l=m.lods[j];v=points(l);after=v.copy()
  if j==1:
   d=after.reshape(-1,6,3)
   d[:,:,1]+=np.tile(delta,(1,2))
   assert np.allclose(d[:,:3]-d[:,3:],old[:,:3]-old[:,3:])
  else:
   gravel_ids=set(v.point_index for f in l.faces if 'gravel' in f.texture for v in f.vertices)
   wet_ids=set(v.point_index for f in l.faces if 'gravel' not in f.texture for v in f.vertices)
   assert not (gravel_ids & wet_ids)
   for key in gravel_ids:after[key,1]+=moved.get(tuple(v[key]),0.)
  for q,u in zip(l.points,after):q.coords=tuple(u)
  normals(l,v)
  print(i,j,len(moved),'cotas',after[:,1].min().round(4),v[:,1].min().round(4),'dy',round(delta.min(),3))
 for j in [0,3]:
  assert comp(fac(m.lods[j]),points(m.lods[1]).reshape(-1,6,3)[:,:3])[0]<.00001
 return len(moved)
def beds(root):
 import _winapi
 pr=root/'project';pr.mkdir(parents=True)
 for k in ['bin','Core','DZ']:
  target=(V/'proyecto04'/k).resolve(strict=True)
  _winapi.CreateJunction(str(target),str(pr/k))
  assert target.samefile(pr/k)
 info=[]
 for i in mls:
  name,so,M=original(i);k='LE'if i==16832289 else 'VR'
  m=mlod(i);moved=replace(k,i,m,so)
  dest=pr/'tramos'/Path(name).name
  dest.parent.mkdir(exist_ok=True)
  with dest.open('xb') as f:m.write(f)
  info.append(dict(oid=i,name=name,pose=M,source=sha(dest),baseline=sha(mls[i]),movidos=moved))
 out=root/'native';(out/'output').mkdir(parents=True)
 resources=out/'resources/tramos';resources.mkdir(parents=True)
 cmd=cc.directory_command(pr,out,dest)
 cmd[6]='-textures='+str(resources);cmd[-1]='*.p3d'
 assert sha(cmd[0])==read(B/'inputs.json')['compiler']
 save(root/'author.json',dict(entradas=info,cmd=cmd))
 with (out/'native.log').open('wb') as log:
  result=sp.run(cc.raw_command(cmd),executable=cmd[0],cwd=pr,stdin=sp.DEVNULL,stdout=log,stderr=sp.STDOUT,creationflags=sp.CREATE_NO_WINDOW)
 assert not result.returncode
 for obj in info:
  i=obj['oid'];n=Path(obj['name']).name
  src=out/'output'/n;obj['compiled']=sha(src)
  model=od.ODOL.from_bytes(src.read_bytes(),strict=True)
  path,so,M=original(i);assert not model.lod_errors and model.version==so.version and len(so.lods)==len(model.lods)
  print('centro',n,xyz(model.model_info.bounding_center)-xyz(so.model_info.bounding_center))
  base=py.P3D(io.BytesIO((pr/'tramos'/n).read_bytes()))
  assert np.max(abs(xyz(model.model_info.bounding_center)-xyz(so.model_info.bounding_center)))<.00002
  assert len(model.lods[1].named_selections)==len(so.lods[1].named_selections)
  for j in [0,1,3]:
   now=model.lods[j]
   assert sorted(now.textures)==sorted(so.lods[j].textures)
   diff,N,hit,full=comp(gtris(now),fac(base.lods[j])-xyz(so.model_info.bounding_center))
   assert diff<.00005 and N==hit==full,(j,diff,N,hit,full)
   if j!=1:assert comp(gtris(now,False),gtris(so.lods[j],False))[0]<.00002
  obj['solidos']=len(model.lods[1].named_selections)
  obj['prueba']='origen, caras, contacto, agua original, colision'
 save(root/'lechos.json',info)
if __name__=='__main__':beds(P/sys.argv[1])
