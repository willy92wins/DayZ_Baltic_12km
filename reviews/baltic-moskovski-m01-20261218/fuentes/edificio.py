"""M01. Un único archivo de edificio, sin animaciones. Autor Z arriba → modelo local Y arriba."""
from base_m01 import *
from modelo import construir
from fabrica import normal,atlas
from recurso import py,cc,PINBIN,BIN,vinculos,blank
from materiales_juego import pareja
import subprocess as sp
PIEZA=MOD+'.p3d'
GEO=1e13;ROAD=3e15;VISTA=6e15;FUEGO=7e15;SOMBRA=1e4
def nuevo(res):
 l=blank(float(res))
 if res<=3:l.properties['lodnoshadow']='1'
 if res in (GEO,VISTA):
  l.properties['map']='building';l.properties['damage']='no';l.properties['class']='house'
 return l
def punto(l,q,sel=None,peso=None):
 p=py.Point();p.coords=tuple(q);p.mass=peso
 i=len(l.points)
 l.points.append(p)
 if sel is not None:sel.points[p]=1
 return i
def cara(l,ids,n,uv,tex='',mat='',sel=None):
 f=py.Face(l.points,l.facenormals)
 f.texture=tex;f.material=mat
 por_punto=np.ndim(n)==2
 if not por_punto:
  ni=len(l.facenormals);l.facenormals.append(tuple(n))
 for j,(idx,st) in enumerate(zip(ids,uv)):
  if por_punto:
   ni=len(l.facenormals);l.facenormals.append(tuple(n[j]))
  p=py.Vertex(l.points,l.facenormals)
  p.point_index=int(idx);p.normal_index=ni;p.uv=tuple(st)
  f.vertices.append(p)
 if sel is not None:sel.faces[f]=1
 l.faces.append(f)
def visual(m):
 l=nuevo(m.lod)
 dic={};nn=defaultdict(list)
 def clave(g,k,u,v):return (g,k,tuple(u.round(6)),tuple(v.round(6)))
 for g,k,p,uv in m.faces:
  xyz=p[:,[0,2,1]];n=normal(xyz)
  for a,b in zip(xyz,uv):nn[clave(g,k,a,b)].append(n)
 # Una sección por atlas. Vidrio al final, mapeado con sus dos caras.
 for g,k,p,uv in sorted(m.faces,key=lambda row:atlas(row[1])):
  xyz=p[:,[0,2,1]]
  inds=[]
  for t in xyz:
   key=tuple(t.round(6))
   if key not in dic:dic[key]=punto(l,t)
   inds.append(dic[key])
  assert len(set(inds))==len(xyz),(g,k,p)
  assert np.isfinite(uv).all() and np.abs(uv).max()<40
  n=normal(xyz)
  out=[]
  for a,b in zip(xyz,uv):
   candidatos=nn[clave(g,k,a,b)]
   vn=sum(c for c in candidatos if c@n>.48)
   out.append(vn/np.linalg.norm(vn))
  if np.max(np.abs(np.array(out)-n))<.001:out=n
  cara(l,inds,out,uv,*pareja(atlas(k)))
 return l
def pisadas(m):
 l=nuevo(ROAD);idx={}
 for g,k,p in m.road:
  path='dz\\surfaces\\data\\roadway\\'+k+'.paa'
  assert (PROJ/path).is_file()
  v=p[:,[0,2,1]]
  v=np.rint(v*[32768,131072,32768])/[32768,131072,32768]
  ii=[]
  for t in v:
   key=tuple(t)
   if key not in idx:idx[key]=punto(l,t)
   ii.append(idx[key])
  assert normal(v)[1]<-.99
  # Triangulación explícita: la normal especial de Roadway apunta hacia arriba.
  for f in [[0,1,2],[0,2,3]]:
   q=v[f]
   cara(l,[ii[i]for i in f],-normal(q),q[:,[0,2]]*.25,path)
 return l
@lru_cache(None)
def penetracion(k):
 s='dz\\data\\data\\penetration\\'+k+'.rvmat'
 assert (PROJ/s).is_file(),s
 return s
def solidos(m,res):
 for g,k,p,faces in (m.shadows if res==SOMBRA else m.solids):
  if k=='guard' and res!=GEO:continue
  if k=='glass_house'and res!=FUEGO:continue
  if res==SOMBRA:
   # Homotecia convexa interna para excluir la cara iluminada de cada prisma.
   p=p.mean(0)+(p-p.mean(0))*.9983
  yield g,k,p,faces
