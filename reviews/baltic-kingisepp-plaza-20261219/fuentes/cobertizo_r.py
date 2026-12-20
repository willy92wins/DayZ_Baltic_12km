"""Resguardo de bultos del contramuelle. No ocupa la escalera ni la zona de giro."""
from oficios_r import *
from estiba_k import carretilla
from torno_k import tambor,reel
def tinglado(m):
 f=punto(m,'Voladizo de mercancías · pies',7.419,7.19,180)
 # Cada dado se apoya en el suelo de la plataforma, con el acero retirado de la humedad.
 for x in [-2.594,.341,2.594]:
  for y in [-.88,.907]:
   z=calce(f,x,y,.152)
   h=2.479+.167*y
   f.box(x-.191,x+.191,y-.198,y+.198,z,.255,'sillarK',None,True)
   f.box(x-.083,x+.083,y-.089,y+.089,.25,h,'verdeK',None,True)
   f.box(x-.099,x+.099,y-.103,y+.103,z,h,None,'iron')
   if m.lod<=2:
    f.box(x-.146,x+.146,y-.146,y+.146,.255,.292,'cobreK')
    f.box(x-.059,x+.059,y-.11,y+.11,h-.23,h-.196,'aceroK')
    j=-1. if x>1 else 1.
    f.beam((x,y,h-.589),(x+j*.648,y,h-.022),.098,.089,'maderaK')
    if x==.341:f.beam((x,y,h-.589),(x-.648,y,h-.022),.098,.089,'maderaK')
    f.beam((x,y,h-.518),(x,y*.42,h-.109-.167*y*.58),.075,.079,'maderaK')
  if m.lod<=2:
   # Relleno de la crujía, sin largos planos opacos a la vista.
   if abs(x)>2.:
    for i in range(3):f.box(x-.039,x+.034,-.808,.82,.39+i*.211,.579+i*.211,'maderaK')
    f.box(x-.025,x+.025,-.811,.822,.33,1.,None,'wood')
  viga_techo(f,x)
 for y in [-.88,.907]:
  z=2.47+.167*y
  f.box(-2.861,2.861,y-.077,y+.077,z-.118,z+.056,'colaK',None,True)
 def alero(x1,x2,esp=.054):
  return f.p([[x1,-1.207,2.634-.167*1.207],[x2,-1.207,2.634-.167*1.207],[x2,1.193,2.634+.167*1.193],[x1,1.193,2.634+.167*1.193]])
 m.prism(alero(-2.916,2.916),UP*.062,'zincK','metalplate',True)
 if m.lod<=2:
  for x in np.linspace(-2.89,2.89,8):
   f.beam((x,-1.196,2.505),(x,1.224,2.908),.058,.031,'aceroK',ends=False)
  for t in [-1,1]:
   x=t*2.9
   f.beam((x,-1.209,2.417),(x,1.208,2.82),.068,.16,'verdeK')
  f.box(-2.916,2.916,-1.237,-1.173,2.354,2.499,'verdeK')
  # Dos soportes, placa del máximo de carga. El canal cae hacia el lado de la farola.
  for x in [.937,1.68]:f.box(x-.026,x+.026,-1.192,-1.162,2.09,2.405,'cobreK')
  hierro(f.sub(1.307,-1.222,.0),0,2.21,1.149,.337,'limite','hierroK')
  canal(f)
 # Franja bajo el tejadillo entre los postes, al fondo se ve la fábrica del muelle.
 f=m.en('Útiles de reparto',*f.o,180.)
 if m.lod<=3:
  palet(f.sub(-1.551,-.014,.012),1.346,1.052,False)
  f.box(-2.244,-.882,-.523,.503,calce(f,-1.55,-.014),.164,None,'wood')
  tablones(f.sub(-1.738,-.077,.163,.048),.825,.792,.932)
  tablones(f.sub(-1.067,-.173,.163,-.129),.465,.487,.616,'etiqueta')
  if m.lod<3:
   caja(f.sub(-1.754,-.107,1.095,-.06),.702,.421,.317,True,True)
   papel(f,-1.107,-.216,.788,.193,.242,14)
  tambor(f.sub(-.275,-.414,calce(f,-.275,-.414,.009)),'burdeosK')
  # Carrete retirado del servicio, topes de madera y un par de lazos de metal de recambio.
  g=f.sub(1.429,.019,calce(f,1.429,.019,.016),-.081)
  reel(g,.673,False)
  if m.lod==2:
   for s in (-1.,1.):g.box(s*.409-.091,s*.409+.091,-.598,.592,.002,.112,'colaK')
def viga_techo(f,x):
 f.beam((x,-1.196,2.354),(x,1.175,2.75),.136,.174,'maderaK',shade=True)
def canal(f):
 m=f.m
 if m.lod!=1:return
 f.tube((-2.954,-1.29,2.387),(2.941,-1.29,2.445),.058,'cobreK',9)
 for a in np.linspace(-2.73,2.705,6):
  h=2.381+(a+2.954)*.01
  f.box(a-.026,a+.026,-1.309,-1.161,h-.066,h-.018,'aceroK')
 # Doble codo al bajar por el pilar de la esquina.
 a=[(-2.693,-1.284,2.408),(-2.693,-1.284,2.222),(-2.698,-1.023,1.997),(-2.698,-1.023,.261),(-2.7,-1.211,.148)]
 for i,(p,q)in enumerate(pairwise(a)):f.tube(p,q,.049,'cobreK',9,close=False)
 for z in [.525,1.839]:
  f.box(-2.747,-2.61,-1.083,-.944,z,z+.034,'hierroK')
 rejilla(f.sub(-2.67,-1.267,calce(f,-2.67,-1.267,-.003)),.675,.294)
def traviesas(f,num=3):
 m=f.m
 if m.lod==4:return
 # Traviesas de madera recuperadas en paquetes con flejes de hierro sin pintar.
 for x in [-1.,1.]:f.box(x-.084,x+.084,-.56,.56,calce(f,x,0,.129),.113,'colaK')
 if m.lod<3:
  for i in range(num):
   for j in range(4):
    x=.104*sin(23*i+12*j);y=(j-1.5)*.274;z=.113+.181*i
    g=f.sub(x,y,z,.009*math.cos(3*i+6*j))
    g.box(-1.36,1.36,-.122,.12,0,.18,'colaK'if (i+j)%3!=1 else 'maderaK')
    if m.lod==1 and i==num-1:
     for e in [-.811,.812]:
      g.box(e-.134,e+.135,-.108,.104,.18,.194,'cobreK')
      for a in (-1.,1.):
       g.box(e-.037,e+.036,a*.071-.016,a*.071+.016,.194,.23,'aceroK')
  for x in [-.592,.592]:f.box(x-.025,x+.025,-.554,.551,.097,.127+.181*num,'aceroK')
 else:f.box(-1.4,1.412,-.542,.541,.102,.107+.181*num,'colaK')
 f.box(-1.382,1.355,-.514,.515,-.03,.117+.181*num,None,'wood',True)
