"""Remate del patio de mercancías. El bisel forma parte de la losa pisable."""
import shapely as sh
import numpy as np
from functools import lru_cache

def terraplen(g):
 # Retirar la lengua bajo el extremo del muelle. Dejar un hueco real de tierra
 # entre la pared y la última zapata, junto al dado de la farola.
 sobra=sh.Polygon([(10.306,5.63),(10.306,6.125),(10.431,6.319),(10.622,6.352),
  (10.714,6.458),(10.907,6.507),(11.201,6.531),(11.304,6.664),
  (11.606,6.735),(11.656,6.924),(11.871,7.035),(11.962,7.346),
  (12.093,7.538),(12.135,7.736),(12.057,8.059),(11.924,8.197),
  (11.679,8.345),(11.574,8.557),(14.105,9.088),(14.105,5.63)])
 apoyo=sh.box(9.813,6.074,10.213,8.282)
 assert g.covers(apoyo) and sobra.is_valid
 a=g.difference(sobra)
 # Tierra al pie de los dos paños ciegos, con las esquinas de escalera intactas.
 for s in (-1,1):
  a=a.difference(sh.Polygon([(s*x,y)for x,y in [(2.17,5.51),(2.17,6.102),
   (2.332,6.298),(2.67,6.352),(2.871,6.479),(3.291,6.435),
   (3.504,6.393),(3.764,6.228),(3.852,6.078),(3.852,5.51)]]))
 assert a.covers(apoyo) and not a.covers(sh.Point(13.033,7.2))
 assert 3.5<g.area-a.area<4.7 and a.is_valid
 return a

@lru_cache(1)
def patio(g):
 a,=[q for q in sh.get_parts(g) if q.covers(sh.Point(7.,7.))]
 return a

@lru_cache(1)
def cintura(g):
 # Línea interior con estaciones más separadas que las mellas del canto.
 # El intervalo de transición tiene 15 a 38 cm en los tramos rectos.
 interior=sh.Polygon([(-12.432,8.062),(-11.677,8.255),(-11.241,8.465),(-10.56,8.74),
  (-10.236,9.104),(-9.68,9.151),(-9.218,9.339),(-7.396,9.403),(-6.601,9.317),
  (-5.609,9.441),(-5.178,9.636),(-4.254,9.493),(-3.432,9.804),(-2.272,9.952),
  (-1.841,10.109),(-1.28,10.122),(-.694,10.042),(-.188,10.133),(.337,10.047),
  (.773,10.073),(1.132,9.974),(2.191,9.898),(3.085,9.577),(3.871,9.527),
  (4.382,9.223),(5.191,9.066),(6.261,9.102),(7.204,8.826),(8.417,8.586),
  (9.374,8.649),(9.938,8.582),(10.427,8.243),(11.396,8.189),(11.731,7.957),
  (11.844,7.741),(11.698,7.354),(11.506,7.109),(11.17,6.873),(10.588,6.641),
  (10.128,6.311),(10.088,5.414),(15.104,5.414),(15.104,11.413),(-12.432,11.413)])
 assert interior.is_valid
 limite=sh.intersection(g.boundary,interior)
 assert 24.<limite.length<37.,limite.length
 f=sh.intersection(g,interior)
 cuerpo=g.difference(interior)
 assert abs(f.area+cuerpo.area-g.area)<1.e-6 and 4.<f.area<11.,f.area
 return f,cuerpo,limite

def realce(xy,g):
 # Altura medida desde el triángulo de terreno de DayZ bajo cada vértice.
 franja,_,filo=cintura(g)
 xy=np.asarray(xy)
 u,v=xy[...,0],xy[...,1]
 grava=.0058+.0023*np.sin(u*2.39+v*.981)+.0012*np.sin(v*2.133-u*4.137)
 a=sh.intersects_xy(franja.buffer(2.e-6),u,v)
 borde=sh.distance(sh.points(xy),filo)
 # Dar a la línea interior la cota nominal, también en cruces con aristas del terreno.
 s=np.clip(borde/.147,0.,1.)
 return np.where(a,grava+(.025-grava)*s,.025)
def pestana(m,pt,g):
 # El labio reutiliza los vértices del firme ya partido en la retícula del mapa.
 from traza_r import UP
 m.group='Contramuelle · planchas de hormigón'
 z=0.
 for p in pt:
  a,b=p[1]-p[0],p[2]-p[0]
  sentido=a[0]*b[1]-a[1]*b[0]
  if abs(sentido)<.000001:continue
  for i in range(3):
   A=p[i-1];B=p[i]
   D=np.linalg.norm(B[:2]-A[:2])
   if D<.0004:continue
   if g.boundary.distance(sh.Point((A[:2]+B[:2])*.5))>2.e-6:continue
   z+=D
   n=np.cross(B-A,UP)
   m.face([A,B,B-.12*UP,A-.12*UP],'sillarK',n if sentido>0 else -n)
   _,material,pos,uv=m.faces[-1]
   assert material=='base_muro',(material,m.group)
   uv[:,1]=.498+np.clip((A[2]-pos[:,2])*.691,-.063,.174)
 assert abs(z-g.length)<.015,(z,g.length)
