"""Objetos de uso diario de la plaza. Perfiles de tubos y llantas solo de cerca."""
from apoyos_r import *
def aro(f,x,z,y,r,a,mat,n,ang=(0,2*pi),grosor=None):
 lo,hi=ang
 w=a*.671 if grosor is None else grosor
 f.ribbon(x,z,r-a,r,y-w,y+w,mat,n,lo,hi,True,-1)
 f.ribbon(x,z,r-a,r,y+w,y+w,mat,n,lo,hi,False,1)
def rueda(f,x,z,y,r,carro=False):
 m=f.m
 c=m.lod==1
 aro(f,x,z,y,r,.052 if carro else .034,'grafitoK',27 if c else 16)
 if c:aro(f,x,z,y,r-(.046 if carro else .033),.022 if carro else .016,'cobreK'if carro else'aceroK',24)
 f.tube((x,y-.065,z),(x,y+.065,z),.054 if carro else .026,'hierroK',10 if c else 6)
 num=(10 if carro else 18)if c else 8
 for i in range(num):
  t=2*pi*i/num
  p=[x+cos(t)*(r-.046),y,z+sin(t)*(r-.046)]
  orig=[x+cos(t+.31)*.018,y+(.032 if i%2 else -.032),z+.018*sin(t+.31)]
  if carro and c:f.beam(orig,p,.027,.028,'colaK',up=f.v,ends=False)
  else:
   v=np.array(p)-orig
   d=np.array([v[2],.0,-v[0]])*(.019 if not c else .009)
   q=f.p([orig-d,p-d,p+d,orig+d])
   m.face(q,'aceroK',f.v)
   m.face(q[::-1],'aceroK',-f.v)
def sillin(f,c):
 # Secciones oblongas de cuero negro sobre raíles y muelles. Piel de 20 a 62 mm.
 m=f.m
 cortes=[(-.292,.036,.012,1.003),(-.272,.088,.024,.991),(-.238,.113,.031,.982),(-.188,.106,.029,.979),
         (-.132,.075,.026,.973),(-.075,.045,.02,.976),(.002,.033,.019,.976),(.021,.017,.011,.975)]
 if not c:cortes=cortes[::2]+[cortes[-1]]
 N=10 if c else 6
 def aro_s(x,w,h,z):
  return f.p([[x,w*cos(t),z+h*sin(t)+.008*(sin(t)**2)*(-x)]for t in 2*pi*np.arange(N)/N])
 anillos=[aro_s(*q)for q in cortes]
 for i,(a,b)in enumerate(pairwise(anillos)):
  for j in range(N):
   u=(j+1)%N
   col='grafitoK'if j!=N-1 or not c else 'hierroK'
   m.face([a[j],a[u],b[u],b[j]],col)
 for a,v in [(anillos[0],-f.u),(anillos[-1],f.u)]:
  for j in range(N):m.face([a[j-1],a[j],a.mean(0)],'grafitoK',v)
 if not c:return
 for s in [-1,1]:
  f.tube((-.072,s*.03,.964),(-.154,s*.027,.921),.008,'aceroK',5,close=False)
  f.tube((-.144,s*.018,.921),(-.243,s*.065,.907),.007,'aceroK',6,close=False)
  f.tube((-.237,s*.069,.907),(-.237,s*.069,.964),.022,'hierroK',8)
  for z in [.914,.933,.952]:f.tube((-.237,s*.069,z),(-.237,s*.069,z+.008),.024,'aceroK',8,close=False)
  f.tube((-.26,s*.081,1.004),(-.26,s*.081,1.009),.007,'cobreK',6)
 f.tube((-.152,-.041,.923),(-.152,.041,.923),.018,'cobreK',8)
