"""Volúmenes de cubierta, torre, esfera, ménsulas y cerrajería."""
from arquitectura import *
CY=-2.95
def rect(x,y,r,z,t=0):
 return coords([[x-r,y-(t or r),z],[x+r,y-(t or r),z],[x+r,y+(t or r),z],[x-r,y+(t or r),z]])
def chapitel(m,x,y,h,k,r,s,tex,phys='metalplate',cerrar=False):
 p=rect(x,y,r,h);q=rect(x,y,s,k)
 for i in range(4):
  j=(i+1)%4
  m.face([p[i],p[j],q[j],q[i]],tex)
 if cerrar:m.face(q,tex,Z)
 if phys:m.solid(np.concatenate([p,q]),[[0,1,2,3],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],None,phys,True)
def cara_torre(m,u,r=2.06):
 return Frame(m,coords([0,CY,0])-cross(Z,u)*r,u)
def cuatro(m,r=2.06):
 return [cara_torre(m,d,r)for d in (U,V,-U,-V)]
def minutero(m,p,d,n,caido=False):
 """La misma pieza en las tres caras sanas y en la chapa. Distancias en metros
 desde el eje. Un pliegue a 59 cm del casquillo deja el contrapeso apoyado."""
 d=unit(d);n=unit(n);t=cross(d,n);assert abs(n@d)<1e-8
 pl=.59;g=math.radians(56 if caido else 0)
 punta=d*cos(g)-n*sin(g);frente=n*cos(g)+d*sin(g)
 q=p+pl*d
 def extremo(a):return q+(a-pl)*punta
 # El dorso del cuerpo descansa sobre el plano de cubierta. Casquillo hueco.
 m.beam(p-.224*d,p-.071*d,.082,.026,'carbon',n)
 m.beam(p+.073*d,q,.064,.026,'carbon',n)
 if m.lod==1:
  m.beam(p-.212*d+.0035*n,p-.167*d+.0035*n,.105,.031,'bronce',n)
  m.beam(p+.137*d+.003*n,p+.181*d+.003*n,.071,.030,'bronce',n)
  for a,b in zip(np.arange(12),np.arange(1,13)):
   u,v=[d*cos(i*pi/6)+t*sin(i*pi/6)for i in (a,b)]
   r=.045;R=.105;h=p-.013*n
   m.prism([h+r*u,h+R*u,h+R*v,h+r*v],n*.034,['carbon','bronce',None,'carbon',None,'hierro'])
 else:m.beam(p-.08*d+.004*n,p+.08*d+.004*n,.171,.034,'bronce',n)
 # En la pieza caída los dos tramos se encuentran en la arista del pliegue.
 m.beam(extremo(pl),extremo(.769),.064,.021,'carbon',frente)
 def hoja(s,w):return extremo(s)+w*t-frente*.013
 m.prism([hoja(.715,0),hoja(.846,.087),hoja(1.058,0),hoja(.846,-.087)],frente*.026,'carbon')
 if m.lod==1:
  m.beam(extremo(.669),extremo(.702),.076,.031,'bronce',frente)
  m.prism(coords([hoja(.787,0),hoja(.852,.034),hoja(.968,0),hoja(.852,-.034)])+frente*.026,frente*.003,'bronce')
  if caido:
   # Chapa aplastada en el pliegue, junto al borde.
   m.tube(q-.034*t,q+.034*t,.014,'hierro',7)
def caida(m):
 if m.lod>3:return
 m.group='Minutero sur · caído sobre la marquesina'
 n=unit([0,-.155,1]);d=unit([.583,-1,-.155])
 # El plano superior sale de la misma cota, pendiente y espesor de marquesina().
 y=-8.471;p=coords([1.116,y,3.993+(y+8.389)*.155+.082])
 minutero(m,p-.59*d+.013*n,d,n,True)
def esfera(f,x,z,r,y,n,rota):
 # No volver a dibujar el minutero en la textura de distancia.
 l=f.m.lod
 f.circle(x,z,r,y-.021,'dial'if l==1 or rota else 'hora',n)
 if l!=1 and not rota:return
 theta=(6+12/60)/12*2*pi
 a,b=sin(theta)*r,cos(theta)*r
 f.beam([x-a*.14,y-.045,z-b*.14],[x+a*.51,y-.045,z+b*.51],(.065 if l==1 else .076)*r,.020,'carbon',f.v)
 if l==1:
  if not rota:
   minutero(f.m,f.pt(x,y-.071,z),sin(.4*pi)*f.u+cos(.4*pi)*Z,-f.v)
   f.tube([x,y-.053,z],[x,y-.096,z],.043,'hierro',10,close=False)
  else:
   # Eje expuesto. La tuerca se ha ido con la arandela del minutero.
   f.tube([x,y-.054,z],[x,y-.066,z],.085,'bronce',12,close=False)
   f.circle(x,z,.085,y-.066,'bronce',12)
   f.tube([x,y-.065,z],[x+.009,y-.112,z-.006],.034,'hierro',7,.024)
   return
 f.circle(x,z,.044 if not rota else .068,y-(.096 if l==1 else .062),'hierro' if not rota else 'bronce',10)
