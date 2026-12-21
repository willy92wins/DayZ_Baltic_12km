"""Centros de calle en el plano topográfico. El viario regional permanece intacto."""
from trama_z import *
def encargo(k):
 return Reserva(k,*{
  'G':(-10.5,43.,-7.,18.,11.,1.2,0.,-2.8),
  'L':(-53.,75.,-11.,24.,14.,1.8,0.,3.2),
  'N':(-110.,55.,-19.,20.,12.,1.5,1.8,-3.6)
 }[k])
# Semiancho útil y ejes en coordenadas del núcleo. Los extremos indicados se atan al camino real.
EJES={
'G':[
 ('Vuelta de las villas',2.56,'caminos','pistas',[(22,70),(26,60),(21,43),(16,28),(16,14),(25,1),(29,-12),(28,-32),(24,-53),(17,-68),(6,-77),(-9,-81),(-25,-80),(-39,-74),(-55,-65)]),
 ('Calle del jardín',2.19,'pistas',None,[(-44,-43),(-31,-49),(-17,-53),(-4,-53),(12,-52),(24,-53)]),
 ('Ronda baja',2.46,None,None,[(-39,-74),(-44,-88),(-41,-102),(-27,-111),(-7,-114),(9,-112),(21,-105),(24,-89),(17,-68)]),
 ('Alameda',1.25,'pistas','pistas',[(-23,28),(-16,29),(-10,30),(-5,29),(-2,26)]),
 ('Paseo de los juegos',1.31,None,None,[(-10,30),(-12,23),(-10,14),(-5,7),(4,6),(11,9),(16,14)]),
 ('Vereda del carrusel',1.05,'pistas',None,[(-1,28),(5,28),(11,28),(16,28)]),
 ('Tras el parque',1.78,'pistas','pistas',[(-27,56),(-18,55),(-11,56),(-5,58),(8,58),(15,57)]),
 ('Senda del quiosco',.92,'pistas',None,[(-18,-5),(-12,1),(-5,7)]),
 ('Atajo de los patios',1.12,None,None,[(6,-77),(4,-64),(-4,-53),(-4,-42),(-1,-31),(.35,-16),(1,-6),(4,6)])
],
'L':[
 ('Calle de las entregas',2.94,'carreteras',None,[(60,162),(48,159),(38,150),(30,134),(22,119),(9,105),(-8,97),(-29,95),(-51,92),(-68,87),(-85,81),(-96,69),(-98,56),(-92,46),(-79,39)]),
 ('Paseo de la feria',1.96,'caminos',None,[(3,43),(-10,47),(-22,53),(-35,58),(-50,58),(-66,51),(-79,39)]),
 ('Ronda de los talleres',2.63,'caminos',None,[(-8,23),(-25,29),(-42,29),(-61,29),(-79,39),(-90,38),(-105,39),(-118,46),(-121,64),(-113,77),(-96,81),(-85,81)]),
 ('Portal de los hortelanos',1.29,None,None,[(-42,29),(-41,40),(-47,51),(-50,58)]),
 ('Paso de los sacos',1.12,None,None,[(-22,53),(-29,63),(-32,74),(-29,87),(-29,95)]),
 ('Patio del peso',1.26,None,None,[(-79,39),(-78,56),(-76,70),(-76,78),(-85,81)]),
 ('Vereda del molino',1.04,'caminos',None,[(-22,-12),(-28,-7),(-39,0),(-48,11),(-52,21),(-61,29)])
],
'N':[
 ('Calle de los gremios',2.55,'caminos',None,[(-38,-8),(-40,6),(-48,20),(-60,29),(-73,35),(-88,37),(-102,36),(-118,28),(-130,26)]),
 ('Calle del muro',2.34,'caminos',None,[(-111,-55),(-118,-34),(-128,-17),(-132,5),(-130,26),(-132,42),(-132,56),(-122,69),(-105,74),(-92,80),(-80,84)]),
 ('Pasaje de la lonja',1.91,None,None,[(-88,37),(-87,49),(-82,61),(-78,72),(-80,84),(-94,94),(-116,96),(-129,88),(-132,77),(-132,56)]),
 ('Plazuela de la piedra',1.6,None,None,[(-132,42),(-121,40),(-111,40),(-101,42),(-87,49)]),
 ('Callejón del horno',1.08,None,None,[(-78,72),(-64,67),(-58,56),(-56,43),(-60,29)]),
 ('Atajo del taller',1.24,'caminos',None,[(-81,-25),(-74,-15),(-69,-6),(-70,6),(-76,19),(-73,35)]),
 ('Recodo de la huerta',1.04,None,None,[(-118,28),(-115,17),(-117,3),(-115,-14),(-118,-34)])
]}
# Estancias. El centro de cada solar se deja libre aunque quede previsto el uso futuro.
PLAZAS={
'G':[[(-19,28),(-16,34),(-8,35),(-3,33),(-4,28),(-11,24)],
     [(1,-84),(9,-83),(12,-78),(7,-71),(1,-73),(-2,-79)]],
'L':[[(-65,55),(-63,62),(-53,65),(-38,66),(-32,61),(-37,54),(-48,50),(-57,50)],
     [(-61,84),(-58,94),(-43,96),(-42,87),(-46,86)]],
'N':[[(-118,33),(-117,42),(-104,46),(-94,46),(-90,40),(-95,33),(-103,30),(-113,31)],
     [(-97,74),(-97,81),(-84,87),(-73,84),(-78,77),(-88,72)]]}