def remates(f):
 for i in range(5):
  a=i*2*pi/5-.47
  f.beam((.026,-.087,.315),(.026+.104*cos(a),-.087,.315+.104*sin(a)),.013,.018,'aceroK',up=f.v,ends=False)
 f.tube((.026,-.119,.315),(.026,.108,.315),.031,'hierroK',10)
 f.tube((.026,-.126,.315),(.026,-.117,.315),.016,'cobreK',6)
 for sg in (-1,1):
  f.tube((.211,sg*.269,1.129),(.192,sg*.268,1.128),.025,'grafitoK',9,.019)
  f.tube((.311,sg*.264,1.115),(.299,sg*.265,1.116),.028,'aceroK',9,close=False)
  f.tube((.345,sg*.218,1.101),(.267,sg*.215,1.053),.008,'aceroK',6)
 # Pieza del timbre con su aro y cabeza roscada. Un único cable al freno delantero.
 f.tube((.364,.164,1.109),(.364,.164,1.115),.042,'hierroK',10,close=False)
 f.tube((.364,.164,1.138),(.364,.164,1.146),.019,'cobreK',10,.006)
 w=[(.34,-.209,1.082),(.468,-.161,1.056),(.516,-.131,1.006),(.55,-.118,.901),(.525,-.103,.821),(.435,-.055,.726)]
 for a,b in pairwise(w):f.tube(a,b,.006,'grafitoK',4,close=False)
 for s in (-1.,1.):
  f.tube((.548,.054*s,.351),(.846,s*.028,.534),.007,'aceroK',5,close=False)
  f.tube((-.548,.054*s,.351),(-.921,s*.028,.283),.007,'aceroK',5,close=False)
def bicicleta(f):
 # Rueda trasera, pedalier, sillín de muelles, cuadro bajo, potencia y portaequipaje.
 m=f.m
 if m.lod==4:return
 c=m.lod==1
 f.box(-.832,.856,-.09,.088,.074,.794,None,'iron')
 if m.lod==3:
  for x in (-.548,.548):aro(f,x,.349,0,.345,.056,'grafitoK',11)
  for p,q in [((-.555,0,.37),(-.082,0,.797)),((-.548,0,.37),(.027,0,.34)),((.027,0,.34),(.393,0,.87)),((.548,0,.361),(.392,0,.99)),((-.081,0,.73),(.392,0,.77))]:f.beam(p,q,.049,.043,'verdeK',ends=False)
  return
 for j,x in enumerate([-.548,.548]):
  z=calce(f,x,0.,.004)+.353
  rueda(f,x,z,0,.353)
  if c:aro(f,x,z,0,.387,.019,'verdeK',15,(-.119*pi if not j else .28*pi,1.08*pi if not j else 1.15*pi),.036)
  if j:zn=z
  else:zr=z
 def b(a,v,r=.022,t='verdeK'):
  if c:f.tube(a,v,r,t,7,close=False)
  else:f.beam(a,v,2*r,2*r,t,ends=False)
 p=(.026,0,.315);s=(-.104,0,.841);k=(.369,0,.861)
 for v in [-.062,.062]:
  b((-.548,v,zr),p,.015);b((-.548,v,zr),s,.012)
  b((.548,v,zn),(.49,v,.438),.016)
  b((.49,v,.438),(.414,.37*v,.748),.019)
 b(p,s);b(p,(.412,0,.702),.026);b((-.083,0,.768),k)
 b((.418,0,.698),k,.028)
 b((.375,0,.842),(.327,0,1.075),.019,'aceroK')
 b((.327,0,1.075),(.424,0,1.078),.019,'aceroK')
 b((-.093,0,.82),(-.14,0,.943),.018,'aceroK')
 sillin(f,c)
 b((.425,-.174,1.078),(.425,.174,1.078),.018,'aceroK')
 for v in (-1,1):
  b((.425,v*.174,1.078),(.335,v*.261,1.112),.019,'aceroK')
  b((.337,v*.261,1.112),(.211,v*.269,1.129),.025,'grafitoK')
  b((-.556,v*.065,zr),(-.667,v*.104,.772),.013,'hierroK')
  b((-.796,v*.103,.773),(-.279,v*.103,.773),.012,'hierroK')
  b((-.282,v*.103,.773),(-.1,v*.051,.753),.013,'hierroK')
 if c:
  for x in np.linspace(-.786,-.318,5):b((x,-.101,.776),(x,.101,.776),.009,'hierroK')
  aro(f,.026,.315,-.087,.114,.019,'cobreK',19)
  remates(f)
  for j in [-1,1]:
   b((.022,j*.096,.317),(.022+j*.123,j*.097,.295-j*.084),.015,'aceroK')
   f.box(.022+j*.123-.045,.022+j*.123+.045,j*.101,j*.185,.28-j*.084,.319-j*.084,'grafitoK')
  for d in (-1.,1.):b((-.548,-.077,zr+.035*d),(.023,-.088,.315+.104*d),.006,'hierroK')
  b((-.244,.074,.303),(-.291,.231,calce(f,-.291,.231,.016)),.011,'hierroK')
  f.tube((.379,0,.913),(.469,0,.927),.054,'grafitoK',10,.061,False)
  f.tube((.468,0,.927),(.478,0,.929),.052,'huesoK',10)
  f.box(-.806,-.783,-.044,.044,.74,.822,'burdeosK')
  f.tube((.364,.164,1.077),(.364,.164,1.139),.041,'cobreK',9,.026)
