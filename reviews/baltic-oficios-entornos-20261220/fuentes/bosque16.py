from obradores16 import *
def humedal(m):
 i=m.lod
 # Abrigo de observación de tablas, rebajado delante de la libreta.
 f=arranque(m,'Pantalla de observación de aves',-1.955,1.467,14.)
 for x in (-1.634,-.193,1.531):
  y=nivel(f,x,0)
  f.box(x-.078,x+.078,-.069,.07,y-.296,1.918-.043*x,'colaK','wood',True)
  if i<3:
   f.box(x-.085,x+.085,-.073,.081,1.799-.043*x,1.897-.043*x,'maderaK')
 for j in range(6):
  h=.132+j*.196
  f.box(-1.78+j*.018,1.716-.023*(j%3),-.128,-.073,h,h+.171,'maderaK'if j not in (0,4)else 'colaK',None,True)
  if i==1:
   for x in (-1.634,-.193,1.531):perno(f,x,-.13,h+.068,.011)
 f.box(-1.718,1.682,-.127,.059,.085,1.295,None,'wood')
 f.beam((-1.781,-.104,1.814),(1.72,-.104,1.678),.068,.252,'maderaK',phys='wood',shade=True)
 f.box(-1.748,1.672,-.339,-.024,1.28,1.348,'colaK','wood',True)
 if i<3:
  for x in (-1.485,1.423):f.beam((x,-.124,1.037),(x,-.308,1.263),.049,.066,'colaK')
  f.panel(-1.536,-.416,.116,.646,-.131,'humedad')
  if i==1:
   # Dos marcas desteñidas de la ruta del humedal.
   for j,t in enumerate(['huesoK','verdeK','huesoK']):f.box(-1.68,-1.401,-.145,-.12,1.732+.054*j,1.783+.054*j,t)
 f=arranque(m,'Hito del lado seco',3.092,-.46,-18.)
 h=.913
 f.box(-.074,.074,-.061,.063,-.261,h,'maderaK','wood',True)
 f.box(-.081,.081,-.066,.068,.603,.812,'huesoK')
 if i<4:f.box(-.083,.084,-.072,.073,.665,.746,'verdeK')
 if i<=2:
  f.tube((0,0,.91),(0,0,.927),.043,'hierroK',7)
 tarima(m,.257,-1.176,1.739,.817,5.,'colaK',5,.021)
 grava(m,[(-1.557,.401,.38,3),(3.11,-.29,.21,3)],'muelleK')
