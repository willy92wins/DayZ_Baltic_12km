"""El paso de inspección de la orilla alta se separa de la calzada. Control del lado este mirando al tráfico."""
from cuadrilla20 import *
def frontera(tr):
 w,e=OES,EST
 def alta(l,num,x,z,g=0.,h=None,ref=None,R=None):
  item=NV[num-1];assert item['Ref']==str(num)
  return tr.pon(l,item['Clase'],x,z,g,h=h,t='frontera',R=R,ref=ref or 'N3G.%02d'%num)
 # Paso secundario entre dos ramales. Las hojas se abren hacia +Z y la calzada pasa por -X.
 alta(w,1,0.,0.,h=.003,ref='L0000')
 r=mat(w.a,0,-.47)
 dx,dy,dz=np.array([5.12,0.,0.])@mat(0,0,-.47)
 alta(w,2,-.78,-12.,h=.086,R=r)
 alta(w,3,-.78+dx,-12.+dz,h=.086+dy,R=r)
 alta(w,7,-5.58,-1.69,h=suelo(w,[-5.58,-1.69])-w.y-.003)
 alta(w,14,3.717,-5.64,h=.067)
 alta(w,13,5.528,2.205,90.34,h=-.117)
 alta(w,5,.657,7.236,-45.9)
 alta(w,9,-6.14,3.61,88.72)
 alta(w,10,-6.172,7.36,95.41)
 alta(w,17,3.04,5.187,2.1)
 alta(w,18,3.54,-17.46,-11.0)
 # Las dos puertas de empleados tienen escaleras propias. La torre se alcanza desde detrás del edificio.
 alta(e,4,0.,0.,h=-.032,ref='L0104')
 alta(e,11,10.78,.261,89.3,h=.326)
 alta(e,8,7.86,-4.206,33.)
 alta(e,6,16.78,-4.462,62.2)
 alta(e,12,-10.51,.754,90.,h=-.087)
 alta(e,15,10.338,5.691,179.91)
 alta(e,16,10.85,-3.194,1.08)
 alta(e,19,-8.94,4.731,-56.216)
 # La alambrada se limita al lateral del terraplén. El generador de inventario se deja para la economía.
 alta(e,20,14.32,5.29,8.)
 for l,grupo in ((w,[('lamp_ind',5.673,-4.795,8.),('garbage_bin',5.37,-6.46,157.),('misc_boxwooden',6.617,-16.871,-4.83)]),
                 (e,[('lamp_ind',-9.663,-3.24,175.),('misc_bench3',-.38,4.448,179.),('garbage_bin',-3.949,4.431,-6.12),('misc_boxwooden',-5.486,4.23,9.12),('misc_pallets2',-8.58,-1.56,-8.51)])):
  for n,x,z,g in grupo:tr.pon(l,n,x,z,g)
 def mata(l,x,z,n,a,v):
  dep={'Abedul':.12,'Espino':.064,'Bajo':.084,'Alto':.16,'Sauce':.17}[n]
  tr.pon(l,'KPR_'+n,x,z,a,h=suelo(l,[x,z])-l.y-dep,t='ribera',R=mat(a)*v)
 # Hilera discontinua al pie del relleno, claros junto a las señales y vegetación baja en los hombros.
 for l,grupos in [(w,[(14.41,12.04,'Abedul',33.,1.074),(12.48,10.85,'Bajo',-78.,.81),(6.56,13.19,'Espino',-32.,.843),(3.39,17.35,'Bajo',81.,1.1),(8.44,17.73,'Abedul',121.,.89),
 (9.17,4.03,'Bajo',18.,.817),(11.49,-.13,'Espino',171.,.93),(19.11,-9.6,'Abedul',-89.,1.184),(15.85,-9.82,'Alto',79.,.815),(10.21,-13.02,'Bajo',42.,.753),(7.42,-16.18,'Bajo',98.,.927),
 (20.88,19.74,'Sauce',36.,1.04),(23.16,-21.37,'Sauce',-113.,.847),(-.32,25.9,'Abedul',18.,1.06),(1.72,24.21,'Bajo',12.,.9),(-.61,26.86,'Alto',85.,.64)]),
 (e,[(-15.27,5.61,'Abedul',49.,1.2),(-17.22,7.84,'Bajo',137.,.74),(-11.82,5.443,'Espino',89.,.81),(-11.46,9.685,'Bajo',-61.,.86),
 (-16.45,12.287,'Alto',78.,1.12),(-16.26,22.94,'Sauce',176.,1.08),(-4.676,10.01,'Bajo',-31.,.71),(-6.206,11.38,'Bajo',130.,1.092),
 (5.18,12.27,'Abedul',139.,1.109),(6.94,14.01,'Bajo',92.,.816),(3.645,15.71,'Espino',0.,.935),(8.24,15.587,'Abedul',31.,.82),
 (12.68,19.36,'Sauce',116.,.82),(19.84,8.392,'Bajo',13.,1.086),(20.21,11.27,'Espino',143.,.93),(22.58,4.109,'Bajo',78.,.88)])]:
  for punto in grupos:mata(l,*punto)
 return tr
if __name__=='__main__':
 from barrio20 import planta
 from plata20 import via
 for q in frontera(Brigada()).objs:
  if q['uso']=='ribera':continue
  l=SIT[q['zona']];d=via(l.n).distance(planta(q));print(q['ref'],q['nombre'],round(d,2),round(q['local'][2],3))
