"""Comparar la edición de acabado con el ZIP de la báscula probada."""
from materia import *
import struct,io,hashlib,shutil,json
def entries(raw):
 s=io.BytesIO(raw)
 def cstr():
  buf=bytearray()
  while (ch:=s.read(1))!=b'\0':
   if not ch:raise ValueError('EOF')
   buf+=ch
  return buf.decode('ascii')
 assert cstr()=='' and struct.unpack('<5I',s.read(20))[0]==0x56657273
 props={}
 while (key:=cstr()):props[key]=cstr()
 assert props['prefix']==PRE
 sizes={}
 while True:
  name=cstr();method,_,_,_,size=struct.unpack('<5I',s.read(20))
  if not name:break
  assert method==0 and name not in sizes and Path(name).name==name
  sizes[name]=size
 return {name:s.read(size) for name,size in sizes.items()}
def freeze(v):
 if isinstance(v,(bytes,bytearray,memoryview)):return hashlib.sha256(v).hexdigest()
 if isinstance(v,(bool,float,int,str)) or v is None:return v
 if isinstance(v,(list,tuple)):return [freeze(x)for x in v]
 if isinstance(v,dict):return {k:freeze(x) for k,x in v.items()}
 d=vars(v) if hasattr(v,'__dict__') else {k:getattr(v,k)for k in v.__slots__}
 return freeze(d)
def run(baseline):
 from unittest.mock import patch
 from odol_reader import ODOL,LOD,EmbeddedMaterial
 from acero import DETAIL,TREAD
 import zipfile
 digest=lambda b:hashlib.sha256(b).hexdigest()
 pbo=OUT/('@'+PRE)/'Addons'/(PRE+'.pbo');mname=PRE+'.p3d'
 with zipfile.ZipFile(baseline) as z:
  before=entries(z.read(pbo.relative_to(OUT).as_posix()))
  src=SRC/mname;assert z.read(src.relative_to(OUT).as_posix())==src.read_bytes()
  assert z.read('Referencias/GR01.png')==(OUT/'Referencias/GR01.png').read_bytes()
 after=entries(pbo.read_bytes())
 dif={k for k in after if after[k]!=before[k]}
 assert dif=={mname,'tablero_co.paa','estria.rvmat','tablero.rvmat'},dif
 assert before.keys()-after.keys()=={'tablero_nohq.paa'}
 def split(data):
  ranges=[];active=[];readlod=LOD.read;readmat=EmbeddedMaterial.read
  def record_mat(reader):
   pos=reader.position;m=readmat(reader)
   if m.material_name.split(chr(92))[-1] in {'estria.rvmat','tablero.rvmat'}:active.append((pos,reader.position))
   return m
  def record_lod(reader,res):
   start=reader.position;active.clear();l=readlod(reader,res);chunks=[];at=start
   for a,b in active:chunks.append(data[at:a]);at=b
   chunks.append(data[at:reader.position])
   ranges.append((res,digest(b''.join(chunks)),len(active)))
   return l
  with patch.object(EmbeddedMaterial,'read',side_effect=record_mat),patch.object(LOD,'read',side_effect=record_lod):
   obj=ODOL.from_bytes(data,strict=True)
  return obj,ranges
 od_old,old=split(before[mname]);od,new=split(after[mname])
 # Binarize ordena grupos de dibujo al cambiar sus etapas. Comparar además
 # cada cara orientada con sus asignaciones y todos los datos de vértice.
 assert old[4:]==new[4:]
 assert od_old.resolutions==od.resolutions
 assert freeze(od_old.model_info.bounding_center)==freeze(od.model_info.bounding_center)
 def groups(l):
  out=[]
  for s in l.sections:
   ids=s.get_face_indices(l.faces)
   for i in ids:out.append((tuple(l.faces[i].vertex_indices),l.textures[s.texture_index],l.materials[s.material_index].material_name))
  assert len(out)==len(l.faces)
  return sorted(out)
 raw=[]
 for a,b in zip(od_old.lods[:4],od.lods[:4]):
  assert groups(a)==groups(b)
  keys=['proxies','sub_skeletons_to_skeleton','skeleton_to_sub_skeleton','b_min','b_max','b_center','b_radius','point_to_vertex','vertex_to_point','named_selections','named_properties','frames','clip','uv_sets','vertex_raw','normal_raw','st_raw','vbr_raw','neighbour_raw','textures']
  srcfields={k:freeze(getattr(a,k)) for k in keys};dstfields={k:freeze(getattr(b,k)) for k in keys}
  assert srcfields==dstfields
  srcfields['oriented_faces_and_materials']=groups(a)
  raw.append(digest(json.dumps(srcfields,sort_keys=True).encode()))


 assert b'tablero_nohq.paa' not in after[mname]
 for l in od.lods[:4]:
  for m in l.materials:
   if not m.material_name.endswith(('tablero.rvmat','estria.rvmat')):continue
   textures={st.texture.replace(chr(92),'/')for st in m.stage_textures}
   assert {TREAD+'_nohq.paa',TREAD+'_dtsmdi.paa',DETAIL}<=textures
   assert abs(m.specular.r-(.105 if m.material_name.endswith('tablero.rvmat') else .075))<.0001
 assert all(l.lod_end_ok for l in od.lods+od_old.lods)
 info={'MLOD_SHA256':digest(src.read_bytes()),'ODOL_SHA256':digest(after[mname]),'ODOL_original_SHA256':digest(before[mname]),'updated_members':sorted(dif),'removed_members':['tablero_nohq.paa'],'native_DZ_detail':[TREAD+'_nohq.paa',DETAIL,TREAD+'_dtsmdi.paa'],'physical_LODs_byte_identical':new[4:],'visual_geometry_uv_normals_oriented_faces_assignments_hashes':raw,'meshes_and_transforms_and_uv_before_after_in_blender':(BOX/'geometria_blend.txt').read_text().strip()}
 p=OUT/'Verificacion.json';q=json.loads(p.read_text());q['edicion_de_acabado']=info
 p.write_text(json.dumps(q,indent=2));print(json.dumps(info,indent=2))
if __name__=='__main__':run(Path(sys.argv[1]))