class Ciudad:
 def __init__(self,k):
  self.k=k;s=self.s=Solar(k);self.o=s.p;self.r=encargo(k)
  self.ejes=[]
  for tag,w,ini,fin,pp in EJES[k]:
   p=np.asarray(pp,float)+s.p
   for i,cl in ((0,ini),(-1,fin)):
    if cl:
     a=sh.Point(p[i]);v=min((g for t,g in s.vias if t==cl),key=a.distance)
     assert v.distance(a)<10,(tag,i,v.distance(a))
     p[i]=v.interpolate(v.project(a)).coords[0]
   self.ejes.append((tag,w,suave(p)))
  self.plazas=[sh.Polygon(s.p+pp).buffer(-1.35).buffer(1.35)for pp in PLAZAS[k]]
  self.solar=self.r.guarda
  self.bocas=[]
  for j,(a,b)in enumerate(self.r.accesos):
   v=min((g for t,w,g in self.ejes),key=sh.Point(b).distance)
   c=nearest_points(sh.Point(b),v)[1].coords[0]
   self.bocas.append((2.44 if k=='L'and j else 1.28,sh.LineString([a,b,c])))
  self.franjas=[g.buffer(w,quad_segs=5)for t,w,g in self.ejes]+[g.buffer(w)for w,g in self.bocas]
 def probar(self):
  s=self.s
  print(s.k,'solar',self.r.p,self.r.cota,np.round(np.ptp(self.r.y),3),'pistas',min(g.distance(self.solar)-RETIRO[t]for t,g in s.vias))
  print('plazas',np.round([g.distance(self.solar)for g in self.plazas],1))
  for t,w,g in self.ejes:
   ps=tomar(g,.4);v=elev(ps);b=g.buffer(w)
   f=[(N[s.row(j)['model']].split('/')[-1],round(g.distance(geom),2))for j,(tg,geom)in s.fijos.items()if tg in ('fijo','ribera','calzada') and b.distance(geom)<.65]
   print(t,round(g.length,1),'máx%',round(100*np.max(np.abs(np.diff(v))/norm(np.diff(ps,axis=0))),1),'solar',round(g.distance(self.solar)-w,1),'húmeda',calidad(ps).max(),f)
if __name__=='__main__':
 for k in K:Ciudad(k).probar()
