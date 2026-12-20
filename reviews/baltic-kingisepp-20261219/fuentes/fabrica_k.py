"""Crujías de fábrica. Trasdós y juntas se adaptan al mismo arco que la carpintería."""
from carpinteria_k import *
def machon(f,a,b,s,t,mat,rev,prof=.32):
 if b-a<.0001 or t-s<.0001:return
 f.box(a,b,0,prof,s,t,fachada(mat,rev),'bricks',True)
def zocalo(f,a,b,al=.49,p=.112):
 m=f.m
 if m.lod>=5 or b-a<.16:return
 f.box(a,b,-p,.003,-.16,al,'sillarK',None,False)
 if m.lod<4:
  f.box(a-.012,b+.012,-p-.028,.007,al-.032,al+.047,'molduraK')
  if m.lod<=2 and b-a>1.3:rastro(f,.5*(a+b),-.04,-p-.004,b-a,al+.04,'salitre')
def pilastra(f,x,z,h,b,t,cap=True):
 m=f.m
 if m.lod==5:return
 f.box(x-b,x+b,-.145,.011,z,h,t,None,True)
 if m.lod>3:return
 f.box(x-b-.047,x+b+.047,-.202,.013,z-.21,z+.49,'sillarK')
 if cap:
  f.box(x-b-.055,x+b+.055,-.195,.021,h-.271,h-.106,'molduraK')
  f.box(x-b-.074,x+b+.074,-.228,.025,h-.14,h-.012,'sillarK')
 if m.lod<=2:
  f.box(x-b-.068,x+b+.068,-.221,.015,z+.425,z+.548,'molduraK')
  if t=='ocre':f.box(x-.084,x+.084,-.174,-.14,z+.59,h-.36,'molduraK')
  elif t=='rojo':
   for hs in np.arange(z+.93,h-.41,.61):f.box(x-b,x+b,-.161,-.139,hs,hs+.057,'sillarK')
from fino_k import curva as arco_k
def modulo(f,b,w,H,t,rev,seed,tipo='ventanal',prof=.32):
 m=f.m;R=w/2;pub=t=='ocre'
 if tipo=='macizo':
  machon(f,-b,b,0,H,t,rev,prof);zocalo(f,-b,b);return
 espuerta=tipo in ('entrada','carga','vano','oficina')
 for a,c in [(-b,-R),(R,b)]:machon(f,a,c,0,H,t,rev,prof)
 if espuerta:
  for a,c in [(-b,-R),(R,b)]:zocalo(f,a,c)
 else:zocalo(f,-b,b,.47 if pub else .63)
 if tipo in ('entrada','ventanal','reja'):
  z=1.09 if pub else 1.53
  h,dh=(3.42,.595) if pub else (3.39,.36)
  if espuerta:z=2.79
  else:machon(f,-R,R,0,z,t,rev,prof)
  arco_k(f,R,h,dh,H,t,rev,prof)
  ventana(f,w,z,h,dh,seed,n=(6 if pub and w>2.9 else 4)if w>2.0 else 3,nf=1 if espuerta else (3 if pub else 2),carp='verdeK'if pub else'hierroK',exterior=not espuerta)
  if espuerta:
   f.box(-R,R,.015,.313,z-.159,z+.002,'verdeK','wood',True)
   hojas(f,w,z-.134,True,'verdeK',long=R+.032)
  if tipo=='reja':reja(f,w,h-z,z)
  if m.lod<4 and not espuerta:
   for sg in (-1,1):
    x=sg*(R+.079)
    f.box(x-.079,x+.079,-.069,.002,z-.016,h+.01,'molduraK'if pub else 'rojo')
    f.box(x-.111,x+.111,-.125,.007,h-.086,h+.054,'sillarK')
 elif tipo=='alto':
  z=2.84;h=H-.51
  machon(f,-R,R,0,z,t,rev,prof)
  machon(f,-R,R,h,H,t,rev,prof)
  ventana(f,w,z,h,0,seed,n=4,nf=2,carp='hierroK',prof=prof/2)
 elif espuerta:
  h={'carga':3.44 if not pub else 3.08,'oficina':2.37,'vano':3.34}[tipo]
  machon(f,-R,R,h,H,t,rev,prof)
  if m.lod<=4:
   f.box(-R-.18,R+.18,-.088,prof+.048,h-.017,h+.197,'sillarK',None,True)
   for x in (-R,R):f.box(x-.052,x+.052,-.059,prof+.029,.004,h,'hierroK')
  if tipo=='carga':hojas(f,w,h)
 if m.lod<3:
  if seed%3==0:
   a=R+.5*(b-R)
   if b-R>.32:rastro(f,a,.49,-.006,min(.94,b-R),H-.65,'rotoK')
  if seed in (2,7,9,16,19,23):rastro(f,-b+.24,.50,-.021,1.08,1.39,'desconchon',seed%2)
