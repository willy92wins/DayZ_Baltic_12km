"""Equipo ferroviario de acarreo, palés, cable y pescante. Pasillo central libre."""
from enseres_k import *
def palet(f,w=1.285,d=.927,cerrar=True):
 m=f.m
 if m.lod>=2:f.box(-w/2,w/2,-d/2,d/2,0,.151,'maderaK');return
 if cerrar:f.box(-w/2,w/2,-d/2,d/2,0,.151,None,'wood')
 if m.lod==1:
  for x in [-w*.428,0,w*.428]:
   for y in [-d*.416,0,d*.416]:f.box(x-.069,x+.069,y-.068,y+.068,.019,.115,'colaK')
   f.box(x-.081,x+.081,-d/2,d/2,.002,.023,'maderaK')
 for j in np.linspace(-.426,.426,6):
  f.box(-w/2,w/2,j*d-d*.068,j*d+d*.068,.114,.151,'maderaK')
from torno_k import reel as bobina,tambor as barril
def carretilla(f):
 m=f.m
 f.box(-.956,.956,-.48,.48,.312,.384,'verdeK',None,True)
 f.box(-.951,.941,-.48,.48,.0,.396,None,'iron')
 for x in (-.81,.81):
  for y in (-.396,.396):
   f.tube((x,y-.068,.164),(x,y+.068,.164),.164,'grafitoK',18 if m.lod==1 else 10)
   if m.lod==1:f.tube((x,y-.079,.164),(x,y+.079,.164),.096,'aceroK',12)
 if m.lod<=2:
  for y in np.linspace(-.403,.403,6):f.box(-.937,.932,y-.065,y+.065,.384,.422,'maderaK')
  for s in (-1,1):
   arco_tubo(f,[(.873,s*.415,.341),(.976,s*.415,1.071),(.956,s*.354,1.125),(.956,0.,1.125)],.031,'verdeK')
   viga(f,(.698,s*.411,.39),(.936,s*.411,.872),.04,.037,'aceroK')
  f.box(.826,.966,-.42,.42,.414,1.109,None,'guard')
  tablones(f.sub(-.372,-.095,.424,-.032),.879,.593,.501)
  placa(f,-.674,-.50,.35,.474,.075,'peligro','grafitoK',.034)
 sombra(f,0,0,.004,2.38,1.42)
def gancho(f):
 m=f.m
 if m.lod>3:return
 # Viga de rodadura, abrazaderas del carro, tambor y aparejo sin invadir el gálibo a pie.
 f.box(-11.75,11.75,-.035,.035,3.876,4.202,'aceroK','iron',True)
 for z in (3.848,4.165):f.box(-11.75,11.75,-.149,.149,z,z+.044,'hierroK')
 for x in [-11.49,-7.2,-2.4,2.4,7.2,11.49]:
  f.box(x-.145,x+.145,-.191,.191,4.192,4.271,'cobreK')
 a=f.sub(4.305)
 for s in (-1,1):
  a.box(-.32,.32,.151*s-.026,.151*s+.026,3.666,4.007,'senialK')
  for x in (-.183,.183):a.tube((x,s*.068,3.981),(x,s*.197,3.981),.095,'grafitoK',9)
 a.tube((-.391,0,3.574),(.37,0,3.574),.178,'cobreK',10)
 a.box(-.26,.236,-.141,.135,3.475,3.883,None,'iron',True)
 a.box(.118,.418,-.211,.209,3.374,3.742,'senialK')
 if m.lod<=2:
  for x in np.arange(-.356,.083,.061):
   a.tube((x,0,3.574),(x+.028,0,3.574),.186,'grafitoK',9,close=False)
  for s in (-1,1):linea(a,-.148,s*.118,3.512,-.148,s*.094,2.877,.015,'aceroK')
  a.tube((-.206,0,2.852),(-.08,0,2.852),.129,'senialK',16 if m.lod<3 else 8)
  arco_tubo(a,[(-.148,0,2.825),(-.148,0,2.699),(-.214,0,2.638),(-.254,0,2.572),(-.238,0,2.506),(-.164,0,2.467),(-.082,0,2.492),(-.041,0,2.564)],.03,'hierroK')
  if m.lod==1:
   for a0,b in pairwise([-11.67,-7.20,-2.4,2.4,4.58]):
    pp=[(a0+(b-a0)*j/8,.165,4.118-.297*sin(j*pi/8))for j in range(9)]
    arco_tubo(f,pp,.021,'grafitoK',5)
