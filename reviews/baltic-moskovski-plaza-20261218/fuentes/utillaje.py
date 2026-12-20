from fundicion import *
def orientacion(m):
 m.group='Indicador de andén'
 x,y,g=TABLA
 f=m.en(TABLA,nivel(x,y))
 l=m.lod
 for i in [-1,1]:
  k=i*.593
  a=f.pt(k,0,0)
  piso=nivel(*a[:2])-a[2]
  f.box(k-.04,k+.04,-.042,.042,piso-.117,1.77,'esmalte','iron',True)
  if l<=2:
   f.box(k-.11,k+.11,-.11,.11,piso-.134,piso+.121,'cantera','concrete')
   f.box(k-.06,k+.06,-.061,.06,piso+.112,piso+.199,'negro')
   f.box(k-.061,k+.061,-.054,.054,1.73,1.79,'herrumbre')
 f.box(-.765,.765,-.049,.049,1.266,1.672,'negro','ironplate',True)
 f.panel(-.736,.736,1.292,1.643,-.053,'ornato',-1,placa('ciudad'))
 f.panel(-.736,.736,1.292,1.643,.053,'ornato',1,placa('embarque',True))
 if l<=2:
  f.box(-.799,.799,-.091,.091,1.668,1.711,'esmalte')
  if l==1:
   for i in [-1,1]:
    u=i*.592
    f.beam((u,0,1.026),(i*.306,0,1.275),.034,.038,'herrumbre')
    for s in [-1,1]:
     f.box(u-.056,u+.056,-.052,.051,.23+(s+1)*.477,.28+(s+1)*.477,'negro')
def correo(m):
 m.group='Buzón de Correos'
 x,y,g=BUZON
 f=m.en(BUZON,nivel(x,y))
 l=m.lod
 f.box(-.245,.245,-.192,.191,-.087,.114,'cantera','concrete',True)
 f.box(-.129,.129,-.111,.111,.089,.709,'azul','iron',True)
 f.box(-.291,.291,-.172,.174,.674,1.429,'azul','ironplate',True)
 f.box(-.311,.311,-.209,.208,1.429,1.496,'negro',None,True)
 f.box(-.295,.295,-.187,.187,1.487,1.514,'azul')
 f.box(-.314,.314,-.187,.187,.648,.693,'negro')
 f.panel(-.213,.213,.987,1.268,-.176,'ornato',-1,placa('correos'))
 f.panel(-.162,.162,.774,.91,-.178,'ornato',-1,placa('placa'))
 f.box(-.219,.219,-.186,-.168,1.308,1.373,'negro')
 if l<=2:
  f.beam((0,-.191,1.408),(0,-.256,1.358),.493,.024,'azul')
  f.box(-.18,.18,-.171,-.166,.711,.973,'azul')
  for j in [-1,1]:
   a=j*.26
   f.box(a-.011,a+.011,-.184,-.17,.728,1.384,'esmalte')
  if l==1:
   for a in [.77,1.11]:
    f.tube((-.251,-.188,a),(-.251,-.188,a+.092),.017,'herrumbre',7)
   f.tube((.204,-.165,.821),(.204,-.195,.821),.035,'herrumbre',10)
   f.box(.199,.209,-.197,-.191,.804,.84,'negro')
   f.box(-.146,.146,-.136,.129,.117,.235,'negro')
def rueda(f,x,y,z,signo):
 l=f.m.lod
 # Eje en Y del carretón, llanta con radios y cubo.
 if l==1:
  f.ribbon(x,z,.177,.212,y-.031,y+.031,'negro',14,0,2*pi,True,-1)
  f.ribbon(x,z,.177,.212,y+.031,y+.031,'negro',14,0,2*pi,False,1)
  for t in np.arange(6)*pi/3:
   f.beam((x,y,z),(x+.189*cos(t),y,z+.189*sin(t)),.022,.026,'esmalte')
  f.tube((x,y-.053,z),(x,y+.053,z),.055,'herrumbre',9)
 else:f.tube((x,y-.045,z),(x,y+.044,z),.21,'negro',9)
 if l==1:
  f.box(x-.126,x+.126,y-.032,y+.032,z-.143,z+.161,None,'iron',True)
