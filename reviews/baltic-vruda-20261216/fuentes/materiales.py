from contraste import *
def material(raw,label):
 search=label.encode('ascii')+b'\0'
 assert raw.count(search)==1,label
 a=raw.index(search)
 r=od.BisReader(raw,a)
 k=od.EmbeddedMaterial.read(r)
 assert k.material_name==label
 return raw[a:r.pos]
def other(raw):
 o=od.ODOL.from_bytes(raw,strict=True);l=o.lods[0]
 m={};refs={};uv=np.array(l.uv_sets[0].uv_data).reshape(-1,2)
 for s in l.sections:
  tex=l.textures[s.texture_index]
  if grava(tex):continue
  name=l.materials[s.material_index].material_name
  m[tex]=dict(nombre=name,bytes=code(material(raw,name)),special=int(s.special))
  for f in sel(l,s):
   for j in f.vertex_indices:
    p=tuple(xyz(l.vertices[j]));norm=tuple(xyz(l.normals[j]))
    k=(tex,p,norm)
    refs.setdefault(k,[]).append(uv[j])
 return m,refs
def compare_non_gravel(letter):
 root=D/letter
 report={}
 for i in siteids:
  a=data(model(i))
  b=(root/'native/output'/Path(model(i)).name).read_bytes()
  m0,rf=other(a);m1,rl=other(b)
  assert m1==m0 and rf.keys()==rl.keys(),(i,m0==m1,len(rf.keys()-rl.keys()))
  amax=max(np.abs(np.sort(rf[k],axis=0)-np.sort(rl[k],axis=0)).max()for k in rf)
  report[str(i)]=dict(materiales_iguales=m0,normales_con_posicion=len(rl),delta_uv0=float(amax))
 print('Materiales ajenos a la grava',len(report),sum(len(q['materiales_iguales'])for q in report.values()),'variación UV',max(q['delta_uv0']for q in report.values()))
 print('Advertencia piedra',[(q['nombre'],q['bytes'][:10])for q in report['19394389']['materiales_iguales'].values()])
 save(root/'materiales.json',report)
if __name__=='__main__':compare_non_gravel(sys.argv[1])