def cajon_bajo(f):
 m=f.m
 if m.lod>=3:return
 w=.73;h=1.177
 for sg in (-1.,1.):
  a=w*.5*sg
  for s in (-1.,1.):
   f.beam((a,s*.34,calce(f,a,s*.34)),(a,0,h),.055,.052,'maderaK')
  if m.lod==1:f.beam((a,-.207,.504),(a,.208,.512),.02,.022,'hierroK')
 f.box(-w*.54,w*.54,-.055,.054,h,h+.047,'colaK',None,True)
 f.box(-w*.5,w*.5,-.257,.254,.0,1.17,None,'wood')
 for s,n in [(-1.,'pizarra'),(1.,'precios')]:
  p=f.p([[-w*.454,s*.298,.244],[w*.454,s*.298,.244],[w*.454,s*.028,1.152],[-w*.454,s*.028,1.152]])
  m.prism(p,-s*.038*f.v,[n,'colaK','maderaK','colaK','maderaK','colaK'])
  v=0 if s<0 else 1
  if m.lod==1:
   for z0,y0 in ((.235,.296),(1.142,.038)):
    f.box(-w*.479,w*.479,s*y0-.036,s*y0+.036,z0-.023,z0+.017,'maderaK')
def carro(f):
 m=f.m;c=m.lod==1
 f.box(-.78,.82,-.521,.52,.06,.837,None,'wood')
 if m.lod>=3:
  f.box(-.781,.794,-.416,.416,.412,.856,'maderaK')
  for a in [-.473,.473]:f.box(-.335,.314,a-.049,a+.049,0,.616,'grafitoK')
  return
 for s in (-1,1):
  y=.509*s
  rueda(f,.047,.35+calce(f,.047,y,.007),y,.35,True)
  f.beam((-.649,y*.614,.382),(1.573,y*.641,.641),.063,.068,'maderaK')
  f.box(-.673,-.612,y*.52-.054,y*.52+.054,calce(f,-.646,y*.52,.012),.394,'colaK')
  for x in [-.742,.73]:
   f.box(x-.034,x+.034,y*.77-.028,y*.77+.028,.402,.99,'verdeK')
 f.tube((.047,-.602,.351),(.047,.602,.351),.048,'cobreK',9)
 f.box(-.777,.776,-.431,.431,.481,.552,'colaK',None,True)
 for i in range(3):
  z=.561+.136*i
  for v in [-1,1]:
   f.box(-.789,.786,v*.425-.023,v*.425+.023,z,z+.104,'maderaK')
   f.box(v*.755-.016,v*.755+.016,-.41,.41,z,z+.104,'maderaK')
 if c:
  for sg in (-1,1):
   for j in [-.639,.647]:f.box(j-.029,j+.029,sg*.454-.009,sg*.454+.009,.539,.967,'cobreK')
   f.tube((1.507,sg*.327,.638),(1.719,sg*.327,.671),.042,'hierroK',9)
  caja(f.sub(-.392,.083,.556,.08),.604,.43,.302)
  caja(f.sub(.312,-.022,.555,-.17),.576,.409,.321,False)
  caja(f.sub(.31,.006,.875,-.082),.573,.407,.295)
  placa(f,.0,-.466,.735,.491,.179,'etiqueta')
  f.box(.849,1.45,-.328,.329,.285,.65,None,'wood')
