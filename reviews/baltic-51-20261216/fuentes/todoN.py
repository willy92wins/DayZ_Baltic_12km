from muestras import *
from campo import scene as anteriorC
@lru_cache(120)
def incorporado(i):
 if i in catalog:return compiled(i)
 o=odol(i)
 return geom(i,o)
@lru_cache(6)
def dots():
 use=np.array([n.startswith(namespaces)for n in names])
 return tab[use[tab['model']]]
def escena(x,z,L,n,source=compiled,any0=()):
 points=dots()
 active=points[np.max(np.abs(points['matrix'][:,9::2]-[x,z]),axis=1)<L/2.+96]
 missing=[int(i)for i in active['ids']if int(i)not in catalog]
 return anteriorC(x,z,L,n,lambda i:incorporado(i) if i in missing else source(i),list(set(missing)|set(any0)))
if __name__=='__main__':
 aplicar()
 for x,z in [(9123.,10342.),(10053.,8354.),(11098.,8732.)]:
  d=escena(x,z,146.,701);print('agua',x,z,int((d['w']>d['h']+.008).sum()*d['step']**2))
