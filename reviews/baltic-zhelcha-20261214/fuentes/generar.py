from transicion import *
import continuous_stream_pilot_v31 as authored
import _winapi,subprocess as sp,core as cc
def make():
 m=py.P3D()
 mid=pose(tile)[3]
 info={}
 for res in (1,1e13,1e15,3e15):
  lod=py.LOD();lod.resolution=res
  if res==1e13:
   lod.properties.update({'damage':'no','class':'pond','autocenter':'0'})
  elif res==1e15:
   for q in obj(tile).lods[2].vertices:
    pt=py.Point();pt.coords=tuple(xyz(q));lod.points.append(pt)
  else:
   vis=res==1
   t=ramp(vis);info['vista' if vis else 'agua']=t
   p,ix=np.unique((t-mid).reshape(-1,3),axis=0,return_inverse=True)
   if vis:lod.properties['lodnoshadow']='1'
   authored.add_mesh(lod,p,ix.reshape(-1,3),p31.VIS_TEX if vis else p31.ROAD_TEX,p31.VIS_MAT if vis else '',upward_normal=not vis,uv=p[:,::2]/16.)
  m.lods.append(lod)
 return m,info
def build(root):
 m,info=make()
 project=root/'project';types=project/'tramos';types.mkdir(exist_ok=False,parents=True)
 for k in ['bin','Core','DZ']:
  target=(V/'proyecto04'/k).resolve(strict=True)
  _winapi.CreateJunction(str(target),str(project/k));assert target.samefile(project/k)
 path=types/Path(zid).name
 with path.open('xb')as f:m.write(f)
 np.savez(root/'curvas.npz',**info)
 row=dict(oid=tile,name=zid,source=sha(path),original=sha_old(),anterior=original,pose=pose(tile),caras=[len(l.faces)for l in m.lods])
 out=root/'native';(out/'output').mkdir(parents=True)
 resources=out/'resources/tramos';resources.mkdir(parents=True)
 cmd=cc.directory_command(project,out,path)
 cmd[6]='-textures='+str(resources);cmd[-1]='*.p3d'
 assert sha(cmd[0])==read(B/'inputs.json')['compiler']
 save(root/'author.json',dict(compiler=sha(cmd[0]),modelos=[row]))
 with (root/'native.log').open('wb')as f:
  x=sp.run(cc.raw_command(cmd),cwd=project,executable=cmd[0],stdin=sp.DEVNULL,stdout=f,stderr=sp.STDOUT,creationflags=sp.CREATE_NO_WINDOW)
 print(x.returncode);assert not x.returncode
 compiled=out/'output'/path.name
 row['compiled']=sha(compiled);md=od.ODOL.from_bytes(compiled.read_bytes(),strict=True)
 assert not md.lod_errors
 print(row['oid'],row['compiled'][:8],xyz(md.model_info.bounding_center),[(len(lod.faces),[hex(sec.special)for sec in lod.sections][:4]) for lod in md.lods])
 for field in ('bbox_min','bbox_max','geometry_center','bounding_center'):print(field,xyz(getattr(md.model_info,field)))
 print('detalle',[(l.textures,[q.material_name for q in l.materials])for l in md.lods])
 for j in (0,3):
  v=tri(md.lods[j],pose(tile));print(v.min((0,1)),v.max((0,1)))
 save(root/'models.json',[row])
def sha_old():return hashlib.sha256(data(original)).hexdigest()
if __name__=='__main__':build(P/sys.argv[1])