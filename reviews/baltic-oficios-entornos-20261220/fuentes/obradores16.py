from litoral16 import *
def juegos(m):
 i=m.lod;f=arranque(m,'Columpios del parque',-.94,6.48,-9.)
 for s in (-1,1):
  x=1.886*s
  for k in (-1,1):
   a=x+.164*s;z=1.161*k;y=nivel(f,a,z)
   f.box(a-.171,a+.171,z-.171,z+.171,y-.233,y+.108,'sillarK','concrete',True)
   f.beam((a,z,y+.048),(x,.016*k,2.77),.082,.088,'verdeK',phys='iron',shade=True)
   if i<3:
    f.tube((a,z,y+.088),(x,.016*k,2.78),.063,'verdeK',9)
    f.tube((a,z,y+.088),(a-.038*s,z*.724,.804),.067,'burdeosK',9)
    f.tube((a-.038*s,z*.724,.804),(a-.043*s,z*.696,.861),.069,'huesoK',9)
  f.beam((x+.08*s,-.682,1.203),(x+.08*s,.68,1.203),.064,.075,'aceroK',phys='iron',shade=True)
  f.beam((x+.038*s,0,2.229),(x-.542*s,0,2.782),.048,.053,'verdeK')
 f.box(-2.082,2.084,-.044,.044,2.705,2.824,'burdeosK','iron',True)
 if i<3:f.tube((-2.102,0,2.764),(2.103,0,2.764),.079,'burdeosK',10)
 for j,x in enumerate((-.882,.891)):
  for k in (-1,1):
   a=x+.332*k
   f.box(a-.057,a+.057,-.098,.097,2.623,2.855,'senialK',None,True)
   if i==4:continue
   b=x+.287*k
   c=.489 if j==1 else (1.72 if k==1 else 2.419)
   f.tube((a,0,2.67),(b,.104*k if not j else 0,c),.014,'hierroK',5)
   if i==1:
    for u in np.linspace(.035,.97,12 if j else 4):
     pos=np.array([a,0,2.67])*(1-u)+np.array([b,.104*k if not j else 0,c])*u
     f.tube(pos,pos+[0.,0.,.044],.019,'aceroK',4,close=False)
  if j==1:
   f.box(x-.332,x+.332,-.128,.128,.462,.527,'puertaK','wood',True)
   if i<3:
    for k in (-1,1):f.box(x-.32,x+.318,.123*k-.008,.123*k+.008,.459,.523,'senialK')
 banco(m,'Banco de los acompañantes',-4.266,.333,82.,2.15,'puertaK',True)
 f=arranque(m,'Arenero de la plaza',6.494,1.48,-14.)
 # Arenero con un extremo reparado y un hueco libre de acceso.
 for s in (-1,1):
  f.box(-1.175,1.175,s*.991-.066,s*.991+.066,-.153,.203,'puertaK'if s>0 else 'maderaK','wood',True)
  f.box(s*1.096-.073,s*1.096+.073,-.914,.91,-.153,.199,'puertaK','wood',True)
  f.box(-1.207,-.458,.957*s-.133,.957*s+.133,.203,.255,'burdeosK',None,True)
 f.box(-1.017,1.017,-.919,.919,-.16,.072,'sillarK')
 if i<=2:
  for j in range(3):
   f.box(.654+j*.134,.778+j*.134,.201,1.02,.198,.238,'maderaK',None,True)
  f.tube((-.33,.143,.071),(-.33,.143,.292),.113,'verdeK',11,.081)
  f.tube((-.33,.143,.074),(-.33,.143,.091),.119,'huesoK',12)
  if i==1:
   f.beam((.132,-.536,.082),(.454,-.298,.091),.025,.024,'burdeosK')
   f.box(.328,.514,-.303,-.173,.077,.102,'senialK')
 grava(m,[(-3.868,.991,.37,4),(5.212,2.848,.29,5)],'muelleK')
