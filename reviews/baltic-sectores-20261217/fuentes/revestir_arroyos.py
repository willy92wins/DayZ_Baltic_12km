from releer_sur import *
def preparar_terminacion(tag,arte,anterior='cauces3'):
 origen=D/anterior;out=D/tag;pintura=D/arte
 x=read(pintura/'obra.json');pines=x['archivos']
 save(out/'texturas.json',x)
 for nombre,pin in pines.items():
  b=(pintura/'project'/nombre).read_bytes()
  assert code(b)==pin
  put(out/'project'/nombre,b)
 for f in (pintura/'pesos').glob('*.png'):put(out/'pesos'/f.name,f.read_bytes())
 for k in (s13,s14):
  save(out/(k+'-mezcla.json'),x['mascaras'][k])
  put(out/(k+'-fuente.npz'),(origen/(k+'-fuente.npz')).read_bytes())
 d=read(origen/'fuentes.json')
 assert len(d['objetos'])==21
 for n,q in d['objetos'].items():
  b=(origen/'project/rail'/n).read_bytes()
  assert code(b)==q['mlod']
  put(out/'project/rail'/n,b)
 save(out/'fuentes.json',d)
 if not(out/'native.log').exists():compilador(out)
 return d
def identidad(tag,anterior='cauces3'):
 base=D/anterior;work=D/tag;d=read(base/'obra.json');o=read(work/'obra.json')
 ncar=np.zeros(4,'i');checks={}
 for n,r in d['objetos'].items():
  origen=(base/'native/output'/n).read_bytes()
  got=(work/'native/output'/n).read_bytes()
  assert code(origen)==r['actual']and code(got)==o['objetos'][n]['actual']!=code(origen)
  assert r['mlod']==o['objetos'][n]['mlod']
  new=r'dz\rocks\data\maintextures\terrain\cp_gravel_co.paa'.encode('ascii')
  if anterior=='cauces6':
   s=r'surpaso13_mc.paa'if n.startswith('tributary_100_2_')else r'surpaso14_mc.paa'
   new=s.encode('ascii')
  assert new in got and not new in origen
  v,q=leer_modelo(origen);u,p=leer_modelo(got)
  for j,(a,b)in enumerate(zip(v.lods,u.lods)):
   assert np.array_equal(q[j],p[j]),(n,j)
   assert a.textures==b.textures and [m.material_name for m in a.materials]==[m.material_name for m in b.materials]
   assert len(a.uv_sets)==len(b.uv_sets) and all(np.array_equal(i.uv_data,l.uv_data) for i,l in zip(a.uv_sets,b.uv_sets))
   assert a.normal_raw==b.normal_raw and a.vertex_raw==b.vertex_raw
   def aristas(l):
    return Counter((s.texture_index,s.material_index,tuple(l.faces[k].vertex_indices))for s in l.sections for k in s.get_face_indices(l.faces))
   assert aristas(a)==aristas(b),(j,n)
   if a.named_selections:
    assert [f.vertex_indices for f in a.faces]==[f.vertex_indices for f in b.faces]
   assert [(f.name,list(f.selected_vertices),list(f.selected_faces))for f in a.named_selections]==[(f.name,list(f.selected_vertices),list(f.selected_faces))for f in b.named_selections]
   ncar[j]+=len(a.faces)
  checks[n]=dict(anterior=code(origen),nuevo=code(got),mlod=r['mlod'])
 for k in (s13,s14):
  with np.load(work/(k+'-lectura.npz'))as b,np.load(base/(k+'-lectura.npz'))as a:
   assert set(a.files)==set(b.files)and all(np.array_equal(a[i],b[i])for i in a.files)
 for f in ['control_cauces.json','control_terreno.json']:
  put(work/f,(base/f).read_bytes())
 print('Idénticas por material e índices orientados',ncar)
 save(work/'uniformidad.json',dict(entrada=base.name,caras_identicas=ncar,modelos=checks,lectura_material_incrustado=True))
if __name__=='__main__':
 tag=sys.argv[1]
 preparar_terminacion(tag,sys.argv[2])
 if not(D/tag/'obra.json').exists():revision(tag,'taller','cauces3/agrupaciones')
 identidad(tag)
