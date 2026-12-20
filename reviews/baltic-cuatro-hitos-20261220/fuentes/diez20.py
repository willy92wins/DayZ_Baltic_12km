"""Seleccionar enclaves para los diez oficios. Referencias del plano aprobado y accesos existentes."""
from banqueta20 import *
from plano20 import plano,curva,nodos
REFERENCIAS='L0105 L0001 L0004 L0092 L0089 P14 P17 L1085 L1883 L0085'.split()
ZP={i:next(q for q in URB['propuestas']if q['id']==r)for i,r in enumerate(REFERENCIAS,7)}
for i,q in ZP.items():CENT[str(i)]=q['p']
@lru_cache(None)
def limites():
 with np.load(DAT/'protecciones.npz')as a:
  return {k:np.logical_or.reduce([a[t]>0 for t in s])for k,s in dict(humedal=['hum','litoral_wet'],agua=['situacion_agua','zonasv_agua','zonas2_agua'],reservas=['situacion_reserva','situacion_apoyos','situacion_navegable']).items()}
def cercano(i,p,r=150):
 k=str(i);x,z=p;ix,xy=nodos(x,z,r)
 d={nm:None for nm in limites()}
 for nm,l in limites().items():
  q=xy[l[ix]]
  if len(q):
   ind=np.linalg.norm(q-p,axis=1).argmin()
   d[nm]=[round(float(np.linalg.norm(q[ind]-p)),1),q[ind].astype(int).tolist()]
 return d
def inicial():
 for i,q in ZP.items():
  k=str(i);p=CENT[k]
  print(i,p,round(float(cot(p)),2),{g:u for g,u in cercano(i,p).items()if u},flush=True)
  red=trozos(k,80)
  for n,a in red.items():
   if a.is_empty or a.distance(sh.Point(p))>30:continue
   from shapely.ops import nearest_points
   u=nearest_points(a,sh.Point(p))[0];g=a.intersection(u.buffer(10))
   print(n,sh.to_wkt(g,rounding_precision=1)[:128])
  plano(k,65,544).save(DAT/('punto-%02d.png'%i))
if __name__=='__main__':inicial()