def interior(f,x,X,y,Y,piso=0.,t=1.1,tile='baldosaK'):
 m=f.m
 if m.lod>=4 or X-x<.16:return
 f.box(x,X,y,Y,piso,piso+t,[None,tile,None,None,tile,None])
 if m.lod<3:
  f.box(x,X,Y-.01,Y+.014,piso+t-.046,piso+t+.019,'molduraK')
  f.box(x,X,Y-.007,Y+.027,piso,piso+.111,'verdeK')
def costados(m):
 publico=m.k=='K01'
 T,R=('ocre','cal') if publico else('rojo','rojo')
 H,d=(4.895,6.20)if publico else (4.72,4.2)
 for cara,g in enumerate([0,180]):
  f=m.en(('Galería' if publico else 'Fachada')+(' de calle' if cara==0 else ' de patio'),0,d*(1 if cara else -1),0,g)
  for j,x in enumerate([-9.6,-4.8,0,4.8,9.6]):
   if not publico and cara and j in (3,4):
    if j==3:
     modulo(f.sub(7.2),4.80,1.82,H,T,R,9,'oficina')
    continue
   if publico:
    tipo,w=('entrada',3.08)if j==2 else ('ventanal',3.11)
   elif cara==0:
    tipo,w=('carga',3.23) if j in (1,3)else ('reja',2.45)
   else:tipo,w=[('alto',2.32),('ventanal',2.53),('carga',3.1),('macizo',0.),('macizo',0.)][j]
   modulo(f.sub(x),2.40,w,H,T,R,1+j+cara*5,tipo)
  if publico:
   for a,b in [(-11.68,-1.546),(1.546,11.68)]:interior(f,a,b,.318,.355,t=.963)
  for j,x in enumerate([-11.816,-7.2,-2.4,2.4,7.2,11.816]):
   # El carril de puerta va por delante del machón rebajado.
   if not publico and cara and x==7.2:continue
   if abs(x)==2.4 or not publico and abs(x)==7.2:
    if m.lod<=3:f.box(x-.17,x+.17,-.058,.01,0.,H-.035,T,None,True)
    continue
   pilastra(f,x,0,H-.09,.21,T)
  if m.lod<=4:
   f.box(-12.15,12.15,-.248,.266,H-.148,H+.008,'molduraK'if publico else 'sillarK',None,True)
   if m.lod<=2:
    f.box(-12.12,12.12,-.16,.11,H-.29,H-.215,'sillarK')
    f.box(-12.135,12.135,-.200,.09,H-.186,H-.127,'molduraK')
  if m.lod<3:
   for x in [-9.4,-5.35,0,4.4,9.1]:rastro(f,x,H-.84,-.014,4.24,.553,'humedad',x<0)
   if publico and cara==1:rastro(f,-10.97,H-2.67,-.23,1.82,2.5,'hiedra')
def extremos(m):
 publico=m.k=='K01'
 T,R=('ocre','cal') if publico else('rojo','rojo')
 H,d=(4.895,5.88)if publico else (4.72,3.88)
 for cara,g in enumerate([-90,90]):
  f=m.en('Testero '+('izquierdo' if not cara else 'derecho'),12*(1 if cara else -1),0,0,g)
  z=2.44 if publico else 2.26
  central='carga'if not(publico and cara)else'ventanal'
  modulo(f,z,3.13 if publico else 3.42,H,T,R,17+cara,central)
  for i,sg in enumerate([-1,1]):
   ancho=(d-z)*.5
   x=sg*(z+ancho)
   a='ventanal' if publico else 'macizo'
   if not cara and publico:a='alto'
   modulo(f.sub(x),ancho,2.04,H,T,R,20+2*cara+i,a)
   pilastra(f,sg*(d-.11),.01,H-.02,.192,T)
   if publico:
    if central=='carga':
     aa,bb=sorted([sg*1.58,sg*d])
     interior(f,aa,bb,.315,.354,t=.962)
    else:interior(f,-d,d,.318,.355,t=.96) if i==0 else None
  if m.lod<=3:
   f.box(-d-.227,d+.227,-.119,.178,H-.093,H+.046,'molduraK'if publico else'sillarK',None,True)
   if not publico:
    placa(f,0,-.088,4.153,3.48,.638,'deposito'if not cara else'vias')
    rastro(f,-3.3,.57,-.16,1.44,2.75,'hiedra' if cara else 'salitre')
    if not cara:rastro(f,2.658,3.636,-.024,1.07,.846,'sellado')
