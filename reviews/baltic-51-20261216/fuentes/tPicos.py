from sOrillasODOL import *
import sContorno
from sContorno import picos,ray,ampliar
sitio={q['id']:q for q in read(D/'rutaS.json')}
sContorno.anchorR.update(sitio)
T=D/'T'
@lru_cache(120)
def comp(i):return orilla(i)
def extras(x,z,r):
 add=otrosS(x,z,r)
 if x>12120:add.extend(range(16828843,16828863))
 if 7460<x<7550:add.append(16820631)
 if 5810<x<5950:add.extend(ampliar(x,z,r))
 return sorted(set(add))
@lru_cache(3)
def shot(k,R=48.,res=862):
 eye,_,_=ray(k)
 t=np.array(sitio[k]['target'])-eye
 x,z=(eye+((R*.297)/np.linalg.norm(t[::2]))*t)[::2]
 return scene(x,z,R,res,comp,extras(x,z,R*.51))
def angulo(k,limit=5):
 picos(k,83.,shot,limit)
def describir(k):
 eye,project,up=ray(k)
 print('ojo',eye.round(2))
 x,z=eye[::2]
 near=extras(x,z,36.)
 for i in sorted(set(near)|set(reach(x,z,29.))):
  g,w,t,u=comp(i);a=np.vstack([g,w,t,u])
  if len(a)==0:continue
  if len(clipped(a,x,z,27.))==0:continue
  print(i,model(i).split('/')[-1],len(g),len(w),a.min((0,1)).round(2),a.max((0,1)).round(2))
if __name__=='__main__':
 cambios()
 for n in sys.argv[1:]:
  if n.startswith('@'):describir(n[1:])
  else:angulo(n)
