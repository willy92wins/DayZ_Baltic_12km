from lotes import *
from trias import points
import curso25
from functools import cached_property
tag='riberas51'
pista=D/'Lotes1'
marca=world+'/streams/data/'+tag
capa=marca+'.rvmat';pesos=marca+'_mask.paa'
mats=(capa,pesos)
familias={i:k for k,t in grupos.items()for i in t}
adopta={16821215,16820890,16821867,16819847}
giros={k:v for k,v in tramos.items()if k in opcion and k!='GIRO'}
def src51(i):
 if i==16832288:
  q=P/'geo-union/project'/model(i)
  assert sha(q)=='b6c8f0b4dab8868c028a8d6042b4d8d0aa4a8b5ca654ea877dc37a3de3a4dcd4'
  return q
 return source(i)
def m25(i):
 return D/'cauce25R'/(str(i)+'.npz')
@lru_cache(140)
def overlay(i):
 parts=[np.load(pista/(k+'.npy'))for k,t in giros.items() if t[-1]==i]
 return np.vstack(parts)if parts else np.empty((0,3,3))
@lru_cache(190)
def nueva(i):
 if i in c25:
  with np.load(m25(i))as f:return [f[k]for k in f.files]
 if i==16828857:return curso25.prim(i)
 g,w,r,u=basenueva(i)
 t=overlay(i)
 if not len(t):return g,w,r,u
 return np.vstack([g,t]),w,np.vstack([r,t]),u
def wrp51():aplicar()
def extra(x,z,width):
 for i in [*c25,16828857,*set(p[-1] for p in giros.values())]:
  q=nueva(i)
  if any(len(clipped(t,x,z,width/2))for t in q):yield i
@lru_cache(None)
def meseta(k):
 t=np.vstack([nueva(i)[0]for i in grupos[k]])
 lo=t[:,:,::2].min((0,1));hi=t[:,:,::2].max((0,1))
 x,z=(lo+hi)*.5
 width=float(np.ceil(np.max(hi-lo)*1.045+8.))
 return float(x),float(z),width
def preview():
 aplicar()
 (D/'cauce25R').mkdir(exist_ok=True)
 areas=shell()
 for i,grp in areas.items():
  if not m25(i).exists():np.savez(m25(i),*grp)
  for a,b in zip(grp,nueva(i)):assert np.array_equal(a,b)
 print('25b',sum(len(q[0]) for q in areas.values()))
 x,z,width=12195,8157,70
 a=scene(x,z,width,480,nueva,list(extra(x,z,width)))
 ss=[];show('L25R','arroyo25',x,z,width,a,ss)
 save(D/'planos/L25R/indice.json',ss)
 print('longitudes',[(k,int(meseta(k)[2])) for k in grupos])
 assert set(familias)==set(j for k in grupos for j in grupos[k])
 assert len(familias)==sum(map(len,grupos.values()))
 for i in familias:
  assert (i in hcat)or(i in c25)or(i in adopta)or i==16832288,i
  assert catalog[i]['sha']==code(data(model(i)))
  assert np.sum(tab['model']==item(i)['model'])==1 and catalog[i]['axis']
  if i not in adopta and i not in c25:src51(i)
 print('fuentes',len(familias))
if __name__=='__main__':preview()
