from pasos16 import *
def amarras(m,x,z,g,long,h=.761,tono='colaK',baranda=False,n=3):
 f=arranque(m,'Estacas de defensa',x,z,g);i=m.lod
 puntos=[]
 for j,a in enumerate(np.linspace(-long/2,long/2,n)):
  b=.083*sin(j*4.11)
  y=nivel(f,a,b);alt=y+h-.075*sin(1.619*j)
  f.box(a-.066,a+.066,b-.064,b+.064,y-.383,alt,tono,'wood',True)
  if i<=2:
   f.box(a-.067,a+.068,b-.066,b+.067,alt-.18,alt-.105,'huesoK')
   f.box(a-.071,a+.071,b-.07,b+.069,alt-.294,alt-.232,'cobreK')
   if i==1:
    f.box(a-.059,a+.051,b-.057,b+.054,alt-.03,alt+.009,'maderaK')
    perno(f,a,b-.07,alt-.263,.017)
  puntos.append((a,b-.053,alt-.221))
 for j,(a,b)in enumerate(pairwise(puntos)):
  if baranda:
   f.beam(a,b,.086,.129,'maderaK',phys='wood',shade=True)
   if i==1:
    f.beam((a[0],a[1]-.042,a[2]-.021),(b[0],b[1]-.042,b[2]-.021),.012,.045,'colaK')
  elif i<=3:cuerda(f,a,b,.194+.061*j,.024,'lonaK',11)
def temporal(m):
 i=m.lod
 # Solo un tramo de defensa a cada lado. El centro queda abierto a la bajada.
 amarras(m,2.911,-3.855,4.7,4.062,.799,'colaK',False,3)
 amarras(m,-5.398,-3.22,-16.,2.652,.705,'maderaK',True,2)
 f=arranque(m,'Tambor manual del semáforo',-3.548,.351,-15.)
 f.box(-.611,.584,-.347,.337,-.212,.106,'muelleK','concrete',True)
 for x in (-.394,.398):
  f.box(x-.04,x+.041,-.183,.178,.105,.747,'verdeK','iron',True)
  if i<3:
   f.box(x-.107,x+.101,-.247,.247,.097,.141,'hierroK')
   for a in (-.12,.12):perno(f,x+a*.023,-.179,.522+a,.023)
 f.tube((-.551,0,.526),(.599,0,.526),.056,'hierroK',10 if i==1 else 6)
 f.box(-.366,.362,-.217,.214,.286,.759,None,'iron')
 n=[18,13,9,6][i-1]
 f.tube((-.282,0,.526),(.281,0,.526),.198,'colaK',n)
 for s in (-1,1):
  f.tube((s*.291,0,.526),(s*.342,0,.526),.319,'cobreK',n)
  if i<3:f.tube((s*.34,0,.526),(s*.356,0,.526),.087,'aceroK',n)
 if i<3:
  for j in range(13 if i==1 else 6):
   d=.542/(13 if i==1 else 6)
   f.tube((-.274+d*j,0,.526),(-.274+d*(j+.962),0,.526),.212+.021*cos(j*.46),'lonaK',12,close=False)
  f.beam((.572,0,.526),(.572,-.209,.713),.036,.042,'aceroK')
  f.tube((.561,-.209,.713),(.748,-.209,.713),.033,'maderaK',7)
 tarima(m,-1.911,-1.384,1.15,.838,29.,'colaK',6)
 for x,z,w,h in [(4.75,-3.47,.43,.22),(4.13,-3.23,.25,.13),(-4.81,-2.61,.49,.25),(-4.35,-2.92,.17,.1)]:
  piedra(m,x,z,w,w*.73,h,x*42.,'muelleK')
 grava(m,[(-5.28,-2.78,.52,6),(4.41,-3.24,.44,6),(-3.92,-.19,.21,4)])
