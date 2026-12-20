"""Cuatro distancias visibles. Sombras, geometría, paso, vista y fuego en las tres piezas."""
from bordes import *
from edificio import py,cc,PINBIN,BIN,vinculos,blank,volumen,punto,cara,GEO,ROAD,VISTA,FUEGO,SOMBRA
import subprocess as sp
def centrar(m):
 v=CENTROS[m.k]
 m.faces=[(g,k,p-v,uv)for g,k,p,uv in m.faces]
 for name in ('solids','shadows'):setattr(m,name,[(g,k,p-v,fac) for g,k,p,fac in getattr(m,name)])
 m.road=[(g,k,p-v)for g,k,p in m.road]
 return m
def visible(m):
 l=blank(float(m.lod))
 l.properties['lodnoshadow']='1'
 idx={};suavizar=defaultdict(list)
 def clave_n(g,p):return (g,tuple(p.round(6)))
 for g,k,p,uv in m.faces:
  if k=='brotes':continue
  q=p[:,[0,2,1]];n=normal(q)
  for t in q:suavizar[clave_n(g,t)].append(n)
 for g,k,p,uv in sorted(m.faces,key=lambda a:COLORES.index(a[1])):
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
  elif k in ('baldosa','rodera') or g.startswith(('Farola','Luz del','Luz de ','Poste de','Tendedero','Bobina','Herrajes','Aparcabicis')):
   out=[]
   for a in q:
    ns=suavizar[clave_n(g,a)]
    vn=sum(c for c in ns if c@n>.677)
    out.append(unit(vn))
   if np.max(np.abs(np.array(out)-n))>.001:n=out
  cara(l,inds,n,uv,*pareja(k))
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
def formar(parte,p):
 nombre=PIEZAS[parte]
 mod=py.P3D()
 niveles=[]
 for i in range(1,5):
  m=hacer(parte,i)
  niveles.append(geometria(m))
  m=centrar(m)
  if i==1:hi=m
  l=visible(m)
  print(nombre,'LOD',i,len(l.points),len(l.faces),niveles[-1]['tris'],flush=True)
  mod.lods.append(l)
 assert all(a['tris']>b['tris']for a,b in pairwise(niveles))
 for res in (SOMBRA,GEO,ROAD,VISTA,FUEGO):
  l=rodadura(hi) if res==ROAD else volumen(hi,res)
  if res in (GEO,VISTA):
   l.properties.pop('class',None);l.properties['map']='hide'
   l.properties['drawimportance']='.83'
  print(nombre,'técnica',res,len(l.points),len(l.faces),len(l.selections),flush=True)
  mod.lods.append(l)
 f=io.BytesIO();mod.write(f);b=f.getvalue()
 mod._verify_against(py.P3D(io.BytesIO(b)))
 put(p/(nombre+'.p3d'),b)
 return dict(mlod=code(b),centro=CENTROS[parte],log=niveles,contactos=len(hi.solids),suelo=len(hi.road))
def m01(p):
 t=read(DAT/'tabla.json')['archivos']
 base=['brotes_ca.paa','brotes.rvmat','ornato_co.paa','ornato.rvmat','ornato_nohq.paa','ornato_smdi.paa']
 with (PRIV/PBO).open('rb') as f:
  for n in base:
   q=LOC+'/'+n;a,b=t[q]
   f.seek(a);data=f.read(b);assert len(data)==b
   grabar(p/WORLD/q,data)
 return base
def exportar(root,mat):
 p=root/'project';d=p/PREFIJO
 d.mkdir(parents=True,exist_ok=True)
 vinculos(p)
 m01(p)
 db=read(mat/'materia.json')
 for ext,k,key in [('paa','paa','paa'),('rvmat','mat','bin')]:
  for n,obj in db[k].items():
   path=mat/'materiales'/(n+'.'+ext)
   assert sha(path)==obj[key]
   a=d/path.name
   grabar(a,path.read_bytes())
   assert sha(a)==obj[key]
 info={PIEZAS[n]:formar(n,d) for n in IDS}
 assert {a.stem for a in d.glob('*.p3d')}==set(info)
 NOMBRES=list(info)
 dst=root/'native';out=dst/'output'
 out.mkdir(exist_ok=True,parents=True)
 (dst/'resources/entornos').mkdir(parents=True,exist_ok=True)
 cmd=cc.directory_command(p,dst,d/(NOMBRES[0]+'.p3d'))
 cmd[6]='-textures='+str(dst/'resources/entornos');cmd[-1]='*.p3d'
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
  assert len(model.lods) in (8,9) and not model.lod_errors
  print('centro',n,model.model_info.bounding_center,flush=True)
  info[n].update(odol=code(b),bytes=len(b))
  for z,l in zip(model.resolutions,model.lods):
   print(n,round(z,3),len(l.vertices),len(l.faces),len(l.sections),len(l.named_selections),flush=True)
   assert 0<len(l.vertices)<32768
 save(root/'pieza.json',dict(ficheros=info,bin=PINBIN,cmd=com,materia=sha(mat/'materia.json'),log=sha(rc)))
if __name__=='__main__':exportar(Z/sys.argv[1],Z/sys.argv[2])
