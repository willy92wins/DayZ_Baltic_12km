"""Compilación de los dos hitos. Ningún enlace de datos se crea bajo P."""
from kingisepp import *
from material_k import PREFIJO,PIEZAS,COLORES,pareja
from despiece_k import hacer,FASES,CENTROS,geometria,normal,unit
from perfiles_king import od
from collections import defaultdict
from itertools import pairwise
from edificio import py,cc,PINBIN,BIN,vinculos,blank,volumen,punto,cara,GEO,ROAD,VISTA,FUEGO,SOMBRA
import subprocess as sp
def centrar(m,centros=CENTROS):
 v=centros[m.parte]
 m.faces=[(g,k,p-v,uv)for g,k,p,uv in m.faces]
 for name in ('solids','shadows'):setattr(m,name,[(g,k,p-v,fac) for g,k,p,fac in getattr(m,name)])
 m.road=[(g,k,p-v)for g,k,p in m.road]
 return m
def visible(m,colores=COLORES,par=pareja):
 l=blank(float(m.lod))
 l.properties['lodnoshadow']='1'
 idx={};suavizar=defaultdict(list)
 def clave_n(g,k,p):return (g,k,tuple(p.round(6)))
 for g,k,p,uv in m.faces:
  if k in ('brotes','vidrio','huellas'):continue
  q=p[:,[0,2,1]];n=normal(q)
  for t in q:suavizar[clave_n(g,k,t)].append(n)
 for g,k,p,uv in sorted(m.faces,key=lambda a:colores.index(a[1])):
  q=p[:,[0,2,1]]
  inds=[]
  for t in q:
   key=tuple(t.round(6))
   if key not in idx:idx[key]=punto(l,t)
   inds.append(idx[key])
  assert len(set(inds))==len(q)
  n=normal(q)
  if k=='brotes':
   # Un mismo envés en ambos planos, apenas orientado hacia el sol.
   n=unit(n*.27+np.array((0,-.945,0)))
  elif k not in ('vidrio','huellas'):
   out=[]
   for a in q:
    ns=suavizar[clave_n(g,k,a)]
    vn=sum(c for c in ns if c@n>.75)
    out.append(unit(vn))
   if np.max(np.abs(np.array(out)-n))>.001:n=out
  cara(l,inds,n,uv,*par(k))
 return l
def rodadura(m):
 l=blank(float(ROAD));idx={}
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
  for f in ([[0,1,2],[0,2,3]]if len(v)==4 else [[0,1,2]]):
   q=v[f]
   n=-normal(q)
   assert n[1]>.62,(g,k,n,q)
   cara(l,[ii[i]for i in f],n,q[:,[0,2]]*.25,path)
 return l
def formar(parte,p,construye=hacer,centros=CENTROS,colores=COLORES,par=pareja,niv=5):
 nombre=PIEZAS[parte]
 mod=py.P3D()
 niveles=[]
 for i in range(1,niv+1):
  m=construye(parte,i);m.parte=parte
  niveles.append(geometria(m))
  m=centrar(m,centros)
  if i==1:hi=m
  l=visible(m,colores,par)
  print(nombre,'LOD',i,len(l.points),len(l.faces),niveles[-1]['tris'],flush=True)
  mod.lods.append(l)
 assert all(a['tris']>b['tris']for a,b in pairwise(niveles))
 for res in (SOMBRA,GEO,ROAD,VISTA,FUEGO):
  if res==ROAD and not hi.road:continue
  if res==SOMBRA and not hi.shadows:continue
  if res in (GEO,VISTA,FUEGO) and not hi.solids:continue
  l=rodadura(hi) if res==ROAD else volumen(hi,res)
  if res in (GEO,VISTA) and parte not in KM:
   l.properties.pop('class',None);l.properties['map']='hide'
   l.properties['drawimportance']='.83'
  print(nombre,'técnica',res,len(l.points),len(l.faces),len(l.selections),flush=True)
  mod.lods.append(l)
 f=io.BytesIO();mod.write(f);b=f.getvalue()
 mod._verify_against(py.P3D(io.BytesIO(b)))
 put(p/(nombre+'.p3d'),b)
 return dict(mlod=code(b),centro=centros[parte],log=niveles,contactos=len(hi.solids),suelo=len(hi.road))
