"""Desgaste del mobiliario de expedición. Se apagan primero las siluetas de pocos centímetros."""
from forma_k import *
def calefaccion(f):
 # Cuerpo de fundición y dos colectores. Las columnas moldeadas ocultan el cuerpo en el nivel próximo.
 m=f.m
 f.box(-.847,.848,-.241,-.069,.159,.759,None,'iron')
 if m.lod==3:
  f.box(-.837,.839,-.278,-.126,.165,.732,'molduraK')
  return
 for h in (.215,.688):
  if m.lod==1:f.tube((-.838,-.174,h),(.838,-.174,h),.052,'colaK',8)
  else:f.box(-.849,.843,-.188,-.108,h-.05,h+.05,'colaK')
 for j,x in enumerate(np.linspace(-.779,.778,13)):
  if m.lod==2:
   f.box(x-.04,x+.04,-.274,-.11,.162,.75,'molduraK')
   continue
  ring=[(-.166,.149),(-.22,.16),(-.277,.229),(-.267,.64),(-.237,.731),(-.17,.758),(-.117,.735),(-.097,.666),(-.103,.217)]
  def punto(p,u):return f.pt(x+u,*p)
  R=.036
  for i,(p,q)in enumerate(pairwise(ring+ring[:1])):
   normal_c=(np.array(p)+q)*.5-[ -.172,.453]
   f.m.face([punto(p,-R),punto(p,R),punto(q,R),punto(q,-R)],'molduraK' if i!=8 else 'colaK',normal_c[0]*f.v+normal_c[1]*UP)
  for s in (-1,1):
   for j0 in [(0,1,2,8),(2,3,7,8),(3,4,6,7),(4,5,6)]:
    f.m.face([punto(ring[a],R*s)for a in j0],'huesoK',s*f.u)
  if j%3!=1:
   f.box(x-.012,x+.012,-.279,-.273,.246,.623,'huesoK')
 arco_tubo(f,[(.66,-.156,.264),(1.304,-.156,.264),(1.304,-.156,3.059)],.024,'aceroK')
 arco_tubo(f,[(.788,-.182,.67),(1.196,-.182,.67),(1.304,-.156,.775)],.021,'aceroK')
 if m.lod==1:
  for z in (.264,.67):
   f.tube((.849,-.173,z),(.946,-.173,z),.044,'cobreK',6)
  f.tube((.991,-.175,.68),(.991,-.175,.765),.017,'cobreK',7)
  f.tube((.991,-.175,.762),(.991,-.175,.79),.062,'burdeosK',10)
  for x in (-.68,.64):f.box(x-.028,x+.028,-.183,.05,.403,.436,'colaK')