def reloj(f,x,z,r,y,rota=False):
 m=f.m;l=m.lod
 n=(24,18,14,10,8)[l-1]
 esfera(f,x,z,r,y,n,rota)
 if l>=4:return
 f.ribbon(x,z,r*.955,r*1.126,y-.093,y+.054,'marfil',n,0,2*pi)
 if l>1:return
 f.ribbon(x,z,r*.953,r*1.009,y-.097,y-.092,'bronce',n,0,2*pi,edge=False)
def torre(m):
 l=m.lod;m.group='Torre · fábrica'
 # Basamento escalonado. El paño superior queda enmarcado entre machones.
 for r,z,h,t in [(2.31,9.34,10.36,'revoco'),(2.42,10.36,10.54,'marfil'),(2.06,10.54,14.57,'revoco'),(2.30,14.57,14.82,'marfil')]:
  m.box([-r,CY-r,z],[r,CY+r,h],t,'bricks',True,.18)
 if l<=3:
  for r,z,h,t in [(2.255,10.538,10.797,'marfil'),(2.182,10.797,10.89,'piedra'),(2.169,13.964,14.107,'marfil'),(2.212,14.107,14.207,'marfil'),(2.38,14.82,14.955,'pino')]:
   m.box([-r,CY-r,z],[r,CY+r,h],t)
 for j,f in enumerate(cuatro(m)):
  if l<=3:
   for s in (-1,1):
    f.box(1.699*s,2.088*s,-.056,.016,10.64,14.03,'marfil')
    if l==1:
     for z in (10.883,13.824):f.box(1.67*s,2.112*s,-.115,.01,z,z+.146,'marfil')
   if l==1:
    for x in np.linspace(-1.892,1.892,7):
     f.box(x-.103,x+.103,-.211,.019,14.224,14.572,[ 'marfil',None,'marfil','marfil',None,'marfil'])
  m.group='Torre · esfera '+('S','E','N','O')[j]
  reloj(f,0,12.437,1.245,-.022,rota=j==0)
  m.group='Torre · fábrica'
 m.group='Torre · aguja'
 if l<=3:
  chapitel(m,0,CY,14.94,15.28,2.403,1.739,'zinc')
  chapitel(m,0,CY,15.28,16.92,1.739,.15,'zinc',cerrar=True)
  if l<=2:
   for i in (-1,1):
    for j in (-1,1):m.beam([1.749*i,CY+1.749*j,15.28],[.15*i,CY+.15*j,16.93],.057,.06,'pino')
   m.tube([0,CY,16.92],[0,CY,17.114],.209,'pino',8,.061,False)
   m.tube([0,CY,17.114],[0,CY,17.258],.08,'bronce',8,.139,False)
   m.tube([0,CY,17.258],[0,CY,17.371],.139,'bronce',8,.044,False)
  m.tube([0,CY,16.88],[0,CY,18.384],.036,'hierro',5,.017,False)
 else:chapitel(m,0,CY,14.80,16.98,2.33,.16,'zinc',cerrar=True)
def cornisa(m):
 m.group='Nave · cubierta'
 l=m.lod
 m.box([-6.201,SUR+.012,8.868],[6.201,NORTE-.012,9.392],['boveda','zinc',None,None,None,None],'concrete',True)
 for j,f in enumerate((Frame(m,[0,SUR,0]),Frame(m,[0,NORTE,0],-U))):
  f.box(-5.96,5.96,.053,.346,9.39,10.263,'revoco','bricks',True)
  f.box(-6.07,6.07,-.012,.439,10.263,10.37,'pino')
  if l<=3:
   for x in (-5.785,0.,5.785):
    f.box(x-.252,x+.252,-.015,.412,9.393,10.424,'marfil')
    f.box(x-.286,x+.286,-.05,.472,10.424,10.536,'pino')
   f.box(-5.926,5.926,-.032,.121,9.529,9.644,'marfil')
 # Casetón detrás del reloj. No hay acceso en las cubiertas.
 if l<=3:
  m.box([-5.924,1.,9.366],[5.924,5.95,9.788],'zinc','metalplate',True)
