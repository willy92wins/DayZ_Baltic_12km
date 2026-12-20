from loteY import *
def secciones(l):
 out={}
 for s in l.sections:
  ids=[tuple(f.vertex_indices)for f in sel(l,s)]
  tex=l.textures[s.texture_index] if s.texture_index>=0 else ''
  mat0=l.materials[s.material_index].material_name if s.material_index>=0 else ''
  clave=tex,mat0,s.special,s.mat_name,s.min_bone,s.bones_count
  out.setdefault(clave,[]).extend(ids)
 assert sum(map(len,out.values()))==len(l.faces)
 return {k:collections.Counter(r)for k,r in out.items()}
def comprobar(a,b):
 assert len(a.lods)==len(b.lods)==4
 for j in (1,2,3):
  s=a.lods[j];t=b.lods[j]
  assert s.resolution==t.resolution and s.textures==t.textures
  assert s.vertex_raw==t.vertex_raw and s.normal_raw==t.normal_raw
  assert np.array_equal([xyz(q)for q in s.vertices],[xyz(q)for q in t.vertices])
  assert len(s.uv_sets)==len(t.uv_sets)
  for x,y in zip(s.uv_sets,t.uv_sets):assert np.array_equal(x.uv_data,y.uv_data)
  assert secciones(s)==secciones(t)
  assert [f.vertex_indices for f in s.faces]==[f.vertex_indices for f in t.faces]
  for l in (s,t):
   assert l.vbr_invalid['total']==0 and l.lod_end_ok
  def names0(l):return [(u.name,list(u.selected_faces),u.is_sectional,list(u.sections),list(u.selected_vertices),list(u.vertex_weights))for u in l.named_selections]
  assert names0(s)==names0(t)
def seleccionar():
 resumen={}
 for f in sorted((YROOT/'reglas').glob('*.json')):
  row=read(f);i=int(f.stem);n=Path(row['modelo']).name
  primera=YROOT/'alternativa'/n
  salida=YROOT/'native/output'/n
  build=dest if i in cambios else XROOT
  elegido=build/'native/output'/n
  assert sha(build/'project/tramos'/n)==sha(YROOT/'project/tramos'/n)==row['mlod']
  prev=odol(i)
  now=od.ODOL.from_bytes(elegido.read_bytes(),strict=True)
  comprobar(prev,now)
  anterior=primera if primera.exists()else salida
  otro=od.ODOL.from_bytes(anterior.read_bytes(),strict=True)
  assert secciones(otro.lods[3])==secciones(prev.lods[3])
  swap=[f.vertex_indices for f in otro.lods[3].faces]!=[f.vertex_indices for f in prev.lods[3].faces]
  resumen[f.stem]=dict(compilacion=build.name,original=sha(anterior),cara_mismo_material=True,anterior_reordena=swap,final=sha(elegido),orden_final_igual=True,vertices_iguales=True,visuales=len(now.lods[0].faces))
  assert len(now.lods[0].faces)==row['caras']
  print(i,build.name,sha(elegido)[:12],flush=True)
  del prev,now,otro;gc.collect()
 save(YROOT/'seleccion.json',resumen)
 for item,record in resumen.items():
  n=Path(model(int(item))).name
  primera=YROOT/'alternativa'/n
  salida=YROOT/'native/output'/n
  elegido=D/record['compilacion']/'native/output'/n
  assert primera.resolve().is_relative_to(YROOT) and salida.resolve().is_relative_to(YROOT)
  if not primera.exists():
   assert sha(salida)==record['original']
   primera.parent.mkdir(exist_ok=True)
   salida.rename(primera)
  assert sha(primera)==record['original']and sha(put(salida,elegido.read_bytes()))==record['final']
if __name__=='__main__':seleccionar()
