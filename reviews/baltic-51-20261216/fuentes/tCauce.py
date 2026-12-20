from tEntrada import *
from tPie2 import rampa
import tK,krR6 as r,krR5 as k,verKFinal as vf
import sBLector
from sBLecho import nuevos,orillas
pasosT={16830680:'ZS',16817686:'ZP',16827273:'SB'}
cursoK=(-.08,-.26,.27,.3)
def programaK():
 k.shapeK=lambda:tK.nuevo(cursoK)
 k.trazado.cache_clear()
def pruebaK(fig):
 programaK()
 # Coordenadas de mundo cuantificadas como las lee el motor. En el empalme
 # preexistente del solape llegan a quedar anillos submicrométricos en float64.
 q={i:[a.astype('<f4').astype(float)for a in (fig[i]if i in fig else comp(i))]for i in [k.id_prev,*k.ki,k.id_next]}
 test=vf.evalFinal(q);r.verifyK(test)
 shape=sh.union_all(sh.polygons(np.vstack([q[i][1] for i in k.ki])[:,:,::2]))
 assert all(g.is_empty or not g.intersects(shape)for g in r.frag(5878,1237,49))
 wc=r.hum()
 assert np.min(np.linalg.norm(wc-[5877.,1236.],axis=1))>18.
 base=r.baseKR({i:q[i]for i in k.ki})
 return dict(muestras=561,metros=k.trazado()[1],tramo=test,apoyo=base)
def replanteo():
 cambios();u,rec=r.criba(tK.fabrica(cursoK))
 cambios()
 st=pruebaK(u)
 zona={}
 for i,name in pasosT.items():
  g,w,t,v=comp(i)
  p={'ZS':lambda:rampa(.385,'ZS',.758,5.941),'SB':lambda:nueva('SB',.108,.256),'ZP':lambda:nueva('ZP',.57,.049)}[name]()
  zona[name]=dict(id=i,caras=len(p),lamina=calcular(name,p))
  assert not sh.intersects(defend(*focusT[name][:2],15.),sh.polygons(p[:,:,::2])).any()
  print(name,len(p),zona[name]['lamina'])
  f=T/f'aportes/{i}.npy';f.parent.mkdir(exist_ok=True,parents=True)
  if not f.is_file():np.save(f,p)
  assert np.array_equal(np.load(f),p)
  zona[name].update(sha=sha(f))
  u[i]=(np.vstack([g,p]),w,np.vstack([t,p]),v)
 for i,p in u.items():s.graba_plan(T,i,p)
 parts={i:u.get(i,comp(i))for i in nuevos['Z']+orillas['Z']}
 z=prueba_rapida('Z',parts)
 save(T/'relieve.json',dict(obra=zona,piezas=rec,kureya=st,zhelcha=z))
@lru_cache(88)
def proyecto(i):
 f=T/f'plan/{i}.npz'
 if f.is_file():return list(np.load(f).values())
 return comp(i)
def cerca(x,z,r):
 return sorted(set(extras(x,z,r))|{i for i in actores if i<19000000 and np.hypot(*(s.mes(actores[i])[:2]-np.array([x,z])))<r+s.mes(actores[i])[2]})
if __name__=='__main__':replanteo()
