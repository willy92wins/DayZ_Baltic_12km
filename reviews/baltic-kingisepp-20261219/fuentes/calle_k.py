"""Mobiliario de las reservas. Asiento local sobre la misma cota que la huella de cada pie."""
from pisos_k import *
from enseres_k import *
from estiba_k import palet
from patina_k import hierba
def zreal(k,x,y):
 p=calle(k,[x,y])
 return altura_k(k,[x,y])+(.025 if sh.contains_xy(suelo_metro(k),*p)else 0.)
def colocar(m,grupo,x,y,g=0.):
 u=m.en(grupo,x,y,zreal(m.k,x,y),g)
 m.sitios[grupo]=[x,y,float(u.o[2]),g]
 return u
def pie(f,x,y,l=.046):
 a,b,c=f.pt(x,y,0.)
 z=zreal(f.m.k,a,b)
 f.m.anclajes.append(dict(grupo=f.m.group,xy=[a,b],superficie=z,prof=l))
 return z-c-l
def banco(f,d=2.21):
 m=f.m
 a=d/2
 for x in (-a+.214,a-.214):
  f.box(x-.078,x+.078,-.229,.229,min(pie(f,x,-.198),pie(f,x,.198)),.394,'sillarK',None,True)
  if m.lod<=2:
   viga(f,(x,.163,.353),(x,.286,.991),.069,.06,'verdeK')
   f.box(x-.131,x+.131,-.258,.258,.313,.39,'verdeK')
 f.box(-a,a,-.223,.235,-.025,.478,None,'wood')
 f.box(-a,a,.179,.278,.391,.914,None,'wood')
 if m.lod<=2:
  for t in range(4):f.box(-a,a,-.239+t*.122,-.132+t*.122,.386,.455,'maderaK',None,True)
  for t in range(3):
   y=.168+t*.024
   f.box(-a,a,y,y+.056,.566+t*.131,.681+t*.131,'verdeK' if t!=1 else'maderaK')
   if m.lod==1:pernos(f,[(x,t*.131+.63)for x in(-a+.219,a-.219)],y-.003,.016)
 elif m.lod<=4:
  f.box(-a,a,-.242,.243,.376,.463,'maderaK')
  f.box(-a,a,.197,.26,.56,.903,'verdeK')
def cesto(f):
 m=f.m
 f.box(-.227,.226,-.202,.202,-.022,.636,'verdeK','iron',True)
 if m.lod<=2:
  f.box(-.264,.264,-.214,.214,.604,.691,'cobreK')
  f.box(-.23,.23,-.187,.187,.691,.696,'grafitoK')
  for x in (-.226,.226):
   f.box(x-.021,x+.021,-.08,.087,pie(f,x,0.),.928,'hierroK')
  f.box(-.271,.271,-.224,.226,.92,.975,'verdeK')
  if m.lod==1:poster(f,0,-.209,.361,.237,.214,'sello')
from detalle_k import apoyar,curvar,forja
def farol(f,d=5.23):
 m=f.m
 f.box(-.187,.187,-.186,.186,-.197,.427,'sillarK','concrete',True)
 f.box(-.087,.087,-.087,.089,.42,d-.165,None,'iron')
 n=14 if m.lod==1 else 7
 f.tube((0,0,.365),(0,0,d),.098,'verdeK',n,.063,False)
 if m.lod>=4:
  f.box(-.216,.218,-1.099,.028,d-.041,d+.126,'hierroK')
  return
 for z,r,h in ((.41,.138,.42),(.76,.116,.12),(d-.459,.092,.218),(d-.061,.084,.144)):
  f.tube((0,0,z),(0,0,z+h),r,'cobreK',n,r*.87,False)
 if curvar(f,d):forja(f,d)
 else:arco_tubo(f,[(0,0,d-.41),(0,0,d),(0,-.121,d+.277),(0,-.336,d+.376),(0,-.89,d+.376),(0,-1.09,d+.27),(0,-1.19,d+.139)],.059,'verdeK',n)
 viga(f,(0,0,d-.346),(0,-.681,d+.369),.047,.048,'hierroK')
 f.tube((0,-1.19,d+.196),(0,-1.19,d-.016),.114,'verdeK',n,.377,False)
 f.tube((0,-1.19,d-.016),(0,-1.19,d-.125),.371,'hierroK',n,.38,False)
 f.tube((0,-1.19,d-.069),(0,-1.19,d-.291),.211,'molduraK',n,.099)
 if m.lod<=2:
  f.box(-.112,.105,-.161,-.065,1.31,1.615,'aceroK')
  poster(f,0,-.174,1.466,.16,.201,'peligro')
def valla_baja(f,long,altura=.67):
 m=f.m
 pts=np.linspace(-long/2,long/2,1+max(2,round(long/1.94)))
 h=[]
 for x in pts:
  z=pie(f,x,0,.12)
  f.box(x-.059,x+.059,-.06,.06,z,z+altura+.145,'hierroK','iron',True)
  h.append(z+altura+.104)
 for j,(x,X) in enumerate(pairwise(pts)):
  for a in ((0.,-.30)if m.lod<=2 else (0.,)):
   viga(f,(x,.0,h[j]+a),(X,.0,h[j+1]+a),.071,.067,'verdeK',None,True)
  p=f.p([[x,.0,h[j]-altura],[X,.0,h[j+1]-altura],[X,.0,h[j+1]],[x,.0,h[j]]])
  m.prism(p-.038*f.v,.076*f.v,None,'guard')
