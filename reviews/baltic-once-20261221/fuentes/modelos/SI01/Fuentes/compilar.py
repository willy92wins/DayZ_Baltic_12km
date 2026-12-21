from cafe import *
import struct,copy,shutil,re,sys,io
from collections import defaultdict
LIB=Path(os.environ['BALTIC_LECTOR'])
sys.path.insert(0,str(LIB))
import py3d_frozen as py
STAGE=BOX/'nativo';PROJECT=STAGE/'proyecto';FILES=PROJECT/PRE;PACK=STAGE/'pack'/PRE
def write_model():
 model=py.P3D()
 for res in (1,2,4,10000,1e13,3e15,6e15,7e15):
  lod=py.LOD();lod.resolution=float(res)
  if res==1e13:lod.properties.update({'class':'house','autocenter':'0','map':'house','damage':'no'})
  if res<=4:lod.properties['prefershadowvolume']='0'
  model.lods.append(lod);weld={};normals={}
  for name,k,v,faces,tier,col,road,show in sorted(parts,key=lambda p:(p[1]=='vidrio',p[1])):
   vis=res<=4
   if vis and (tier<res or not show):continue
   if res==3e15 and not road:continue
   if res in (1e13,6e15,7e15,10000) and (not col or (res in (10000,6e15) and k=='vidrio')):continue
   sel=None;ids=[]
   if res in (1e13,6e15,7e15):
    sel=py.Selection(lod.points,lod.faces);lod.selections['Component%03d'%(len(lod.selections)+1)]=sel
   for px in v[:,[0,2,1]]:
    key=tuple(px.round(6))
    if sel is None and res!=10000 and key in weld:idx=weld[key]
    else:
     pt=py.Point();pt.coords=tuple(px);pt.mass=20 if res==1e13 else None
     idx=len(lod.points);lod.points.append(pt)
     if sel is not None:sel.points[pt]=1
     else:weld[key]=idx
    ids.append(idx)
   shading=smooth_normals(v,faces) if vis and name in SMOOTH else None
   for f in faces:
    use=[f] if len(f)==3 or res!=10000 else [f[:3],[f[0],f[2],f[3]]]
    for indices in use:
     p=v[indices];n=np.cross(p[1]-p[0],p[2]-p[0]);n/=np.linalg.norm(n);n=n[[0,2,1]]
     if res!=3e15:n=-n
     nk=tuple(n.round(6))
     if nk not in normals:normals[nk]=len(lod.facenormals);lod.facenormals.append(tuple(n))
     face=py.Face(lod.points,lod.facenormals)
     if vis:face.texture,face.material=pair(k)
     if res==3e15:face.texture=r'dz\surfaces\data\roadway\ceramic_tiles_int.paa'
     if res==7e15:
      material={'vidrio':'glass_house','estuco':'concrete','azulejo':'bricks','mosaico':'bricks','madera':'wood','terrazo':'concrete'}.get(k,'metalplate')
      path=f'data/data/penetration/{material}.rvmat'
      if (DZ/path).is_file():face.material=('dz/'+path).replace('/','\\')
     face.flags=0
     for i,uv in zip(indices,texcoords(name,k,p) if vis else [(0,0)]*len(p)):
      normal_key=nk
      if shading is not None:
       raw=shading[i]
       if np.linalg.norm(raw)>.99:
        normal_key=tuple((-raw[[0,2,1]]).round(6))
        if normal_key not in normals:normals[normal_key]=len(lod.facenormals);lod.facenormals.append(normal_key)
      z=py.Vertex(lod.points,lod.facenormals);z.point_index=ids[i];z.normal_index=normals[normal_key];z.uv=(uv[0],1-uv[1]);face.vertices.append(z)
     lod.faces.append(face)
     if sel is not None:sel.faces[face]=1
     if vis and k in ('vidrio','lino','carta','reloj'):
      rev=py.Face(lod.points,lod.facenormals);rev.vertices=[]
      nk2=tuple(-np.array(nk));revnorm=normals.setdefault(nk2,len(lod.facenormals))
      if revnorm==len(lod.facenormals):lod.facenormals.append(nk2)
      for old in reversed(face.vertices):
       vertex=copy.copy(old);vertex.normal_index=revnorm;rev.vertices.append(vertex)
      rev.texture=face.texture;rev.material=face.material;lod.faces.append(rev)
  print('LOD',res,len(lod.points),len(lod.faces),flush=True)
 with (MOD/(PRE+'.p3d')).open('wb') as fp:model.write(fp)
