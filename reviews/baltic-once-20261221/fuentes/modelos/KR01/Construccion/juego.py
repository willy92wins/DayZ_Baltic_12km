from estacion import *
from materia import *
import io, _winapi, shutil, json, zipfile, hashlib
import py3d_frozen as py
from odol_reader import ODOL
GEOM,ROAD,VIEW,FIRE,SHADOW=1e13,3e15,6e15,7e15,1e4
def faces(ids):
 if len(ids)<=4:return [list(ids)]
 return [[ids[0],ids[i],ids[i+1]] for i in range(1,len(ids)-1)]
def level(res):
 lod=py.LOD();lod.resolution=float(res);lod.properties['autocenter']='0'
 if res in (GEOM,VIEW):lod.properties.update({'class':'house','map':'house','damage':'no'})
 return lod
def point(lod,p,mass=None):
 pt=py.Point();pt.coords=tuple(p);pt.mass=mass;lod.points.append(pt);return len(lod.points)-1
def face(lod,ids,p,uv,tex='',mat='',s=None,rev=False,suaves=None):
 n=unit(np.cross(p[1]-p[0],p[2]-p[0]));ni=len(lod.facenormals);lod.facenormals.append(tuple(-n if rev else n))
 f=py.Face(lod.points,lod.facenormals);f.texture=tex;f.material=mat
 for esquina,(idx,st) in enumerate(zip(ids,uv)):
  if suaves is not None:
   nn=suaves[esquina]
   assert nn@n>.66
   ni=len(lod.facenormals);lod.facenormals.append(tuple(nn))
  v=py.Vertex(lod.points,lod.facenormals);v.point_index=idx;v.normal_index=ni;v.uv=tuple(st);f.vertices.append(v)
 lod.faces.append(f)
 if s is not None:s.faces[f]=1

# Normales de dibujo para cilindros, asas, corchos y aros. Respetar cantos de 48 grados o más.
def redondeos(n,v,pol):
 nombres={'Corona con cintas','Cabo en adujas','Boyarín de corcho pintado','Caja de manómetro',
 'Cántaro repujado','Nervio de cántaro','Muñón del cántaro','Asa de la tapa','Arco oscilante de transporte',
 'Tanque horizontal','Aro de la camisa','Volante de cierre','Grifo de lavado','Colector','Salida del tanque',
 'Retorno exterior','Vástago','Cuadrante de balanza','Registro superior','Reflector esmaltado'}
 if n not in nombres:return
 # La inversión Y-Z del exportador cambia el signo del producto vectorial.
 w=v[:,[0,2,1]]
 ns=[];ady=[[]for p in w]
 for ix,f in enumerate(pol):
  a,b,c=w[list(f[:3])]
  ns.append(unit(np.cross(b-a,c-a)))
  for j in f:ady[j].append(ix)
 ns=np.array(ns)
 res=[]
 for ix,f in enumerate(pol):
  d={}
  for j in f:
   con=ns[ady[j]]
   su=unit(con[(con@ns[ix])>.6691306].sum(0))
   assert np.isfinite(su).all() and su@ns[ix]>.66
   d[j]=su
  res.append(d)
 return res