def playa(m):
 i=m.lod
 # Dos salidas, dos esteras cortas y una bifurcación que se pierde antes de la pleamar.
 for x in (-1.71,1.712):tarima(m,x,-2.071,.894,1.091,-4.*x,'maderaK',7,.026)
 tarima(m,-.241,-4.186,1.25,1.962,-7.,'colaK',13,.026)
 if i<=2:tarima(m,-.703,-5.847,1.21,1.312,-23.,'maderaK',8,.023)
 banco(m,'Banco para calzarse',3.56,.082,81.,1.92,'puertaK',True)
 amarras(m,-5.58,-2.42,-27.,2.641,.604,'colaK',False,2)
 f=arranque(m,'Toallero exterior de temporada',3.855,1.916,-13.)
 for x in (-.88,.88):
  f.box(x-.053,x+.053,-.064,.064,-.238,1.738,'puertaK','wood',True)
  if i<=2:f.box(x-.061,x+.061,-.074,.074,1.691,1.812,'molduraK')
 f.box(-1.06,1.059,-.079,.054,1.322,1.534,'maderaK','wood',True)
 if i<3:
  for x in (-.72,-.394,.247,.57):
   f.tube((x,-.074,1.412),(x,-.172,1.433),.023,'cobreK',6)
   f.tube((x,-.172,1.421),(x,-.197,1.506),.022,'cobreK',6)
  # Una tira de lona rasgada aún cuelga del extremo.
  for x0,x1,y in [(.426,.539,.798),(.537,.678,.884)]:
   f.beam(((x0+x1)/2,-.164,1.464),((x0+x1)/2,-.191,y),x1-x0,.016,'lonaK',up=np.array([0.,1.,0.]))
  if i==1:cuerda(f,(.326,-.194,.786),(.512,-.183,1.107),.05,.006,'lonaK',5)
 grava(m,[(-2.55,-1.22,.33,6),(3.55,-1.29,.29,5),(1.58,-5.76,.49,4)])
def tosno(m):
 i=m.lod;f=arranque(m,'Muelle postal de carretera',.311,1.663,-5.)
 # Queda abierta la huella de la carretilla. Las tornapuntas no invaden el hueco de paso lateral.
 for j,x in enumerate((-1.833,1.825)):
  for z in (-.799,.567):
   y=nivel(f,x,z)
   f.box(x-.158,x+.158,z-.149,z+.149,y-.23,y+.134,'sillarK','concrete',True)
   f.box(x-.067,x+.067,z-.071,z+.071,y+.123,2.648-.157*z,'colaK','wood',True)
   if i<3:
    f.box(x-.075,x+.075,z-.078,z+.078,y+.147,y+.413,'verdeK')
    f.box(x-.071,x+.071,z-.075,z+.075,y+.401,y+.462,'huesoK')
    perno(f,x,z-.069,2.404,.023)
  f.beam((x,-1.831,2.852),(x,.871,2.428),.131,.172,'maderaK',shade=True)
  f.beam((x,-.811,2.062),(x,-1.549,2.773),.084,.11,'colaK',shade=True)
 f.box(-1.81,1.817,.538,.651,.121,2.361,'puertaK','wood',True)
 f.box(-1.941,1.941,-.861,-.749,2.496,2.696,'maderaK','wood',True)
 f.beam((0,-1.931,2.968),(0,.957,2.515),4.278,.071,'zincK',phys='metalplate',shade=True)
 f.box(-2.127,2.116,-1.948,-1.883,2.866,3.012,'verdeK',None,True)
 f.box(-1.719,1.692,.051,.591,.862,.952,'maderaK','wood',True)
 if i<4:
  for h in (.172,2.181):f.box(-1.825,1.84,.464,.551,h,h+.108,'colaK',None,True)
  for x in (-1.38,.053,1.381):
   f.box(x-.047,x+.047,.058,.151,-.122,.876,'colaK','wood',True)
  for x in np.linspace(-2.026,2.026,8):f.beam((x,-1.925,3.008),(x,.956,2.554),.027,.023,'aceroK')
  f.box(-.921,.723,.357,.516,1.243,1.889,'colaK',None,True)
  if i<3:
   for x in np.linspace(-.868,.67,7):f.box(x-.018,x+.018,.196,.358,1.241,1.884,'maderaK')
   for h in (1.245,1.465,1.671,1.872):f.box(-.904,.704,.19,.367,h,h+.026,'maderaK')
   cartel(f,1.277,.46,1.592,.405,.599,'hoja','colaK')
   caja(f,-1.183,.29,.954,.687,.37,.295,'maderaK')
   f.box(-.24,.093,.173,.428,.954,1.056,'lonaK')
   if i==1:
    f.panel(-1.684,-.771,.199,.837,.532,'salitre')
    for x,h in [(-.693,1.33),(-.463,1.331),(.379,1.719),(-.009,1.503)]:
     f.box(x-.081,x+.082,.178,.327,h,h+.053,'huesoK')
    for x in (-1.94,-1.73):f.beam((x,-1.935,2.973),(x,-1.935,2.902),.018,.083,'aceroK')
 vallado(m,-3.627,2.611,-13.,3.943,'Cierre del patio de reparto',1.09,(2,6),'maderaK',2)
 tarima(m,.123,-.922,1.596,.84,-4.,'colaK',5,.023)
 grava(m,[(-1.679,.041,.37,4),(2.315,1.287,.346,5)])