def volumen(m,res):
 l=nuevo(res)
 for g,k,p,faces in solidos(m,res):
  v=p[:,[0,2,1]]
  c=v.mean(0)
  shade=res==SOMBRA
  sel=None if shade else py.Selection(l.points,l.faces)
  mat=penetracion(k)if res==FUEGO else ''
  ids=[punto(l,t,sel,12.5 if res==GEO else None)for t in v]
  arcos=Counter()
  for f in faces:
   n=normal(v[f])
   assert (v[f[0]]-c)@n<-.00001,(g,k)
   assert ((v-v[f[0]])@n).min()>-.000005,(g,k,p)
   arcos.update((x,y)for x,y in zip(f,f[1:]+f[:1]))
   partes=([f[:3],[f[0],f[2],f[3]]] if len(f)==4 and shade else [f])
   for q in partes:cara(l,[ids[i]for i in q],n,[(0.,0.),(1.,0.),(1.,1.),(0.,1.)],mat=mat,sel=sel)
  assert set(arcos.values())=={1} and all((v,u)in arcos for u,v in arcos)
  if sel is not None:l.selections['Component%04d'%(len(l.selections)+1)]=sel
 return l
def datos(t):
 t.mkdir(parents=True,exist_ok=True)
 model=py.P3D()
 hi=construir(1)
 for i in [1,2,3,4,5]:
  m=hi if i==1 else construir(i)
  l=visual(m)
  print('visual',i,len(l.points),len(l.faces),m.counts()['tris'],flush=True)
  model.lods.append(l)
 for res in (SOMBRA,GEO,ROAD,VISTA,FUEGO):
  l=pisadas(hi)if res==ROAD else volumen(hi,res)
  model.lods.append(l)
  print('técnica',res,len(l.points),len(l.faces),len(l.selections),flush=True)
 buf=io.BytesIO();model.write(buf);b=buf.getvalue()
 model._verify_against(py.P3D(io.BytesIO(b)))
 put(t/PIEZA,b)
 save(t/'mlod.json',dict(mlod=code(b),bytes=len(b),malla=hi.counts(),lods=[dict(res=l.resolution,vertices=len(l.points),caras=len(l.faces),normales=len(l.facenormals),componentes=len(l.selections),propiedades=l.properties)for l in model.lods]))
def compilar(root,mat,src):
 p=root/'project';d=p/DIRECT
 d.mkdir(exist_ok=True,parents=True)
 vinculos(p)
 db=read(mat/'materia.json')
 for ext,k,key in [('paa','paa','paa'),('rvmat','mat','bin')]:
  for n,obj in db[k].items():
   path=mat/'materiales'/(n+'.'+ext)
   assert sha(path)==obj[key]
   put(d/path.name,path.read_bytes())
 put(d/PIEZA,(src/PIEZA).read_bytes())
 dst=root/'native';out=dst/'output'
 out.mkdir(exist_ok=True,parents=True)
 (dst/'resources'/MOD).mkdir(parents=True,exist_ok=True)
 cmd=cc.directory_command(p,dst,d/PIEZA)
 assert Path(cmd[0])==BIN and sha(BIN)==PINBIN
 com=cc.raw_command(cmd)
 rc=dst/'motor.log'
 if not rc.exists():
  with rc.open('xb')as log:
   t0=time.monotonic()
   proc=sp.Popen(com,cwd=p,executable=str(BIN),stdin=sp.DEVNULL,stdout=log,stderr=sp.STDOUT,creationflags=sp.CREATE_NO_WINDOW)
   print('Binarize',proc.pid,flush=True)
   ret=proc.wait()
  print('retorno',ret,'segundos',round(time.monotonic()-t0,2),flush=True);assert ret==0
 b=(out/PIEZA).read_bytes()
 model=od.ODOL.from_bytes(b,strict=True)
 lods=[]
 for z,l in zip(model.resolutions,model.lods):
  print(round(z,3),len(l.vertices),len(l.faces),len(l.sections),len(l.named_selections),l.named_properties,flush=True)
  lods.append(dict(res=z,vertices=len(l.vertices),caras=len(l.faces),secciones=len(l.sections),componentes=len(l.named_selections),propiedades=l.named_properties))
 save(root/'odol.json',dict(mlod=sha(d/PIEZA),odol=code(b),bytes=len(b),bin=PINBIN,cmd=com,materia=sha(mat/'materia.json'),log=sha(rc),lods=lods))
if __name__=='__main__':
 if sys.argv[1]=='crear':datos(T/sys.argv[2])
 else:compilar(T/sys.argv[2],T/sys.argv[3],T/sys.argv[4])