def ala(m,side):
 m.group='Galería · tejado' if side<0 else 'Equipajes · tejado'
 mid=.31;l=m.lod
 # Faldón de tres aguas. Cumbrera pegada a la nave.
 start=6.112;end=18.896;lim=12.35
 y0=-6.271;y1=6.891
 z0=5.998;z1=7.686
 p=coords([[start,y0,z0],[end,y0,z0],[end,y1,z0],[start,y1,z0],[start,mid,z1],[lim,mid,z1]])*[side,1,1]
 for ii in [[0,1,5,4],[1,2,5],[2,3,4,5]]:
  s=p[ii]
  m.face(s,'zinc',Z)
  m.prism(s,-Z*.106,None,'metalplate',True)
  for i in range(len(s)):
   a,b=s[i-1],s[i]
   if a[2]==b[2]and a[2]==z0:m.beam(a-Z*.054,b-Z*.054,.14,.189,'pino')
 # Sombra bajo el alero. El faldón se cierra hasta el canto de la cornisa.
 q=coords([[6.172*side,y0,5.89],[end*side,y0,5.89],[end*side,y1,5.89],[6.172*side,y1,5.89]])
 m.face(q,'pino',-Z)
 # Techo bloqueado, con enlucido liso y molduras interiores en el ala de pasajeros.
 a,b=sorted([side*6.16,side*LARGO])
 m.box([a,ALA,5.751],[b,NORTE,5.942],['boveda','zinc','marfil','marfil','marfil','marfil'],'concrete',True)
 if l<=3:
  for j in (0,1,2):
   m.beam(p[5],p[[4,1,2][j]],.105,.091,'pino')
  for x,h in [(12.638,8.644),(8.192,8.199)]:
   r=.399 if x>10 else .28
   x*=side;y=(mid if side>0 else -1.84) if r>.32 else 2.67
   m.box([x-r,y-r,6.37],[x+r,y+r,h-.427],'marfil','bricks',True)
   m.box([x-r,y-r,h-.427],[x+r,y+r,h],'ladrillo','bricks',True)
   m.box([x-r-.064,y-r-.064,h-.156],[x+r+.064,y+r+.064,h+.05],'piedra')
   m.box([x-r-.07,y-r-.07,h+.05],[x+r+.07,y+r+.07,h+.153],'pino')
def marquesina(m):
 l=m.lod
 m.group='Marquesina · paños de zinc'
 # Plano con caída real a la vía. Último paño oriental rectificado con chapa de otro tono.
 a,b=-8.389,-6.454
 def z(y):return 3.993+(y-a)*.155
 for x,X,y in [(-8.50,6.169,b),(6.169,8.50,ALA+.016)]:
  p=coords([[x,a,z(a)],[X,a,z(a)],[X,y,z(y)],[x,y,z(y)]])
  m.prism(p,Z*.082,'zinc','metalplate',True)
 x=-8.5;X=-6.169
 p=coords([[x,b,z(b)],[X,b,z(b)],[X,ALA+.016,z(ALA+.016)],[x,ALA+.016,z(ALA+.016)]])
 m.prism(p,Z*.082,'zinc','metalplate',True)
 m.box([-8.53,a-.028,3.874],[8.53,a+.118,4.057],'pino')
 if l<=3:
  for u in (-8.42,-7.113,-5.875,-3.88,-1.94,0,1.94,3.88,5.875,7.113,8.42):
   y=ALA-.023 if abs(u)>6.2 else b
   m.beam([u,a+.058,z(a)-.044],[u,y,z(y)-.044],.079,.134,'hierro',ends=False)
  for u in (-7.113,-5.875,-1.94,1.94,5.875,7.113):
   soporte(m,u,ALA if abs(u)>6.2 else SUR)
def soporte(m,x,y):
 m.group='Marquesina · ménsulas'
 l=m.lod
 m.box([x-.071,y-.233,2.268],[x+.071,y+.03,4.19],'hierro','iron')
 m.box([x-.052,-8.302,3.615],[x+.052,y-.04,3.704],'hierro')
 if l>=3:
  m.beam([x,y-.171,2.436],[x,-8.184,3.65],.073,.089,'hierro')
  return
 # Arco de hierro forjado en el alma. Radio variable según el retranqueo.
 f=Frame(m,[x+.034,0,0],V)
 rx=y-.179+8.177;rz=1.293
 p=coords([[x,-8.177+rx*sin(a),2.37+rz*cos(a)]for a in np.linspace(0,pi/2,8 if l==1 else 5)])
 for a,b in zip(p,p[1:]):m.beam(a,b,.061,.071,'hierro',ends=False)
 # Filete y rejería a ambas caras entre el tornapuntas, la viga y el montante.
 A,B=-8.177,y-.179
 for side in (-1,1):
  uv=coords([[1,638],[1022,638],[1022,1],[1,1]])/1024.
  f.panel(A,B,2.37,3.664,.034,'calado',side,uv)
  uv=coords([[2,1013],[1021,1013],[1021,877],[2,877]])/1024.
  f.face([[A,.034,3.663],[B,.034,3.663],[B,.034,3.908+(B+8.37)*.154],[A,.034,3.928]],'calado',side,uv)
def techos(m):
 for s in (-1,1):ala(m,s)
 cornisa(m);torre(m);marquesina(m);caida(m)
