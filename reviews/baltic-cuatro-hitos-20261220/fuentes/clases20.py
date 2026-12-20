"""Registrar como House los MLOD de paisaje que declaran una clase de mapa en su config."""
from cuatro import *
import control20 as c,subprocess as sp
from campo20 import save as constancia
from lotes20 import pieza
py=c.pie.py
def bytes_mlod(m):
 b=io.BytesIO();m.write(b);return b.getvalue()
def clase(data):
 m=py.P3D(io.BytesIO(data))
 g,=[q for q in m.lods if py.classify_lod_resolution(q.resolution)=='geometry']
 assert 'class'not in g.properties and g.properties.get('autocenter')=='0' and bytes_mlod(m)==data
 g.properties['class']='house'
 raw=bytes_mlod(m)
 m=py.P3D(io.BytesIO(raw))
 t,=[q for q in m.lods if py.classify_lod_resolution(q.resolution)=='geometry']
 assert t.properties.pop('class')=='house'and bytes_mlod(m)==data
 return raw
def compilar(root,d,pre):
 p=d.parent;dest=root/'native'/pre;out=dest/'output'
 out.mkdir(exist_ok=True,parents=True)
 td=dest/'resources'/pre;td.mkdir(parents=True,exist_ok=True)
 cmd=sec.cc.directory_command(p,dest,d/(pre+'.p3d'))
 assert cmd[6].startswith('-textures=')and Path(cmd[0])==sec.BIN and sha(sec.BIN)==sec.PINBIN
 cmd[6]='-textures='+str(td);cmd[-1]='*.p3d'
 com=sec.cc.raw_command(cmd);rc=dest/'motor.log'
 if not rc.exists():
  with rc.open('xb')as log:
   proc=sp.Popen(com,cwd=p,executable=str(sec.BIN),stdin=sp.DEVNULL,stdout=log,stderr=sp.STDOUT,creationflags=sp.CREATE_NO_WINDOW)
   print(pre,'Binarize',proc.pid,flush=True)
   ret=proc.wait()
  assert ret==0,ret
 assert {f.name for f in out.glob('*.p3d')}=={f.name for f in d.glob('*.p3d')}
 return out,sha(rc)
def equivalente(original,compilado):
 a,b=[c.od.ODOL.from_bytes(raw,strict=True)for raw in [original,compilado]]
 assert not a.lod_errors and not b.lod_errors and np.array_equal(a.resolutions,b.resolutions)
 def vec(v):return (v.x,v.y,v.z)
 assert vec(a.model_info.bounding_center)==vec(b.model_info.bounding_center)
 def todos(ar):return [[getattr(q,k,None)for k in q.__slots__]for q in ar]
 def datos(l):
  # Binarize puede permutar secciones. Identificar las caras por el orden
  # orientado de sus vértices y el material asignado, nunca por el índice de sección.
  mat=[m.material_name for m in l.materials]
  grupos={};caras={};secciones=[]
  for j,s in enumerate(l.sections):
   tag=(s.special,s.mat_name,mat[s.material_index]if s.material_index>=0 else '',l.textures[s.texture_index]if s.texture_index>=0 else '',s.min_bone,s.bones_count,tuple(s.area_over_tex))
   secciones.append(tag)
   for i in s.get_face_indices(l.faces):
    assert i not in caras
    caras[i]=(tuple(l.faces[i].vertex_indices),tag)
  assert len(caras)==len(l.faces)
  for s in l.named_selections:
   assert s.name not in grupos
   grupos[s.name]=(s.is_sectional,sorted(secciones[j]for j in s.sections),sorted(caras[j]for j in s.selected_faces),s.selected_vertices,s.vertex_weights)
  return dict(vert=[vec(v)for v in l.vertices],caras=sorted(caras.values()),
   texturas=sorted(l.textures),materiales=sorted(mat),grupos=sorted(secciones),uv=todos(l.uv_sets),
   normales=l.normal_raw,st=l.st_raw,sel=grupos)
 niveles=[]
 for x,y in zip(a.lods,b.lods,strict=True):
  p=dict(x.named_properties)
  if abs(x.resolution/1e13-1)<1.e-5:p['class']='house'
  assert p==dict(y.named_properties),(x.resolution,p,y.named_properties)
  u,v=datos(x),datos(y)
  cambios=[k for k in u if u[k]!=v[k]]
  assert not cambios,(x.resolution,cambios)
  niveles.append([float(x.resolution),len(x.vertices),len(x.faces)])
 return niveles
def construir(root):
 assert root.name.startswith('clases') and root.name[6:].isdigit()
 p=root/'project';p.mkdir(exist_ok=True,parents=True)
 sec.vinculos(p)
 c.AUT=p;c.PRO=root/'modelos'
 meta={}
 for k in (8,10,13):
  ficha=read(pieza(k));pre=ficha['ficha']['pre'];item=ficha['paquete']
  d=p/pre;fuente={}
  for n,pin in item['fuente'].items():
   raw=(AUT/pre/n).read_bytes();assert code(raw)==pin
   f=grabar(d/n,clase(raw)if n.endswith('.p3d')else raw);fuente[n]=sha(f)
  out,log=compilar(root,d,pre)
  anterior=BASE/item['paquete']
  assert sha(anterior)==item['pbo']
  h,tabla,atr=table(anterior);cab=bytearray(h);control={};m=c.PRO/pre
  comp={};nativos={}
  with anterior.open('rb') as f:
   for n,o in tabla.items():
    raw=get(f,o)
    assert item['compilado'][n]==code(raw) and not o.original
    if n.endswith('.p3d'):
     nuevo=(out/n).read_bytes()
     control[n]=equivalente(raw,nuevo);raw=nuevo
     struct.pack_into('<I',cab,o.fields+16,len(raw))
    cab+=raw;comp[n]=code(raw)
    grabar(m/n,raw)
    if n.endswith('.p3d'):
     key,a=c.contrastar(d/n)
     assert a['extra']==ficha['comparacion'][key]['extra']
     assert a['mlod']==fuente[n] and a['odol']==comp[n]
     nativos[key]=a
     print(n,'solo propiedad class=house',comp[n][:8],flush=True)
  for n in ('config.cpp','model.cfg','$PBOPREFIX$'):grabar(m/n,(d/n).read_bytes())
  r=grabar(root/item['paquete'],cab+b'\0'+hashlib.sha1(cab).digest())
  _,actual,att=table(r);assert list(actual)==list(tabla) and att==atr
  with r.open('rb')as f:
   for n,o in actual.items():assert code(get(f,o))==comp[n]
  assert {n for n,h in comp.items()if item['compilado'][n]!=h}==set(control)
  meta[pre]=dict(padre=item['pbo'],paquete=dict(item,pbo=sha(r),compilado=comp,fuente=fuente),control=control,comparacion=nativos,log=log,compilador=sec.PINBIN)
 constancia(EV/(root.name+'.json'),meta)
if __name__=='__main__':construir(Z/sys.argv[1])
