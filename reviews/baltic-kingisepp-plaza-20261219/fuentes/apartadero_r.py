"""Mercancías sin cortar el recorrido longitudinal del andén y las dos salidas al patio."""
from cobertizo_r import *
def apoya_muelle(m,tag,x,y,g):
 z=float(pisada(pasos_viejos(m.k),np.array([[x,y]]))[0])
 assert -.04<z<.04,(x,y,z)
 m.sitios[tag]=[x,y,z,g]
 return m.en(tag,x,y,z,g)
def anden_carga(m):
 senal(m,'Andén de mercancías',15.726,-3.497,0.,3.269,3.019,1.083,'anden')
 if m.lod<=3:
  traviesas(punto(m,'Traviesas junto a la vía',-16.033,-3.599,-4.117),4)
  traviesas(punto(m,'Traviesas de recambio',-19.257,-3.287,3.652),2)
  traviesas(punto(m,'Flejes del desvío',19.295,-3.963,-.79),3)
  # Hueco entre el final del portón replegado y la esquina del almacén.
  if m.lod<=2:
   f=apoya_muelle(m,'Carro bajo el alero',9.939,-4.966,2.1)
   carretilla(f)
   f=apoya_muelle(m,'Bultos en tránsito',-9.934,-4.883,-3.284)
   palet(f,1.663,.906)
   tablones(f.sub(-.31,-.049,.151,.067),.907,.696,.703)
   caja(f.sub(.45,.137,.151,-.049),.597,.385,.363,True,True)
   caja(f.sub(.444,.138,.514,.071),.526,.378,.251,False,True)
   papel(f,-.381,-.134,.861,.241,.179,-22)
   hierro(f.sub(-.31,-.416,.478),0,.017,.511,.161,'placaferrea','colaK',.034)
  # Marcas de las puertas, restos de pintura de carga y del carro.
  for i,x in enumerate([-4.8,4.8]):
   huella_en(m,'anden','huella'+str(i+1),x,-6.414,.57,.67,0.,.014)
   for s in (-1.,1.):
    huella_en(m,'anden','canto',x+s*1.468,-6.478,1.56,.107,90.,.009)
    huella_en(m,'anden','canto',x+s*1.13,-7.171,.846,.114,0.,.011)
   huella_en(m,'anden','carril',x+.161,-6.914,2.942,2.112,82. if i else 98.4,.007)
  # La curva se mide sobre la plataforma, con el borde blanco del modelo de vías intacto.
  for i in range(-10,11):
   x=2.178*i
   y=-8.203+.000643*(x-9.)**2
   huella_en(m,'anden','ocrevia',x,y,1.94,.118,math.degrees(math.atan(.001286*(x-9.))),.013)
  for i,(x,y,l,w,g)in enumerate([(-17.,-6.427,4.41,1.96,9),(-10.68,-6.214,2.75,1.192,7),(-6.07,-5.868,2.46,1.29,-9),(-.327,-6.385,2.371,1.974,127),(3.38,-5.917,2.842,1.947,-13),(10.847,-5.865,5.55,1.883,-9),(16.175,-6.71,2.48,1.805,46),(21.527,-6.327,2.88,1.682,9)]):
   huella_en(m,'anden',('otoño','grava','grasa','rotoK')[i%4],x,y,l,w,g,.009,1)
  for i,x in enumerate([-8.,-.036,8.48]):
   huella_en(m,'anden','vertedero',x,-5.677,8.218,1.103,.4-i*.389,.011,2)
  # Esquinas del depósito y rampa. La proyección se recorta al contorno de paso.
  for i,s in enumerate([-1.,1.]):
   huella_en(m,'rampa','carril',s*18.6,-.058,10.02,3.231,s*1.13,.009)
   huella_en(m,'rampa','grava',s*22.408,.198,3.57,3.911,s*13.8,.013)
   huella_en(m,'rampa','otoño',s*16.572,1.667,4.129,1.284,-3.367,.012,1)
   huella_en(m,'rampa','otoño',s*13.307,-1.741,2.425,1.264,-1.879,.011,1)
   huella_en(m,'rampa','grasa',s*9.826,-5.167,3.157,.973,4.92,.009,2)
