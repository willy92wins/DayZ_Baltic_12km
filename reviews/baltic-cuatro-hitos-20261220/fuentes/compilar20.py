"""Compila las seis piezas de entorno en un directorio aislado, sin introducir otra dependencia."""
from cuatro import *
import piezas_k as pie,erosion20 as ext
import subprocess as sp
from campo20 import save as guardar
from odol_reader import ODOL
SUB='hitos20'
def insumos(p,usados):
 ta=table(BASE/PBO)[1];pref=WORLD+'/'
 keys=set()
 for n in usados:
  for path in ext.par(n):
   if not path:continue
   path=path.lower().replace(chr(92),'/')
   if path.startswith('dz/'):
    assert (p/path).is_file()
   else:
    assert path.startswith(pref)and '..'not in path
    keys.add(path[len(pref):])
 with (BASE/PBO).open('rb') as src:
  for n in sorted(keys):
   grabar(p/WORLD/n,get(src,ta[n]))
 return keys
def compilar(root):
 p=root/'project';d=p/WORLD/SUB;d.mkdir(parents=True,exist_ok=True)
 sec.vinculos(p)
 info={};usados=set()
 for k,n in ext.PIEZAS20.items():
  assert k not in pie.PIEZAS or pie.PIEZAS[k]==n
  pie.PIEZAS[k]=n
  data=pie.formar(k,d,ext.construir,ext.CENTROS20,ext.PALETA,ext.par,4)
  assert sha(d/(n+'.p3d'))==data['mlod']and data['contactos']>0
  usados.update(q for r in data['log']for q in r['materiales'])
  info[n]=data
 assert {f.stem for f in d.glob('*.p3d')}==set(info)
 refs=insumos(p,usados)
 dst=root/'native';out=dst/'output'
 out.mkdir(exist_ok=True,parents=True)
 td=dst/'resources'/SUB;td.mkdir(parents=True,exist_ok=True)
 cmd=sec.cc.directory_command(p,dst,d/(next(iter(info))+'.p3d'))
 assert cmd[6].startswith('-textures=') and Path(cmd[0])==sec.BIN and sha(sec.BIN)==sec.PINBIN
 cmd[6]='-textures='+str(td);cmd[-1]='*.p3d'
 com=sec.cc.raw_command(cmd)
 rc=dst/'motor.log'
 if not rc.exists():
  with rc.open('xb')as log:
   proc=sp.Popen(com,cwd=p,executable=str(sec.BIN),stdin=sp.DEVNULL,stdout=log,stderr=sp.STDOUT,creationflags=sp.CREATE_NO_WINDOW)
   print('Binarize',proc.pid,flush=True)
   ret=proc.wait()
  assert ret==0,ret
 assert {f.stem for f in out.glob('*.p3d')}==set(info)
 for n,data in info.items():
  b=(out/(n+'.p3d')).read_bytes();s=ODOL.from_bytes(b,strict=True)
  req=[1.,2.,3.,4.,pie.GEO]+([pie.ROAD]if data['suelo']else[])+[pie.VISTA,pie.FUEGO]
  assert not s.lod_errors and np.allclose([r for r in s.resolutions if r!=pie.SOMBRA],req,rtol=2.e-6)
  c=s.model_info.bounding_center
  assert abs(c.x)+abs(c.y)+abs(c.z)<.00001
  data.update(odol=code(b),bytes=len(b),offset=[c.x,c.y,c.z],lods=[])
  for z,l in zip(s.resolutions,s.lods):
   data['lods'].append(dict(nivel=z,vertices=len(l.vertices),caras=len(l.faces),secciones=len(l.sections),sel=len(l.named_selections)))
   assert 0<len(l.vertices)<32768 and len(l.faces)>0
  print(n,len(b),len(s.lods),data['lods'][0],flush=True)
 guardar(root/'piezas.json',dict(ficheros=info,bin=sec.PINBIN,log=sha(rc),comando=com,recursos=sorted(refs)))
if __name__=='__main__':compilar(Z/sys.argv[1])
