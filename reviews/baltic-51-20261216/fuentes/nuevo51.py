from cotas import *
from suelo51 import aplicar
from cauce25 import shell,c25,gridfaces
def bajar_tigoda(x,z):
 dx=x-11296.38
 return .165*fade((z-6583.63)/3.08)*fade((6590.22-z)/1.44)*fade((3.11-np.abs(dx))/1.61)
@lru_cache(None)
def basenueva(i):
 if i==16824012:return sin_capa(i)
 if i==16831530:
  a,w,b,u=prim(i)
  l=a.copy();r=b.copy()
  for t in (l,r):t[:,:,1]-=bajar_tigoda(t[:,:,0],t[:,:,2])
  return l,w,r,u
 return prim(i)
def perfiles():
 k='T102';x,z,r,s,b,i=tramos[k]
 for f in (prim,basenueva):
  d=region(k,.065,obtain=f);h=d['h']
  for m,t in [('w','h'),('u','j')]:
   wet=(d[m]>d[t]+.008)
   print(m,'zonas',ndi.label(wet)[1],'area',round(float((wet).sum()*.065**2),1),peaks(d,wet,[x,z],r,1.15)[0][:4])
if __name__=='__main__':perfiles()
