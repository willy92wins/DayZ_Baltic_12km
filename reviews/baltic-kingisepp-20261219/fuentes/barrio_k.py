"""Entorno de las dos reservas. Se instancian únicamente modelos ya presentes en el WRP."""
from senda_k import *
from despiece_k import implantar
import math
from shapely import affinity
@lru_cache(None)
def catalogo():
 datos=read(hb.REG.parents[1]/'datos/modelos.json')
 nombres=set(read(DAT/'nombres.json'))
 return {k:q for k,q in datos.items()if q['path']in nombres}
@lru_cache(None)
def ejes_de_calle():
 rr=sh.union_all([sh.LineString(q) for q in carto()['caminos']if len(q)>=2 and sh.LineString(q).intersects(sh.box(3890,6800,3960,6920))])
 return rr.intersection(sh.box(3888,6800,3965,6920))
def plantilla(n):
 q=catalogo()[n]
 caja=np.array(q['visual']);cm=caja.mean(0)[::2]
 return q,cm
def cruce(k,x,z,g):
 if k in POSE:return calle(k,[x,z]),POSE[k][1]+g
 return np.array([x,z]),g
def referencia(l):
 nombre,n,k,x,z,a,uso=l
 p,g=cruce(k,x,z,a)
 q,c=plantilla(n)
 def transformar(r):return eje(p,g,np.array(r)-c)
 def polinomio(nom):
  r=q.get(nom)or q['volumen']
  return sh.Polygon(transformar(r)).convex_hull
 base=polinomio('zocalo');abrigo=polinomio('volumen')
 cuerpo=polinomio('casco')
 puntos=sh.get_coordinates(sh.segmentize(base,.70))[:-1]
 h=cota(puntos)
 return dict(ref=nombre,modelo=n,uso=uso,parte=k,p=p,g=g,c=c,vis=abrigo,base=base,cuerpo=cuerpo,dh=np.ptp(h),cota=float(cota(p)),hmin=h.min(),hmax=h.max(),acera=abrigo.distance(huella('pavement')),sendero=abrigo.distance(sh.LineString(senda())),pista=abrigo.distance(ejes_de_calle()),tren=abrigo.distance(huella()),mascara=int(np.max(hb.terreno(np.vstack([puntos,p])))))
def fincas():
 return [
 ('Tiendas frente al mercado','houseblock_1f1','K01',-7.74,-24.12,1.3,'comercio'),
 ('Quiosco de prensa','city_stand_news1','K01',3.98,-24.83,.5,'comercio'),
 ('Parada de autobús','busstop_village','K01',10.28,-19.12,182.,'servicio'),
 ('Vivienda del cruce','house_1w08','K01',20.47,-24.656,186.,'vivienda'),
 ('Casa del camino alto','house_1w03','K01',-47.16,-24.87,88.3,'vivienda'),
 ('Casa de la esquina','house_1w10','K01',-65.4,-25.837,-3.6,'vivienda'),
 ('Casa del tendero','house_1w09_yellow','K01',-55.4,-2.36,-89.,'vivienda'),
 ('Taller de carros','workshop1','R',3739.4,6885.1,166.,'taller'),
 ('Cochera del taller','garage_small','R',3728.0,6886.4,-6.,'taller'),
 ('Guardés de la vía','house_1w02','R',3874.4,6870.35,1.,'vivienda'),
 ('Reparación de ruedas','workshop2','R',3916.8,6836.2,116.,'taller'),
 ('Garaje de vía','garage_small','K02',14.39,23.21,6.,'taller')]
def valorar(li):
 res=[]
 for a in li:
  r=referencia(a)
  sol=[s['ref']for s in res if r['vis'].distance(s['vis'])<.35]
  res.append(r)
  print(r['ref'],r['p'].round(1),'cota',round(r['cota'],2),'dif',round(r['dh'],2),'separación',np.round([r[b]for b in ['acera','sendero','pista','tren']],1).tolist(),'prot',r['mascara'],*sol)
 return res
if __name__=='__main__':valorar(fincas())