def maquina(f):
 m=f.m
 # Escritorio de expedición. La máquina descansa en cuatro topes de goma.
 f.box(-.221,.221,-.173,.169,.004,.037,'grafitoK')
 f.box(-.218,.218,-.046,.155,.037,.13,'verdeK')
 m.prism(f.p([[-.215,-.176,.041],[.215,-.176,.041],[.215,-.028,.105],[-.215,-.028,.105]]),-UP*.026,'hierroK')
 for s in (-1,1):
  x=.212*s
  f.box(x-.012,x+.012,-.163,.126,.026,.067,'verdeK')
  f.box(x-.014,x+.014,-.051,.109,.066,.139,'verdeK')
 f.tube((-.223,.094,.142),(.223,.094,.142),.033,'grafitoK',12 if m.lod==1 else 6)
 f.box(-.193,.009,-.007,.056,.117,.144,'verdeK')
 f.box(-.19,.179,.121,.133,.107,.194,'aceroK')
 if m.lod==1:
  for i in range(3):
   for j in range(10-i%2):
    u=-.163+.036*j+(i%2)*.018
    y=-.124+.035*i;z=.066+.015*i
    f.box(u-.013,u+.013,y-.011,y+.011,z-.008,z+.012,'grafitoK' if (i+j)%5 else 'colaK')
    # Esmalte, con una tecla perdida.
    if (i,j)!=(0,7):
     m.face(f.p([[u+x,y+t,z+.013]for x,t in ((-.011,-.01),(.011,-.01),(.011,.01),(-.011,.01))]),'huesoK',UP)
  f.box(-.095,.095,-.168,-.144,.046,.057,'grafitoK')
  for s in (-1,1):
   f.tube((s*.219,.094,.142),(s*.261,.094,.142),.011,'aceroK',7,close=False)
   f.tube((s*.243,.094,.142),(s*.266,.094,.142),.031,'grafitoK',10)
   f.tube((s*.177,.041,.134),(s*.177,.043,.19),.006,'aceroK',6)
   for y in (.109,-.146):f.box(s*.181-.016,s*.181+.016,y-.016,y+.016,0,.008,'grafitoK')
  f.tube((-.174,.043,.18),(.175,.043,.18),.006,'aceroK',6,close=False)
  viga(f,(-.22,.092,.146),(-.259,-.087,.162),.012,.013,'aceroK')
  f.box(-.274,-.243,-.094,-.074,.146,.181,'colaK')
  for i in range(8):
   x=.027+i*.02
   f.box(x,x+.006,.009,.05,.129,.135,'grafitoK')
 else:
  for i in range(3):
   y=-.123+.034*i;z=.067+.015*i
   f.box(-.186,.161,y-.011,y+.011,z-.008,z+.009,'colaK')
 # Hoja de porte con curvatura en el rodillo y punta doblada.
 pasos=[(0.,.064,.135),(.18,.07,.198),(.69,.111,.279),(1.,.139,.334)]
 r=rect('hoja')
 for (i,y,z),(j,Y,H)in pairwise(pasos):
  p=f.p([[-.098,y,z],[.115,y,z],[.115,Y,H],[-.098,Y,H+.004*j]])
  uv=[r[0]+(r[3]-r[0])*i,r[1]+(r[2]-r[1])*i,r[1]+(r[2]-r[1])*j,r[0]+(r[3]-r[0])*j]
  m.face(p,'hoja',-f.v,uv)
  m.face(p,'huesoK',f.v)
def lampara(p):
 n=18 if p.m.lod==1 else 9
 p.tube((0,0,.0),(0,0,.014),.125,'verdeK',n,.128,False)
 p.tube((0,0,.014),(0,0,.037),.128,'verdeK',n,.058,False)
 p.tube((0,0,.034),(0,0,.074),.049,'cobreK',n,.031)
 pts=[(.163-.163*cos(t),0.,.237+.174*sin(t)) for t in np.linspace(0,1.975,8 if n>15 else 4)]
 arco_tubo(p,[(0.,0.,.04),*pts],.013,'colaK',7)
 c=np.array(pts[-1]);a=np.array([.493,0.,-.87])
 for z,Z0,r,s,t in [(-.019,.044,.035,.041,'cobreK'),(.04,.053,.058,.068,'verdeK'),(.053,.151,.068,.134,'verdeK'),(.151,.167,.134,.135,'verdeK'),(.167,.172,.135,.13,'aceroK'),(.172,.159,.13,.129,'molduraK'),(.159,.06,.129,.046,'huesoK')]:
  p.tube(c+z*a,c+Z0*a,r,t,n,s,False)
 p.tube(c+.058*a,c+.123*a,.022,'huesoK',8,.043)
 p.tube(c+.123*a,c+.164*a,.043,'molduraK',8,.019)
 if n>15:
  p.tube((-.077,0,.024),(-.077,0,.04),.014,'grafitoK',8)
  arco_tubo(p,[(-.089,.041,.014),(-.092,.13,.005),(-.08,.214,.007),(.066,.237,.005),(.276,.189,.006),(.352,.218,.005)],.0046,'grafitoK',5)
def mobiliario(p):
 maquina(p.sub(.406,-.043,.809,-.196))
 lampara(p.sub(-.731,.14,.808,-.193))
 if p.m.lod==1:
  for i in range(3):
   h=.133+.179*i;y=-.352-(.117 if i==1 else 0.)
   p.box(-.778,-.31,y,-.326,h-.084,h+.084,'maderaK')
   p.box(-.588,-.507,y-.018,y,h+.011,h+.049,'aceroK')
   p.box(-.62,-.48,y-.034,y-.014,h-.041,h-.021,'cobreK')
   for x in (-.609,-.492):p.box(x-.007,x+.007,y-.03,y+.003,h-.041,h-.021,'colaK')
  p.box(-.925,.925,-.404,-.393,.772,.802,'colaK')
  sombra(p,.404,-.047,.809,.61,.526,-.20)
  sombra(p,-.758,.141,.809,.39,.39)