def resinero(m):
 i=m.lod
 # Portacántaras. Ligero para poder desmontarlo y cargarlo en una carreta.
 f=arranque(m,'Caballete de recogida',1.936,1.052,-19.)
 for x in (-.876,.876):
  for s in (-1,1):
   f.beam((x,s*.495,nivel(f,x,s*.495)-.119),(x,-s*.134,1.503),.082,.081,'maderaK',phys='wood',shade=True)
  f.box(x-.048,x+.048,-.405,.402,.277,.361,'colaK',None,True)
 f.box(-1.148,1.124,-.07,.072,1.339,1.456,'colaK','wood',True)
 f.box(-1.13,1.139,-.394,.371,.36,.418,'maderaK','wood',True)
 if i<4:
  for x in (-.633,.019,.507):
   f.tube((x,-.054,1.411),(x,-.1,1.24),.018,'hierroK',6)
  for j,(x,z)in enumerate([(-.503,-.133),(.068,-.082),(.521,.099)]):
   n=14 if i==1 else 8
   f.tube((x,z,.414),(x,z,.759),.11,'aceroK'if j!=1 else 'cobreK',n,.163)
   f.tube((x,z,.746),(x,z,.775),.174,'hierroK',n)
   if i<=2:
    f.tube((x,z,.773),(x,z,.776),.152,'colaK',n)
    for k in range(7):
     a,b=k*pi/7,(k+1)*pi/7
     f.tube((x+.164*cos(a),z,.73+.194*sin(a)),(x+.164*cos(b),z,.73+.194*sin(b)),.009,'hierroK',5,close=False)
 if i<3:
  for x in (-.876,.876):
   for j in range(4):f.tube((x,0,1.346+j*.021),(x,0,1.367+j*.021),.126,'lonaK',8,close=False)
  f.beam((-.924,.312,.413),(-.184,.312,1.364),.049,.054,'colaK')
  f.box(-.773,.732,.337,.378,.428,.534,'maderaK')
 f=arranque(m,'Trozas de pino separadas de la veta',-3.579,.561,74.)
 for x in (-.731,.731):
  f.box(x-.097,x+.085,-.681,.63,-.161,.095,'colaK','wood',True)
 for j,(z,t,r)in enumerate([(-.37,.271,.181),(.001,.297,.202),(.391,.277,.183),(-.188,.574,.158),(.213,.619,.214)]):
  a=-1.118+.064*sin(j);b=1.04+.137*cos(j)
  f.tube((a,z,t),(b,z,t),r,'colaK',max(6,14//i))
  if i<=2:
   for x in (a,b):
    f.tube((x-.004,z,t),(x+.004,z,t),.86*r,'maderaK',max(6,14//i))
    if i==1:
     f.tube((x-.007,z+.017,t+.005),(x+.007,z+.017,t+.005),.29*r,'lonaK',7)
 f.box(-1.014,1.056,-.486,.493,.05,.611,None,'wood',True)
 f.beam((-.961,.415,.317),(-.361,.496,.887),.096,.091,'colaK')
 grava(m,[(-3.52,-.869,.344,5),(1.624,-.068,.293,4)],'muelleK')
def saba(m):
 i=m.lod
 # La colada se concentra en el rellano alto, a un lado de la vista del río.
 postes=[[-1.661,1.698],[.219,2.447],[2.991,3.713]]
 puntos=[]
 for j,(x,z)in enumerate(postes):
  f=arranque(m,'Horquillas de colada',x,z,25.)
  h=(1.847,2.019,1.924)[j]
  f.box(-.052,.052,-.057,.057,-.322,h-.186,'colaK','wood',True)
  for s in (-1,1):f.beam((0,0,h-.291),(.026*s,.144*s,h+.07),.054,.058,'maderaK')
  if i<3:f.tube((0,0,h-.306),(0,0,h-.144),.084,'lonaK',8)
  puntos.append(f.pt(0,0,h-.093))
 f=m.en('Tendedero y ropa olvidada')
 for j,(p,q)in enumerate(pairwise(puntos)):
  linea=cuerda(f,p,q,.118+.053*j,.009,'colaK',12)
  if i<=3:
   for a,b,caida,tex in ([ (.191,.577,.717,'lonaK') ] if j==0 else [(.213,.36,.417,'puertaK'),(.664,.771,.287,'maderaK')]):
    # Cada pliegue sigue la flecha real del cordel.
    n=13 if i==1 else 6
    sup=np.stack([linea(t)for t in np.linspace(a,b,n+1)])
    normal=np.array([.418,-.908,0.])
    for lado in (-1,1):
     bajo=sup.copy();bajo[:,2]-=caida*(.91 if lado>0 else 1.)
     t=np.linspace(0,1,n+1)
     bajo+=np.outer(.122+.038*np.sin(t*23+1.01)+.02*lado,normal)
     bajo[:,2]+=.018*np.sin(t*14.37)
     for k in range(n):
      for tri in [[sup[k],sup[k+1],bajo[k]],[sup[k+1],bajo[k+1],bajo[k]]]:m.face(tri,tex,normal*lado)
    if i==1:
     for e in (.08,.92):
      v=linea(a+(b-a)*e)
      f.beam(v+[.011,.012,.057],v+[-.005,-.012,-.052],.018,.021,'maderaK')
 # El borde del agua conserva su cota y se rodea a pie por la izquierda.
 amarras(m,2.473,-5.066,54.,2.072,.685,'maderaK',True,2)
 tarima(m,-.009,-1.191,1.752,.927,4.,'colaK',7,.026)
 for x,z,w,h in [(-2.154,.151,.371,.151),(-2.53,.61,.282,.122),(1.99,-5.626,.39,.189),(2.65,-4.922,.304,.154)]:
  piedra(m,x,z,w,w*.69,h,z*18.,'muelleK')
 grava(m,[(-1.991,.267,.377,5),(2.687,-5.71,.411,6),(-1.49,-4.45,.49,4)],'muelleK')