def esplanada(m):
 senal(m,'Regreso al mercado',3.166,15.422,-78.,1.608,1.547,.486,'mercado',False)
 # Rótulo de la consigna y documentación de entrega al lado de la oficina.
 if m.lod<=2:
  f=punto(m,'Avisos de la báscula',-6.572,8.094,180.)
  for x in [-.391,.391]:
   f.box(x-.04,x+.04,-.05,.05,calce(f,x,0,.196),1.821,'verdeK','iron',True)
  f.box(-.61,.61,-.141,-.047,.782,1.922,'maderaK','wood',True)
  f.box(-.638,.638,-.181,.119,1.922,1.968,'cobreK')
  f.panel(-.571,-.039,.829,1.884,-.146,'aviso')
  for x,z,w,h,t in [(.181,1.626,.394,.43,'hoja'),(.413,1.402,.276,.298,'etiqueta'),(.245,1.087,.504,.304,'libro')]:
   f.panel(x-w*.5,x+w*.5,z-h*.5,z+h*.5,-.156-.023*x,t)
  f.box(-.623,.63,-.212,-.053,.756,.801,'verdeK')
  f=punto(m,'Apoyo de clasificación',-16.937,3.45,3.75)
  palet(f,1.39,.945,False)
  palet(f.sub(.046,.027,.151,-.063),1.354,.942,False)
  f.box(-.689,.696,-.46,.486,calce(f),.301,None,'wood',True)
  tablones(f.sub(-.158,.032,.302,-.034),.877,.732,.662)
  if m.lod==1:
   rejilla(punto(m,'Sumidero de la oficina',-2.283,9.638,-2.7),.763,.358)
   rejilla(punto(m,'Salida de la rampa',-14.296,3.226,.71),.624,.411)
   for x,y,a in [(6.426,8.39,23.1),(-6.761,8.69,-31.),(-7.042,8.521,14.),(-2.436,7.982,67.)]:
    papel(punto(m,'Papeles en el patio',x,y,a,.009),0,0,.0,.213,.278,11)
  for i,(x,y,l,a,g)in enumerate([(-8.089,7.957,6.037,1.72,182),(-2.49,6.411,2.901,1.681,179),(7.473,6.531,10.441,1.824,182),(-2.267,8.076,4.71,1.467,87),(2.295,7.686,4.728,1.71,-88),(-16.553,3.948,7.05,1.455,11)]):
   huella_en(m,'baldosa','vertedero',x,y,l,a,g,.007)
  for i,(x,y,l,a,g)in enumerate([(-9.023,8.256,3.36,.97,2.74),(-6.772,8.351,2.34,1.25,8.36),(-2.936,7.557,2.65,1.784,76.),(-1.231,9.857,3.78,1.712,11),(4.669,7.499,2.88,1.854,52.),(9.703,8.381,2.788,1.248,11),(12.195,8.135,2.849,1.59,39),(-16.822,3.496,2.14,1.76,3.2)]):
   huella_en(m,'baldosa',('otoño','sombra','rotoK','grava','grasa')[i%5],x,y,l,a,g,.012,1)
  huella_en(m,'baldosa','sombra',7.482,7.155,6.647,3.143,0.,.005)
  for x,y,l,a,g in [(0.,10.524,5.982,2.85,4.8),(9.,8.841,4.912,2.331,4.32),(-6.73,9.517,5.586,1.912,2.39),(14.243,18.551,3.37,1.164,-2.17)]:
   huella_en(m,'baldosa','grava',x,y,l,a,g,.01)
def cargar(m):
 from zahorra_r import margen
 tinglado(m);anden_carga(m);esplanada(m);margen(m)
 sembrar(m,[(-16.917,5.175,6.16,.47,.194,64,.513),(19.569,5.481,4.968,.629,.131,45,.425),
  (-12.242,7.434,2.486,.508,1.446,22,.388),(-9.89,14.392,2.423,.791,.0,18,.541),(3.118,15.324,.686,.516,0,9,.484),
  (-3.107,6.193,1.201,.151,.02,11,.274),(3.043,6.155,1.21,.097,.014,9,.302),(11.327,6.248,1.421,.225,.138,12,.314),(12.096,8.851,1.214,.437,.10,12,.446),
  (-15.814,-2.234,7.114,.394,.01,48,.642),(-13.879,-4.756,4.186,.331,.033,32,.747),
  (-19.728,-4.42,3.335,.38,.07,24,.642),(15.023,-3.236,4.531,.562,-.08,32,.776),(19.795,-2.462,5.557,.486,.03,45,.443),
  (21.209,-4.344,1.191,.898,.037,16,.678),(13.671,-4.982,2.873,.419,.01,26,.593)],872)
