from compilar import *
from odol_reader import ODOL
import hashlib
def cstring(fp):return bytes(iter(lambda:fp.read(1)[0],0)).decode('ascii')
def inspect():
 pbo=OUT/('@'+PRE)/'Addons'/(PRE+'.pbo');crc=lambda b:hashlib.sha256(b).hexdigest()
 with pbo.open('rb') as f:
  assert cstring(f)=='';assert struct.unpack('<5I',f.read(20))[0]==0x56657273
  props={}
  while key:=cstring(f):props[key]=cstring(f)
  assert props['prefix']==PRE
  entries=[]
  while True:
   name=cstring(f);hdr=struct.unpack('<5I',f.read(20))
   if not name:break
   assert hdr[0]==0;entries.append((name,hdr[-1]))
  files={name:f.read(size) for name,size in entries}
 assert 'config.bin' in files and files['config.bin'][:4]==b'\0raP'
 assert set(files)=={p.name for p in PACK.iterdir() if p.is_file()}
 for name,data in files.items():assert (PACK/name).read_bytes()==data
 od=ODOL.from_bytes(files[PRE+'.p3d'],strict=True);assert not od.lod_errors
 cc=od.model_info.bounding_center;c=np.array([cc.x,cc.y,cc.z])
 def level(res):return next(l for r,l in zip(od.resolutions,od.lods) if np.isclose(r,res,rtol=1.e-6))
 def coords(l):return np.array([(v.x,v.y,v.z) for v in l.vertices])+c
 geo=level(1e13);road=level(3e15);gv=coords(geo);rv=coords(road);vv=coords(level(1))
 props=dict(geo.named_properties)
 assert props['class']=='house' and props['map']=='house' and props['autocenter']=='0'
 # Geometry sections split at hard edges. Named selections yield each convex component box.
 bounds=[]
 for sel in geo.named_selections:
  if sel.name.lower().startswith('component'):
   idxs=sel.selected_vertices or [i for f in sel.selected_faces for i in geo.faces[f].vertex_indices]
   assert idxs,sel
   pts=gv[idxs];bounds.append((pts.min(0),pts.max(0)))
 spec=json.loads((SRC/'Cotas.json').read_text('utf-8-sig'))
 entries=[]
 for d in spec['pasos']:
  x,y,z=d['origen'];w=d['luz']
  matches=[(a,b) for a,b in bounds if a[2]-.01<=z-np.sign(z)*.20<=b[2]+.01 and a[1]<1.8 and b[1]>.22]
  left=max(b[0] for a,b in matches if b[0]<x);right=min(a[0] for a,b in matches if a[0]>x)
  assert not any(a[0]<x<b[0] for a,b in matches)
  assert abs(right-left-w)<.004,(left,right,w)
  err=float(np.linalg.norm(rv-[x,y,z],axis=1).min())
  assert err<.001
  entries.append(dict(acceso=d['nombre'],punto=[x,y,z],error_contacto=err,jambas_x=[left,right],luz=right-left))
 # Entire author-defined ramp profile versus independently decoded world geometry.
 ramp=V(spec['vertices']);deviation=max(float(np.linalg.norm(rv-p,axis=1).min()) for p in ramp);assert deviation<.001
 cams=[{'toma':'paso','pos':[-8.75,1.55,-.42],'objetivo':[5.5,2.1,.1]},{'toma':'semillero','pos':[7.23,1.55,2.92],'objetivo':[8.75,1.12,3.92]}]
 for cam in cams:
  p=V(cam['pos']);assert not any(np.all(p>=lo-.20) and np.all(p<=hi+.20) for lo,hi in bounds)
 with (MOD/(PRE+'.p3d')).open('rb') as fp:
  mlod=py.P3D(fp)
  orphans={}
  for l in mlod.lods:
   used={v.point_index for face in l.faces for v in face.vertices}
   orphans[str(l.resolution)]=len(l.points)-len(used)
   assert orphans[str(l.resolution)]==0,(l.resolution,orphans)
   if l.resolution==10000:continue
   assert len(l.faces)==len(level(l.resolution).faces),(l.resolution,len(l.faces),len(level(l.resolution).faces))
  assert any(l.resolution==10000 for l in mlod.lods)
 lods=[dict(res=r,vertices=len(l.vertices),caras=len(l.faces),triangulos=sum(len(f.vertex_indices)-2 for f in l.faces),secciones=len(l.sections)) for r,l in zip(od.resolutions,od.lods)]
 assert lods[0]['triangulos']>lods[1]['triangulos']>lods[2]['triangulos']
 rr=level(1)
 for route in rr.textures:
  if not route:continue
  if route.lower().startswith('dz\\'):assert (DZ/route[3:]).is_file(),route
  else:assert route.split('\\')[-1] in files,route
 record=dict(pbo=crc(pbo.read_bytes()),odol=crc(files[PRE+'.p3d']),version=od.version,lods=lods,geometry=props,bounding_center=c.tolist(),limites=[vv.min(0).tolist(),vv.max(0).tolist()],componentes=len(bounds),accesos=entries,desvio_max_48_vertices=deviation,camaras=cams,texturas=rr.textures,archivos_pbo=list(files))
 record['puntos_mlod_sin_uso']=orphans
 record['sombras']={'shadow_volume_10000_fuente':True,'shadow_volume_10000_odol':any(r==10000 for r in od.resolutions),'sb_source':od.model_info.sb_source,'prefer_shadow_volume':od.model_info.prefer_shadow_volume,'min_shadow':od.model_info.min_shadow,'propiedades_visuales_odol':dict(rr.named_properties)}
 (OUT/'Verificacion.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),'utf-8')
 print(json.dumps(record,ensure_ascii=True),flush=True)
if __name__=='__main__':inspect()
