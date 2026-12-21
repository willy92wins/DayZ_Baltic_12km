"""Accesos de referencia de las estructuras de campo. Cada par es un punto lateral y la normal de salida.
Origen en el centro visual con Y=0, respetando la orientación nativa del modelo sin reescalado.
Soleras y extremos medidos en los LOD de suelo, colisión y memoria. No se asigna un piso interior a una escalera."""
from trama_n import *
REG=read(T/'datos/regional.json')
# * El acceso a una escalerilla certifica solo un espacio de aproximación.
EXTRA={
 'faro':('lighthouse',1.0,[(0.,'S')],'escalera'),
 'garita':('guardhouse',.28,[(-1.22,'S')],'caseta'),
 'torreta':('power_transformer_build',.24,[(0.,'S')],'servicio'),
 'cabaña':('camp_house_brown',.62,[(.05,'S')],'refugio'),
 'pinar':('sawmill_illuminanttower',None,[(0.,'N')],'escalera'),
 'tolva':('farm_hopper',None,[(0.,'E')],'escalera'),
 'criba':('mine_hopper_build',.14,[(-2.2,'S'),(4.6,'S'),(-1.9,'N')],'industria'),
 'puesto':('misc_deerstand2',None,[(-.62,'N')],'escalera'),
 'aserradero':('sawmill_building',.70,[(2.1,'S'),(2.2,'N'),(9.4,'S'),(6.78,'W')],'industria'),
 'secado':('shed_open_sawmill',None,[(0.,'N'),(0.,'S'),(0.,'W'),(0.,'E')],'nave'),
 'toldo':('mil_tent_big1_1',.05,[(0.,'S')],'acampada'),
 'sombra':('misc_trailroof_small',None,[(0.,'W')],'merendero'),
 'techo':('misc_trailroof_big',None,[(0.,'S'),(-1.3,'W')],'merendero')}
LADO={'S':(0,-1),'E':(1,0),'N':(0,1),'W':(-1,0)}
def obtener(n):
 mod,piso,orient,funcion=EXTRA[n];r=REG[mod]
 f=forma(r['path']);assert f.sha==r['sha'] and 'W'in f.v and 'G'in f.v
 p=np.asarray(r['pol']);g=sh.Polygon(p)
 # Se usa el canto exterior y se reserva el trayecto entre el LOD de contacto y la salida.
 li=[]
 for v,j in orient:
  l=np.asarray(LADO[j]);o=np.array([v,0.]if not l[0]else[0.,v])
  if n=='aserradero' and v==9.4:
   # La puerta secundaria se abre al retranqueo oriental. No pasar en paralelo al paño oblicuo de la envolvente.
   o=np.array([9.47,5.2]);l=un([1.,-1.6])
  t=sh.LineString([o-l*36.,o+l*36.])
  q=sh.get_coordinates(g.intersection(t))
  assert len(q)>1
  d=o+l*np.max((q-o)@l)
  li.append([*d,*l])
 l=np.vstack([f.v[t]for t in ('V','G')])-r['cen']
 base=l[l[:,1]<-.1][:,::2]
 apoyo=sh.convex_hull(sh.multipoints(base)).simplify(.02)if len(base)>3 else g
 if apoyo.area<g.area*.35:apoyo=g
 iv=g
 if piso is not None:
  w=f.v['W'][f.f['W']]-r['cen']
  plan=w[(np.ptp(w[:,:,1],axis=1)<.043)&(np.abs(w[:,:,1].mean(1)-piso)<.033)]
  assert len(plan),n
  iv=sh.convex_hull(sh.multipoints(plan.reshape(-1,3)[:,::2])).simplify(.02)
 return dict(path=r['path'],sha=r['sha'],angulo=0.,modelo=mod,c=f.c,cen=r['cen'],bb=np.asarray(r['bb'])[::2],piso=piso if piso is not None else .18,
  profundidad=abs(l[:,1].min()),pol=p,salidas=li,base=sh.get_coordinates(apoyo)[:-1],pisada=sh.get_coordinates(iv)[:-1],alto=r['h'],icono=f.icon)
def acceso_ext(CAT,PREF):
 for n,t in EXTRA.items():
  CAT[n]=obtener(n);PREF[n]=t[2][0][1]
if __name__=='__main__':save(T/'datos/postes02.json',{k:obtener(k)for k in EXTRA})
