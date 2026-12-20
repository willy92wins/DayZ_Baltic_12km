from taller_madera import *
from madera import material
import math
madera=r'dz\structures\data\wood\planksold_01_co.paa'
def asignar(lod,j):
 # Seis caras por tabla. En origen la veta del mapa estaba perpendicular a la tabla y los agujeros de la chapa quedaban a la vista.
 wood=[f for f in lod.faces if f.texture==tablones]
 assert len(wood)%6==0
 tablas=[(5,30),(36,62),(68,98),(103,134),(139,164),(172,200),(210,241),(251,279),(286,311),(319,343),(349,369),(399,423),(451,475),(481,508)]
 for k in range(len(wood)//6):
  grupo=wood[k*6:k*6+6];a=min(v.point_index for f in grupo for v in f.vertices)
  assert sorted({v.point_index-a for f in grupo for v in f.vertices})==list(range(8))
  coords=np.array([v.coords for v in lod.points[a:a+8]])
  largo=np.linalg.norm(coords[0]-coords[1]);corto=np.linalg.norm(coords[0]-coords[2])
  rng=np.random.default_rng(35867+int(a)+k*499)
  if j==0 and largo>1.5 and .13<corto<.44:
   lo,hi=np.array(tablas[(k*11+k//7+int(a*.043))%len(tablas)])/512.
   ini=rng.uniform(.016,.273);fin=ini+rng.uniform(.58,.71)
   if k%4>1:ini,fin=fin,ini
  elif corto>1.15 and largo<.17:
   lo,hi=np.array(tablas[(k+3)%len(tablas)])/512.;ini=.09;fin=.816
  else:
   lo=.02;hi=.02+corto/3.42;ini=rng.uniform(-.17,.23);fin=ini+largo/3.06
  uv=np.array([[lo,ini],[lo,fin],[hi,ini],[hi,fin]])
  if corto>1.15 and largo<.17:uv=uv[[0,2,1,3]]
  uv=np.vstack([uv,uv+[.013,.018]])
  for f in grupo:
   f.texture=madera
   for v in f.vertices:v.uv=tuple(uv[v.point_index-a])
 con=[f for f in lod.faces if f.texture==ff.CON]
 for f in con:
  # Cada pareja de triángulos usa la misma zona de la losa. Nunca el margen negro del atlas de hormigón.
  uv=np.array([v.uv for v in f.vertices])
  if len(f.vertices)==3:
   d=np.c_[(uv[:,0]>.0001).astype(float),(uv[:,1]>np.mean(uv[:,1])).astype(float)]
  else:
   d=(uv-uv.min(0))/np.maximum(np.ptp(uv,axis=0),.001)
   if np.ptp(d,axis=0).min()<.005:d=np.array([[0,0],[1,0],[1,1],[0,1]])
  if len(np.unique(d,axis=0))!=len(f.vertices):
   d=np.array([[0,0],[1,0],[1,1],[0,1]])[:len(f.vertices)]
  dr=min(v.point_index for v in f.vertices)//2
  if dr%2:d[:,1]=1.-d[:,1]
  pal=np.array([.055,.128])+d*[.397,.798]
  assert np.min(pal[:,0])>=.05 and np.max(pal[:,0])<.459 and pal[:,1].min()>.11 and pal[:,1].max()<.94
  for v,c in zip(f.vertices,pal):v.uv=tuple(c)
 return len(wood)//6,len(con)
def autoria(root):
 assert (ff.P/madera).exists()and np.min(np.asarray(material(ff.CON))[65:477,26:233,:])>18
 carpeta=root/'project/rail';carpeta.mkdir(parents=True,exist_ok=True)
 inventario=piezas_taller()
 docs={}
 for n,(p,v)in inventario.items():
  b=p.read_bytes()
  assert code(b)==v['mlod']
  m=ff.py.P3D(io.BytesIO(b));aa=[]
  for j,l in enumerate(m.lods[:-3]):aa.append(asignar(l,j))
  if not np.any(aa):continue
  f=io.BytesIO();m.write(f);destino=carpeta/n;put(destino,f.getvalue())
  docs[n]=dict(ruta=v['ruta'],anterior=v['anterior'],anterior_visual=v.get('actual',v['anterior']),mlod_anterior=v['mlod'],mlod=sha(destino),obra=aa)
 print('cubiertas',len(docs),'tablas',sum(v['obra'][0][0]for v in docs.values()),'concreto',sum(v['obra'][0][1]for v in docs.values()),flush=True)
 assert not set(obras_base())-set(docs)
 save(root/'fuentes.json',docs)
 return docs
def firma(l):
 pts=np.array([xyz(q)for q in l.vertices],float).reshape(-1,3)
 iv=Counter(tuple(sorted(tuple(q)for q in pts[list(f.vertex_indices)].round(4))) for f in l.faces)
 return iv
def validar(root):
 data=read(root/'fuentes.json');orig=obras_base()
 for n,v in data.items():
  a=(orig[n][0]/'native/output'/n).read_bytes() if n in orig else recurso(v['ruta'])
  b=(root/'native/output'/n).read_bytes()
  assert code(a)==v['anterior_visual'] and v['mlod']==sha(root/'project/rail'/n)
  o,o2=[od.ODOL.from_bytes(k,strict=True)for k in (a,b)]
  assert not o.lod_errors and not o2.lod_errors and len(o.lods)==len(o2.lods)
  assert np.allclose(xyz(o.model_info.bounding_center),xyz(o2.model_info.bounding_center),atol=.000001,rtol=0.)
  for j,(l1,l2)in enumerate(zip(o.lods,o2.lods)):
   assert l1.resolution==l2.resolution and len(l1.faces)==len(l2.faces),(n,j,len(l1.faces),len(l2.faces))
   assert firma(l1)==firma(l2),(n,j,'forma')
   if j>=len(o.lods)-3:assert l1.textures==l2.textures
   elif v['obra'][j][0]:assert madera in l2.textures and tablones not in l2.textures
  assert code(b)!=code(a),n
  v.update(actual=code(b),caras=[len(z.faces)for z in o2.lods],coincidencia=True)
 print('identidad origen, caras y apoyos',len(data),sum(v['caras'][-1]for v in data.values()),flush=True)
 save(root/'obra.json',dict(compiler=binhash,objetos=data))
def hacer(root):
 if not (root/'fuentes.json').exists():autoria(root)
 if not (root/'native').exists():compilador(root)
 validar(root)
if __name__=='__main__':hacer(D/sys.argv[1])
