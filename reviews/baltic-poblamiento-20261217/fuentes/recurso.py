from nativo import cc,PROJ,PINBIN,BIN
from anclas import *
import subprocess as sp,_winapi,ast
import py3d_frozen as py
assert sha(T/'ferrocarril/lector/py3d_frozen.py')=='47bf1432cc2b07712218fe8342cb3afd66718dd863f27438e67153691a3c089e'
def carga():
 p=T/'viales/mallas.py'
 assert sha(p)=='9d335763ed84bc32d2a543d32a487a48b5f7e2e883677e06b646688150e15d97'
 fun=[a for a in ast.parse(p.read_text(encoding='utf8')).body if isinstance(a,ast.FunctionDef)and a.name in ('block','blank')]
 sc=dict(np=np,math=math,py=py)
 exec(compile(ast.Module(fun,[]),str(p),'exec'),sc)
 return sc['block'],sc['blank']
block,blank=carga()
UP=matriz([0.,1.,0.])
VIA=r'dz\structures\roads\parts\data'
ARCH={'firme':'asf3_clear','tierra':'grav_dirt'}
def material(k):
 t=VIA+'\\'+ARCH[k]
 tex,mat=t+'_ca.paa',t+'.rvmat'
 assert (PROJ/tex).exists() and (PROJ/mat).exists()
 return tex,mat
def vinculos(proj):
 for nombre in ('bin','Core','DZ'):
  link=proj/nombre
  if not link.exists():_winapi.CreateJunction(str((PROJ/nombre).resolve(strict=True)),str(link))
  assert link.is_junction()and link.samefile(PROJ/nombre)
def preparar(root):
 proj=root/'project'
 path=proj/WORLD/'locales'
 path.mkdir(parents=True,exist_ok=True)
 vinculos(proj)
 return path
def nueva():
 model=py.P3D()
 hi,geo=blank(1.),blank(1e13)
 model.lods=[hi,geo];hi.properties['lodnoshadow']='1'
 geo.properties['drawimportance']='.5'
 geo.properties['map']='hide'
 return model,hi,geo
def compilar(root):
 src=preparar(root);proj=root/'project'
 dst=root/'native';out=dst/'output'
 out.mkdir(parents=True,exist_ok=True)
 (dst/'resources/locales').mkdir(exist_ok=True,parents=True)
 names=sorted(p.name for p in src.glob('*.p3d'))
 cmd=cc.directory_command(proj,dst,src/names[0])
 cmd[6]='-textures='+str(dst/'resources/locales')
 cmd[-1]='*.p3d'
 assert Path(cmd[0])==BIN and sha(BIN)==PINBIN
 srcsha={n:sha(src/n)for n in names}
 if not (root/'resultado.json').is_file():
  a=time.monotonic()
  print('compilando en',root,len(names),flush=True)
  with (dst/'motor.log').open('xb')as f:
   proc=sp.Popen(cc.raw_command(cmd),cwd=proj,executable=str(BIN),stdin=sp.DEVNULL,stdout=f,stderr=sp.STDOUT,creationflags=sp.CREATE_NO_WINDOW)
   print('Binarize',proc.pid,flush=True)
   ret=proc.wait()
  print('retorno',ret,'segundos',round(time.monotonic()-a,2),flush=True)
  assert ret==0 and set(q.name for q in out.glob('*.p3d'))==set(names)
  save(root/'resultado.json',dict(entrada=srcsha,salida={n:sha(out/n)for n in names},linea=cc.raw_command(cmd)))
 res=read(root/'resultado.json')
 assert srcsha==res['entrada'] and res['salida']=={n:sha(out/n)for n in names}
 return out
def piloto():
 root=TALLER/'calle-piloto';path=preparar(root)
 for flag in [0,1,2,4,8,16,256]:
  model,hi,geo=nueva()
  tex,mat=material('firme')
  pts=[[0.,0.,0.],[5.,0.,0.],[5.,0.,8.],[0.,0.,8.]]
  block(hi,pts,[(0,1,2),(0,2,3)],tex,[[1.,0],[0.,0],[0.,1],[1.,1]],orient=UP)
  for f in hi.faces:f.material=mat
  for p in hi.points:p.flags=flag
  buf=io.BytesIO();model.write(buf)
  put(path/('v%d.p3d'%flag),buf.getvalue())
 out=compilar(root)
 for name in sorted(out.glob('*.p3d')):
  model=od.ODOL.from_bytes(name.read_bytes(),strict=True);lod=model.lods[0]
  print(name.name,lod.clip[:4],hex(lod.sections[0].special),len(model.lods),lod.materials[0].material_name,lod.named_properties,flush=True)
if __name__=='__main__':piloto()
