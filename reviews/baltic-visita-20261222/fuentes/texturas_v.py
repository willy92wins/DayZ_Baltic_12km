from comprobar_v import *
import concurrent.futures
from PIL import Image
CACHE=T/'difusos'
def mat(t):
 return t.lstrip(chr(92)).replace(chr(92),'/').lower()
def real(t,k):
 path=mat(t)
 if not path or path.startswith('#'):return None
 assert '..' not in path and ':' not in path,path
 if path.startswith('dz/'):p=DZ/path
 else:p=stage(k).parent/path
 assert p.is_file(),p
 return p
def rgba(p):
 q=CACHE/(sha(p)+'.png')
 if not q.is_file():
  CACHE.mkdir(exist_ok=True,parents=True)
  logrun([BIN/'ImageToPAA/ImageToPAA.exe',p,q],CACHE,q.with_suffix('.log'))
 assert q.is_file()
 return q
def procesar():
 tx=[];faltan=[];files={}
 for k in KS:
  m=modelo_k(k)
  for mo in [m]+[obj for name,obj,*a in hijos(m.lods[0])]:
   for texture in mo.lods[0].textures:
    tx.append(texture)
    try:p=real(texture,k)
    except AssertionError:faltan.append([k,texture]);continue
    if p is not None:files[sha(p)]=p
 print('Referencias',len(tx),'diferentes',len(files),'ausentes',faltan[:15],flush=True)
 with concurrent.futures.ThreadPoolExecutor(4)as pool:
  for i,q in enumerate(pool.map(rgba,files.values())):
   if i%50==0:print('Leídas',i,flush=True)
 print('OK',len(files))
if __name__=='__main__':procesar()