def mlod():
 model=py.P3D()
 for i in [1,2,3,4]:
  lod=level(i);pcs,road=build(i);seen={}
  for n,k,v,pol,phys,uv in sorted(pcs,key=lambda q:(q[1]=='vidrio',q[1])):
   suaves=redondeos(n,v,pol)
   for j,ff in enumerate(pol):
    if n.startswith('Tablero del umbral') and j>0 and not (j>=2 and any(np.allclose(v[list(ff),axis],z) for axis,z in [(1,-5.),(1,5.),(0,.4),(0,2.6),(0,-3.875),(0,-2.125)])):continue
    # Omit only the buried ends of slender rods and the joints inside continuous ropes.
    if j<2 and not phys and n in {'Relinga de redes','Peso del paño','Rabiza de salvavidas','Balaustre','Pie de pasamanos','Pasamanos de escala','Guardacuerpo','Antepecho de giro','Junta engatillada','Montante del mirador','Montante lateral','Travesaño','Poste de descansillo','Pie de estante','Pilar de galería','Pata de banco','Nudo cruzado','Tensor de antena','Zanca','Jabalcón bajo descansillo','Suspensión de lámpara','Cruz de San Andrés','Riostra alta','Tornapunta','Pendolón','Par de cercha'}:continue
    for sub in faces(range(len(ff))):
     inds=[ff[a]for a in sub];p=v[inds][:,[0,2,1]];u=mapped(k,v,inds,[uv[j][a]for a in sub] if uv else None);keys=[]
     for x in p:
      key=tuple(x.round(6))
      if key not in seen:seen[key]=point(lod,x)
      keys.append(seen[key])
     face(lod,keys,p,u,*routes(k),suaves=[suaves[j][jj] for jj in inds] if suaves is not None else None)
  model.lods.append(lod)
 pcs,road=build()
 for res in [SHADOW,GEOM,ROAD,VIEW,FIRE]:
  l=level(res)
  if res==ROAD:
   for q in road:
    p=q[:,[0,2,1]];face(l,[point(l,t)for t in p],p,p[:,[0,2]]*.25,r'dz\surfaces\data\roadway\wood_planks_ext.paa',rev=True)
  else:
   for n,k,v,pol,phys,uv in pcs:
    if not phys:continue
    s=None if res==SHADOW else py.Selection(l.points,l.faces)
    w=v[:,[0,2,1]];idx=[point(l,q,12 if res==GEOM else None)for q in w]
    if s is not None:
     for j in idx:s.points[l.points[j]]=1
    for polygon in pol:
     for q in (faces(polygon) if res!=SHADOW or len(polygon)!=4 else [[polygon[0],polygon[1],polygon[2]],[polygon[0],polygon[2],polygon[3]]]):
      physmat='concrete' if k=='piedra' else 'wood'
      mt='dz\\data\\data\\penetration\\'+physmat+'.rvmat' if res==FIRE else ''
      assert not mt or (ROOT/mt).is_file()
      face(l,[idx[t]for t in q],w[q],[(0.,0.),(1.,0.),(1.,1.),(0.,1.)],mat=mt,s=s)
    if s is not None:l.selections['Component%04d'%(len(l.selections)+1)]=s
  model.lods.append(l)
 src=SRC/(PRE+'.p3d')
 with src.open('wb') as fp:model.write(fp)
 with src.open('rb') as fp:model._verify_against(py.P3D(fp))
 print('MLOD',[(l.resolution,len(l.faces))for l in model.lods],flush=True)
def config():
 (SRC/'$PBOPREFIX$').write_text(PRE)
 (SRC/'config.cpp').write_text('class CfgPatches {class '+PRE+' {units[]={"Land_BLT_Once_KR01"};weapons[]={};requiredVersion=0.1;requiredAddons[]={"DZ_Data","DZ_Structures"};};};\nclass CfgVehicles {class HouseNoDestruct;class Land_BLT_Once_KR01: HouseNoDestruct {scope=2;displayName="Kronstadt - Rescue Station 01";model="\\'+PRE+'\\'+PRE+'.p3d";};};')
 (SRC/'model.cfg').write_text('class CfgSkeletons {};class CfgModels {class Default {sectionsInherit="";sections[]={};skeletonName="";};class '+PRE+': Default {};};')