def bobina(f,r=.62,w=.812):
 i=f.m.lod;n=[22,14,9,7][i-1]
 # Bobina tumbada. Las tapas se apoyan de canto y el eje queda vacío.
 h=r-.013
 for s in (-1,1):
  f.tube((w*.5*s,0,h),((w*.5+.089)*s,0,h),r,'maderaK',n)
  f.tube(((w*.5+.087)*s,0,h),((w*.5+.11)*s,0,h),r*.29,'hierroK',n)
  if i<=2:
   f.tube(((w*.5+.103)*s,0,h),((w*.5+.116)*s,0,h),r*.153,'grafitoK',n)
   for a in np.linspace(0,2*pi,7,endpoint=False):
    p=[0,r*.62*sin(a),h+r*.62*cos(a)]
    f.tube(np.add(p,[(w*.5+.087)*s,0,0]),np.add(p,[(w*.5+.106)*s,0,0]),.017,'cobreK',6)
  f.box(-w/2-.136,w/2+.136,s*.314-.072,s*.314+.072,-.046,.117,'colaK','wood',True)
 f.tube((-w*.5,0,h),(w*.5,0,h),r*.713,'grafitoK',n)
 f.box(-w/2-.065,w/2+.065,-r*.706,r*.706,.038,h+r*.712,None,'wood',True)
 if i<=2:
  n1=14 if i==1 else 8
  for j in range(n1):
   x=-w*.5+j*w/n1
   f.tube((x,0,h),(x+.877*w/n1,0,h),r*(.724+.012*cos(j*.734)),'hierroK',n,close=False)
def mina(m):
 i=m.lod
 f=arranque(m,'Bobina de línea de mina',-3.654,.386,36.)
 bobina(f)
 f=arranque(m,'Retenedor de balasto junto al cobertizo',1.171,2.334,6.)
 for j in range(3):
  for k in range(2):
   x=-3.48+k*3.51+.035*j
   f.box(x,x+3.474,-.14+.016*j,.157+.016*j,-.268+.228*j,-.051+.228*j,'colaK'if (j+k)%2 else 'maderaK','wood',True)
 for j in range(5):
  x=-3.263+1.603*j
  f.box(x-.076,x+.081,-.242,-.135,-.361,.496-.039*(j%3),'cobreK','iron',True)
  if i<3:
   f.box(x-.026,x+.021,-.251,-.229,-.348,.485-.039*(j%3),'hierroK')
   for h in (.04,.286):perno(f,x-.04,-.245,h,.018)
 f=arranque(m,'Jaula de baterías y registro',3.399,.783,-17.)
 f.box(-.551,.55,-.318,.312,-.182,.179,'muelleK','concrete',True)
 f.box(-.451,.45,-.28,.281,.151,1.227,'verdeK','metalplate',True)
 f.box(-.504,.497,-.357,.337,1.219,1.289,'hierroK',None,True)
 if i<=3:
  for a in (-.224,.224):
   f.box(a-.208,a+.208,-.311,-.273,.186,1.179,'aceroK',None,True)
   if i<3:
    for j in range(4):f.box(a-.131,a+.131,-.333,-.305,.893+j*.066,.911+j*.066,'hierroK')
    f.box(a-.042,a-.012,-.352,-.297,.539,.694,'cobreK')
   if a<0:cartel(f,a,-.342,.779,.242,.11,'peligro')
  f.tube((.399,0,1.281),(.399,0,1.741),.043,'hierroK',7)
  f.tube((.399,0,1.735),(.399,.618,1.795),.041,'hierroK',7)
  f.tube((.399,.618,1.797),(.399,.618,-.177),.041,'hierroK',7)
 for j,(x,z)in enumerate([(3.06,2.995),(3.75,3.396),(4.14,2.91),(1.54,3.12),(-.19,2.864)]):
  piedra(m,x,z,.635,.48,.42-.062*(j%3),j*27.,'muelleK',True)
 grava(m,[(3.63,3.02,1.01,8),(2.69,2.724,.49,5),(3.859,-.376,.675,6),(-3.761,-.229,.351,4)],'muelleK')
 tarima(m,.181,-.988,2.831,.994,.27,'colaK',6,.021)