def carro(m):
 m.group='Carretón de equipajes'
 l=m.lod
 x,y,g=CARRO
 f=m.en(CARRO,nivel(x,y)-.003)
 for j in (-1,1):
  x=j*.681
  if l<=2:
   for i in (-1,1):
    y=.39*i
    p=f.pt(x,y,0.)
    z=nivel(*p[:2])-p[2]+.209
    rueda(f,x,y,z,i)
    f.box(x-.057,x+.057,y-.05,y+.047,z+.046,.437,'herrumbre')
  else:
   for i in (-1,1):f.box(x-.148,x+.148,i*.39-.053,i*.39+.053,.039,.473,'negro')
  f.beam((x,-.4,.221),(x,.4,.221),.066,.068,'herrumbre')
  f.box(-1.095,1.095,j*.32-.047,j*.32+.047,.419,.526,'esmalte')
 if l<=2:
  for i in range(7):
   y=(i-3)*.131
   f.box(-1.062,1.052,y-.061,y+.061,.524,.574,'tablilla',seed=i+2)
 else:f.box(-1.065,1.055,-.458,.458,.516,.574,'tablilla')
 for i in (-1,1):
  f.box(-1.095,1.095,.461*i-.016,.461*i+.016,.47,.599,'herrumbre')
  f.beam((-1.044,.394*i,.449),(-1.226,.394*i,1.101),.049,.049,'esmalte')
  f.beam((1.01,.421*i,.431),(1.022,.421*i,.839),.047,.048,'esmalte')
  if l==1:f.box(i*1.065-.021,i*1.065+.021,-.45,.45,.434,.588,'esmalte')
 f.beam((-1.222,-.416,1.106),(-1.222,.416,1.106),.053,.052,'tablilla')
 f.beam((1.022,-.421,.791),(1.022,.421,.791),.046,.041,'esmalte')
 if l==1:
  f.beam((-1.15,-.395,.865),(-1.15,.395,.865),.034,.033,'herrumbre')
  f.box(-1.065,1.065,-.45,.45,.425,.559,None,'wood',True)
  f.beam((-1.047,0,.481),(-1.221,0,1.091),.761,.046,None,phys='iron')
  f.box(.985,1.046,-.39,.39,.514,.803,None,'iron')
  f.panel(-.929,-.812,.479,.577,-.48,'ornato',-1,placa('licencia'))
 # Un bulto abandonado con cinchas, cartón de expedición y etiqueta asimétrica.
 m.group='Caja facturada'
 b=f.sub(.388,.053,.574,a=-.079)
 b.box(-.424,.424,-.309,.309,0,.41,'tablilla','wood',True)
 for j in (-1,1):
  b.box(-.448,.448,j*.316-.022,j*.316+.022,.004,.046,'tablilla')
  b.box(-.448,.448,j*.316-.022,j*.316+.022,.376,.428,'tablilla')
  b.box(.291*j-.016,.291*j+.016,-.341,.341,.015,.437,'herrumbre')
  if l<3:b.box(j*.414-.022,j*.414+.022,-.328,.329,.038,.378,'tablilla')
 if l<3:
  b.panel(-.219,.076,.114,.295,-.311,'ornato',-1,placa('carton'))
  b.panel(-.143,.136,.128,.291,.312,'ornato',1,placa('carton',True))
 if l==1:
  for z in (.154,.293):
   b.box(-.397,.394,-.311,-.302,z,z+.003,'negro')
  for j in (-1,1):
   b.box(.441*j-.008,.441*j+.008,-.108,.108,.223,.254,'negro')
def dotacion(m):
 if m.parte=='plazoleta':
  orientacion(m);carro(m)
 else:correo(m)