def compile():
 work=BOX/'native';project=work/'project';d=project/PRE;dest=work/'compiled';stage=work/'stage'/PRE;resources=work/'resources'
 for q in [d,dest,stage,resources]:q.mkdir(parents=True,exist_ok=True)

 # Escenario local mínimo y desechable. Únicamente rutas utilizadas por el objeto.
 import re
 paths=set()
 for k in roles:
  tex,mt=routes(k)
  if tex.startswith('dz'):paths.add(tex)
  if mt.startswith('dz'):paths.add(mt)
 for rv in SRC.glob('*.rvmat'):
  paths.update(re.findall(r'"(dz[^"]+)"',rv.read_text(encoding='ascii'),re.I))
 for name in ['wood','concrete']:
  paths.add('dz/data/data/penetration/'+name+'.rvmat')
 for name in list(paths):
  if name.lower().endswith('.rvmat'):
   for x in re.findall(rb'dz[\\/][a-zA-Z0-9_./\\-]+\.(?:paa|bisurf)',(ROOT/name).read_bytes(),re.I):
    paths.add(x.decode('ascii'))
 paths.add('dz/surfaces/data/roadway/'+('wood_planks_ext.paa'if PRE.endswith('kr01')else'ceramic_tiles_int.paa'))
 for rel in paths:
  out=project/rel
  assert out.resolve().is_relative_to(project.resolve())and (ROOT/rel).resolve().is_relative_to((ROOT/'dz').resolve())
  out.parent.mkdir(parents=True,exist_ok=True)
  if not out.exists():shutil.copyfile(ROOT/rel,out)
 for src in SRC.iterdir():shutil.copyfile(src,d/src.name)
 bin=TOOLS/'Binarize/binarize.exe'
 cmd=f'"{bin}" -targetBonesInterval=56 -maxProcesses=1 -always -silent -addon="{project}" -textures="{resources}" -binpath="{bin.parent}" "{d}" "{dest}" "{PRE}.p3d"'
 with (work/'motor.log').open('wb')as f:subprocess.run(cmd,cwd=project,executable=str(bin),creationflags=subprocess.CREATE_NO_WINDOW,stdout=f,stderr=subprocess.STDOUT,check=True)
 shutil.copyfile(dest/(PRE+'.p3d'),stage/(PRE+'.p3d'))
 for path in SRC.glob('*.paa'):shutil.copyfile(path,stage/path.name)
 for path in list(SRC.glob('*.rvmat'))+[SRC/'config.cpp']:
  dst=stage/('config.bin' if path.suffix=='.cpp' else path.name)
  native([TOOLS/'CfgConvert/CfgConvert.exe','-bin','-dst',dst,path])
 dest=OUT/('@'+PRE)/'Addons';native([TOOLS/'PboUtils/FileBank.exe','-property','prefix='+PRE,'-property','product=dayz ugc','-dst',dest,stage])
def verify():
 from bis_reader import BisReader
 pbo=OUT/('@'+PRE)/'Addons'/(PRE+'.pbo');bb=pbo.read_bytes();s=io.BytesIO(bb)
 def z():return b''.join(iter(lambda:s.read(1),b'\0')).decode()
 assert z()=='';method,*_=struct.unpack('<5I',s.read(20));assert method==0x56657273
 prop={}
 while (key:=z()):prop[key]=z()
 assert prop['prefix']==PRE
 files={}
 while True:
  name=z();m,orig,off,ts,ln=struct.unpack('<5I',s.read(20))
  if not name:break
  files[name]=(m,ln)
 items={}
 for key,(m,ln)in files.items():
  b=s.read(ln);assert m==0,(key,m)
  items[key]=b
 assert items['config.bin'][:4]==b'\x00raP'
 data=items[PRE+'.p3d'];assert data[:8]==b'ODOL8\0\0\0'
 o=ODOL.from_bytes(data,strict=True);assert not o.lod_errors
 c=o.model_info.bounding_center;c=np.array([c.x,c.y,c.z]);lods=[]
 for h,l in zip(o.resolutions,o.lods):
  v=np.array([(p.x,p.y,p.z)for p in l.vertices])+c
  lods.append(dict(res=h,vertices=len(v),faces=len(l.faces),triangles=sum(len(f.vertex_indices)-2 for f in l.faces),sections=len(l.sections),properties=l.named_properties))
  if np.isclose(h,GEOM):assert dict(l.named_properties)['map']=='house';solid=l
  if np.isclose(h,ROAD):road=l
  if h==1:bounds=[v.min(0).tolist(),v.max(0).tolist()]
 points=np.array([[p.x,p.y,p.z]for p in road.vertices])+c
 records=[]
 measurements=json.loads((HERE/'perfil_umbrales.json').read_text())
 for x,y,z in measurements['plaza']+measurements['servicio']:
  q=np.array([x,y,z]);j=np.linalg.norm(points-q,axis=1).argmin();err=float(np.linalg.norm(points[j]-q));assert err<.002,(q,points[j],err)
  records.append(dict(design=q.tolist(),compiled=points[j].tolist(),error=err))
 for k in roles:
  tex,mat=routes(k)
  for path in [tex,mat]:
   if path.startswith('dz'):assert (ROOT/path).is_file()
   else:assert Path(path).name in items
  assert tex.encode() in data and mat.encode() in data
 report=dict(prefix=prop['prefix'],className='Land_BLT_Once_KR01',bounding_center=c.tolist(),bounds=bounds,doors=records,levels=lods,pbo_files=list(items),sha256=hashlib.sha256(bb).hexdigest())
 (OUT/'Verificacion.json').write_text(json.dumps(report,indent=2))
 print(report['sha256'],lods,flush=True)
if __name__=='__main__':
 if len(sys.argv)==1:config();mlod();compile()
 verify()