def anuncio(f,t,w,h,z):
 m=f.m
 for x in [-w*.386,w*.386]:
  f.box(x-.061,x+.061,-.044,.044,pie(f,x,0,.168),z+h*.513,'aceroK','iron',True)
  if m.lod<=3:
   f.box(x-.125,x+.125,-.109,.123,pie(f,x,0.,.144),.181,'sillarK')
 placa(f,0,-.132,z,w,h,t,'verdeK',.088,'metalplate')
 if m.lod<=2:f.box(-w*.531,w*.531,-.209,.095,z+h*.5,z+h*.5+.047,'aceroK')
def puesto_calle(f):
 m=f.m
 mesa(f,2.4,.861,.792)
 if m.lod>=4:return
 for x in (-1.104,1.104):
  f.box(x-.041,x+.041,.336,.414,pie(f,x,.384),2.32,'verdeK','wood',True)
  viga(f,(x,.38,1.72),(x,-.55,2.102),.057,.059,'colaK')
 f.box(-1.154,1.154,.329,.411,2.22,2.329,'colaK')
 if m.lod<=2:
  from fino_k import tela_calle
  tela_calle(f)
 else:
  m.prism(f.p([[-1.28,-.603,2.072],[1.28,-.603,2.072],[1.28,.431,2.336],[-1.28,.431,2.336]]),UP*.045,'lonaK',None,True)
  f.box(-1.283,1.283,-.616,-.579,1.892,2.108,'lonaK')
 if m.lod<=2:
  caja(f.sub(-.591,.012,.794,.031))
  caja(f.sub(.179,.023,.795,-.038),et=False)
  papel(f,.63,-.121,.799,.231,.263,-19)
  placa(f,.0,-.65,2.02,.781,.182,'fruta')
def frente(m):
 from borde_calle_k import remate
 remate(m)
 banco(colocar(m,'Banco de la parada',-8.38,-7.051))
 banco(colocar(m,'Banco de la fuente',6.62,-7.037,1.5))
 cesto(colocar(m,'Papelera de mercado',8.032,-7.16,7))
 farol(colocar(m,'Farola de calle',-10.913,-8.742,-24))
 farol(colocar(m,'Farola del cruce',10.662,-8.68,25))
 puesto_calle(colocar(m,'Puesto de temporada',-4.763,-7.135,-4.))
 anuncio(colocar(m,'Aviso de entrada',13.37,-7.845,26),'nombre',1.73,.377,1.64)
 anuncio(colocar(m,'Llegada desde la carretera',-16.395,-8.542,-26),'ciudad',2.52,.368,1.97)
 valla_baja(colocar(m,'Guarda de la esquina',14.182,-2.974,89.),3.14)
 valla_baja(colocar(m,'Baranda de ribera',7.361,10.36,-6.),6.46,.79)
 banco(colocar(m,'Banco hacia el agua',5.38,8.52,174))
 f=colocar(m,'Envases devueltos',-13.289,3.892,-9)
 def envases(f):
  palet(f);caja(f.sub(-.16,.037,.151,.018),sol=True)
  caja(f.sub(.147,.098,.463,-.327))
 apoyar(m,m.group,envases,zreal)
 if m.lod<=2:
  for i0,(x,y)in enumerate([(-13.748,4.582),(-8.83,6.519),(-6.48,6.702),(3.926,6.512),(12.62,4.72),(14.082,-5.536),(13.72,-6.085)]):
   hierba(colocar(m,'Hierba de lindero '+str(i0),x,y),.362)
def patio(m):
 farol(colocar(m,'Apoyo de luz del muelle',11.852,8.728,213),5.87)
 farol(colocar(m,'Apoyo de luz de almacén',-12.31,7.916,122),5.70)
 anuncio(colocar(m,'Cartel de playa de vías',15.173,4.178,185),'ciudad',4.215,.71,2.14)
 anuncio(colocar(m,'Camino al mercado',3.24,15.061,117),'tarifa',1.724,.61,1.863)
 valla_baja(colocar(m,'Guarda de muelle',-16.382,5.235,13),5.721,.81)
 valla_baja(colocar(m,'Guarda de cargas',19.822,5.421,7),3.7,.74)
 f=colocar(m,'Caballetes de descanso',-9.87,14.95,6.)
 def carga(f):
  palet(f)
  tablones(f.sub(0,0,.15,-.063),1.118,.849,.639)
 apoyar(m,m.group,carga,zreal)
 for j,x in enumerate([-13.12,-6.03,4.36,5.971,11.44,15.163,-17.94]):
  if m.lod<=2:hierba(colocar(m,'Espigas '+str(j),x,8.62+.49*math.sin(11*j)),.34)
def alrededores(k,i):
 m=Villa(i,k)
 losetas(m,k)
 (frente if k=='K01' else patio)(m)
 return m
if __name__=='__main__':
 for k in KM:
  for i in range(1,5):
   m=alrededores(k,i);print(k,i,m.counts()['tris'],len(m.solids),len(m.road))