def anteriores(p,extras=False):
 ta=table(PRIV/PBO)[1]
 src=['moskovski/vidrio_ca.paa','moskovski/vidrio.rvmat']
 if extras:src+=[q for q in ta if q.startswith(('moskovski/','plaza/','entornos/'))and q.endswith(('.rvmat','.paa')) and any(w in q for w in ('brotes','ornato','rodera','baldosa','oficios'))]
 with (PRIV/PBO).open('rb') as f:
  for q in src:grabar(p/WORLD/q,get(f,ta[q]))
 return src
def exportar(root,mat,partes=FASES,opciones=(),previo=None):
 p=root/'project';d=p/PREFIJO
 d.mkdir(parents=True,exist_ok=True)
 vinculos(p)
 if previo is None:anteriores(p)
 else:
  for path in (previo/'project'/PREFIJO).iterdir():
   if path.suffix=='.p3d':continue
   if not(d/path.name).exists():(d/path.name).hardlink_to(path)
   assert sha(d/path.name)==sha(path)
 db=read(mat/'materia.json')
 for ext,k,key in [('paa','paa','paa'),('rvmat','mat','bin')]:
  for n,obj in db[k].items():
   path=mat/'materiales'/(n+'.'+ext)
   assert sha(path)==obj[key]
   a=d/path.name
   grabar(a,path.read_bytes())
   assert sha(a)==obj[key]
 info={PIEZAS[n]:formar(n,d,*opciones) for n in partes}
 assert {a.stem for a in d.glob('*.p3d')}==set(info)
 NOMBRES=list(info)
 dst=root/'native';out=dst/'output'
 out.mkdir(exist_ok=True,parents=True)
 (dst/'resources/kingisepp').mkdir(parents=True,exist_ok=True)
 cmd=cc.directory_command(p,dst,d/(NOMBRES[0]+'.p3d'))
 cmd[6]='-textures='+str(dst/'resources/kingisepp');cmd[-1]='*.p3d'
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
 assert {f.stem for f in out.glob('*.p3d')}==set(NOMBRES)
 for n in NOMBRES:
  b=(out/(n+'.p3d')).read_bytes()
  model=od.ODOL.from_bytes(b,strict=True)
  # DayZ Tools descarta el volumen de sombra clásico en ODOL. Verificar los niveles por función.
  requeridos=[q['nivel']for q in info[n]['log']]
  if info[n]['contactos']:requeridos+=[GEO]+([ROAD]if info[n]['suelo']else[])+[VISTA,FUEGO]
  assert not model.lod_errors and np.allclose([r for r in model.resolutions if r!=SOMBRA],requeridos,rtol=2.e-6)
  assert len(model.lods) in (len(requeridos),len(requeridos)+1)
  c=model.model_info.bounding_center
  if info[n]['contactos']:
   assert abs(c.x)+abs(c.y)+abs(c.z)<.00001
  else:
   # Binarize recentra por sí solo las tiras sin Geometry. Reconstruir todos los puntos.
   from scipy.spatial import cKDTree
   from perfiles_king import vertices
   assert model.model_info.auto_center and n.startswith('baltic_kingisepp_path_')
   v=vertices(model.lods[0],np.array([c.x,c.y,c.z]))[:,[0,2,1]]
   k0=next(k for k in partes if PIEZAS[k]==n)
   u=np.concatenate([q for g,t,q,s in opciones[0](k0,1).faces])
   err=max(cKDTree(v).query(u)[0].max(),cKDTree(u).query(v)[0].max())
   assert err<.001,(k0,err)
   info[n]['desvio_odol']=err
  print('centro',n,model.model_info.bounding_center,flush=True)
  info[n].update(odol=code(b),bytes=len(b),offset=[c.x,c.y,c.z],lods=[])
  for z,l in zip(model.resolutions,model.lods):
   info[n]['lods'].append(dict(nivel=z,vertices=len(l.vertices),caras=len(l.faces),secciones=len(l.sections),sel=len(l.named_selections)))
   print(n,round(z,3),len(l.vertices),len(l.faces),len(l.sections),len(l.named_selections),flush=True)
   assert 0<len(l.vertices)<32768
 save(root/'pieza.json',dict(ficheros=info,bin=PINBIN,cmd=com,materia=sha(mat/'materia.json'),log=sha(rc)))
if __name__=='__main__':exportar(Z/sys.argv[1],Z/sys.argv[2])