def native():
 for p in (FILES,PACK,STAGE/'textures',OUT/('@'+PRE)/'Addons'):p.mkdir(parents=True,exist_ok=True)
 for f in MOD.iterdir():
  if f.is_file():shutil.copyfile(f,FILES/f.name)
 refs={x for k in MAT for x in pair(k) if x.startswith('dz\\')}
 refs.update('dz\\data\\data\\penetration\\'+k+'.rvmat' for k in ['bricks','wood','concrete','metalplate','glass_house'] if (DZ/('data/data/penetration/'+k+'.rvmat')).exists())
 refs.add(r'dz\surfaces\data\roadway\ceramic_tiles_int.paa')
 for path in list(refs):
  if path.endswith('.rvmat'):
   data=(DZ/path[3:]).read_bytes()
   for g in re.findall(rb'dz\\[a-zA-Z0-9_./\\-]+\.(?:paa|bisurf)',data,re.I):
    refs.add(g.decode('ascii').lower())
 for path in refs:
  src=DZ/path[3:];dst=PROJECT/path
  assert src.is_file(),src
  dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
 bin=TOOLS/'Binarize/binarize.exe'
 cmd=f'"{bin}" -targetBonesInterval=56 -maxProcesses=1 -always -silent -addon="{PROJECT}" -textures="{STAGE/"textures"}" -binpath="{bin.parent}" "{FILES}" "{PACK}" "{PRE}.p3d"'
 for old in [PACK/(PRE+'.p3d'),OUT/('@'+PRE)/'Addons'/(PRE+'.pbo')]:
  if old.is_file():old.unlink()
 with (STAGE/'motor.log').open('wb') as log:
  subprocess.run(cmd,executable=bin,cwd=PROJECT,stdout=log,stderr=subprocess.STDOUT,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
 assert b'Too many vertices' not in (STAGE/'motor.log').read_bytes()
 assert (PACK/(PRE+'.p3d')).read_bytes()[:8]==b'ODOL'+struct.pack('<I',56)
 for f in MOD.glob('*.paa'):shutil.copyfile(f,PACK/f.name)
 subprocess.run([TOOLS/'CfgConvert/CfgConvert.exe','-bin','-dst',PACK/'config.bin',FILES/'config.cpp'],cwd=BOX,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
 subprocess.run([TOOLS/'PboUtils/FileBank.exe','-property','prefix='+PRE,'-property','product=dayz ugc','-dst',OUT/('@'+PRE)/'Addons',PACK],cwd=BOX,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
if __name__=='__main__':
 MOD.mkdir(exist_ok=True,parents=True)
 (MOD/'config.cpp').write_text('class CfgPatches { class blt_once_si01 {units[]={"Land_BLT_Once_SI01"};weapons[]={};requiredVersion=0.1;requiredAddons[]={"DZ_Data","DZ_Structures"};};};\nclass CfgVehicles {class HouseNoDestruct; class Land_BLT_Once_SI01: HouseNoDestruct {scope=2;displayName="Sillamae Promenade Cafe";model="\\blt_once_si01\\blt_once_si01.p3d";};};')
 (MOD/'model.cfg').write_text('class CfgSkeletons {}; class CfgModels { class blt_once_si01 {sectionsInherit="";sections[]={};skeletonName="";};};')
 (MOD/'$PBOPREFIX$').write_text(PRE)
 build();write_model();native()
