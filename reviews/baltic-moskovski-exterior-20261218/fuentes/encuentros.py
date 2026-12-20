"""Formas de herrería, perfiles y vierteaguas. Medidas del plano de las cubiertas existentes."""
from fabrica import *
from fachada import proyeccion
from arquitectura import ALA, SUR, NORTE
def franja(u,z,a,b):return np.column_stack([u,(a+(b-a)*z)/2048])
def noble(g,k,p,uv):
 x,y,z=p.T
 n=normal(p);i=np.argmax(abs(n));sign=1 if n[i]>=0 else -1
 a,b,h=p.mean(0)
 if k=='revoco':
  return k,proyeccion(g,p)
 if k=='losa':
  if g.startswith('Andén'):
   return 'alero',franja(x/18.34+.5,(-5.741-y)/3.377,1184,1744)
  if g.startswith('Plaza'):
   return 'alero',franja((y-4.8)/18.34+.5,(x+20.92)/2.86,1184,1744)
 if k=='zinc' and g.startswith('Marquesina') and i==2:
  return 'alero',franja(x/17.26+.5,(-5.70-y)/2.835,0 if sign==1 else 532,532 if sign==1 else 1064)
 if k=='zinc' and (g.endswith('· tejado') or g in ('Torre · aguja','Torre · lejana','Nave · cubierta')):
  if g.startswith('Torre'):
   u=y+2.95 if abs(n[0])>abs(n[1]) else x
   return 'pabellon',franja(u/6.81+.47,(16.995-z)/2.158,7,1017)
  if abs(n[0])+abs(n[1])<.001:
   return 'pabellon',franja(.5+x/10.03,(6.78-y)/13.56,7,1017)
  u=y if abs(n[0])>abs(n[1]) else x
  return 'pabellon',franja(.5+u/10.26,(7.704-z)/1.811,7,1017)
 fuera=(g.startswith(('Torre · fábrica','Exterior','Marquesina','Equipajes','Andén · solera','Plaza · rampa'))
        or g=='Nave · cubierta' or ('tejado' in g and h>5.85)
        or g in ('Nave · norte','Nave · andén') and abs(b)>6.49
        or g.startswith('Galería · fachada')and (b<ALA-.008 or b>NORTE+.014)
        or g=='Plaza · acceso oeste' and a<-18.5)
 if fuera and k=='piedra' and h<1.10 and i!=2 and z.max()<1.096:
  u=(x*-sign if i==1 else y*sign)
  if abs(z.max()-.88)<.001 and abs(z.min()+.19)<.001 and np.ptp(u)<.71:
   # Un sillar de una pieza por hilada en cada plinto, sin recortes verticales.
   u=u-u.mean()+.09+.9*round((u.mean()-.09)/.9)
  return 'alero',franja(.5+u/14.4,(1.11-z)/1.33,1744,2048)
 if fuera and k in ('marfil','hierro','pino') and not g.startswith('Minutero'):
  # Reproyectar sólo elementos exteriores. Las molduras del vestíbulo conservan sus propios acabados.
  low,high,_,_=LAME[k]
  u=uv[:,0];v=(uv[:,1]*2048.-low)/(high-low)
  if k=='pino' and h>1 and h<4.2 and abs(n[2])<.001 and g.startswith('Equipajes'):u=u+.137*math.floor(a+b*.44)
  if k=='marfil':
   return 'pabellon',franja(u,v,1024,1424)
  if k=='pino':return 'pabellon',franja(u,v,1424,1784)
  return 'pabellon',franja(u,v,1784,2048)
 return k,uv
def revestir(m):
 out=[]
 for g,k,p,u in m.faces:
  t,uv=noble(g,k,p,u)
  out.append((g,t,p,uv))
 m.faces=out
 return m
def curva(m,q,k,n,uv=None):
 # En las dos alas de un perfil que cambia de sección, la diagonal
 # de partida fija el mismo plano de sombreado en Blender y Binarize.
 if abs((q[3]-q[0])@normal(q))<=.00005:return m.face(q,k,n,uv)
 for tri in [[0,1,2],[0,2,3]]:
  m.face(q[tri],k,n,None if uv is None else coords(uv)[tri])
def alma(m,x,y):
 # Tornapuntas curvo. Cuatro alas continuas, sin testas por cada segmento.
 n=11 if m.lod==1 else 7
 rx=y-.179+8.177;rz=1.293
 angles=np.linspace(0,pi/2,n+1)
 def seccion(a):
  t=coords([x,-8.177+rx*sin(a),2.37+rz*cos(a)])
  v=unit(coords([0,sin(a)/rx,cos(a)/rz]))
  b=.034+.015*abs(cos(2*a))**4
  w=.028+.006*abs(cos(2*a))**4
  return coords([t-w*U-b*v,t+w*U-b*v,t+w*U+b*v,t-w*U+b*v])
 for i in range(n):
  a,b=seccion(angles[i]),seccion(angles[i+1])
  for j in range(4):
   j1=(j+1)%4
   q=coords([a[j],a[j1],b[j1],b[j]])
   u=i*.97/n;v=(i+1)*.97/n
   curva(m,q,'hierro',q.mean(0)-(a.mean(0)+b.mean(0))*.5,[[u,.386],[u,.413],[v,.413],[v,.386]])

def zapata(m,x):
 # La diagonal de la ménsula entrega sobre el cargadero por un remate
 # ensanchado. Su cabeza llega hasta el nervio de la chapa, sin hueco de luz.
 p=coords([[x-.054,-8.285,3.669],[x+.054,-8.285,3.669],[x+.113,-8.285,3.936],[x-.113,-8.285,3.936]])
 m.prism(p,.173*V,['hierro','hierro',None,'hierro',None,'hierro'])
 if m.lod==1:
  m.box([x-.132,-8.301,3.883],[x+.132,-8.088,3.934],['teja','hierro','hierro','hierro','hierro','hierro'])
def faldon(m):
 # El cubrejuntas cae a la mitad oriental. La pieza central queda por debajo de la aguja doblada.
 if m.lod>2:
  m.box([-8.53,-8.417,3.874],[8.53,-8.271,4.057],'pino')
  return
 m.group='Marquesina · canal de borde'
 yz=coords([[-8.288,4.013],[-8.388,4.057],[-8.426,4.044],[-8.438,4.001],
            [-8.421,3.978],[-8.421,3.874],[-8.437,3.849],[-8.413,3.811],[-8.288,3.811],[-8.265,3.877],[-8.265,4.012]])
 if m.lod==2:yz=yz[[0,1,2,7,8,10]]
 secciones=[(-8.526,0.,0.),(7.11,0.,0.),(7.52,-.088,-.03),(7.868,-.115,-.04),(8.405,-.025,-.016),(8.526,-.025,-.016)]
 def tira(x,z,d):
  return np.column_stack((np.full(len(yz),x),yz[:,0]+d,yz[:,1]+z))
 p=[tira(*r)for r in secciones]
 for i in range(1,len(p)):
  a,b=p[i-1:i+1]
  for j in range(len(yz)-1):
   q=coords([a[j],b[j],b[j+1],a[j+1]])
   delta=yz[j+1]-yz[j]
   v=coords([0,delta[1],-delta[0]])
   m.face(q,'alero',v,franja(.5+q[:,0]/17.26,(j+coords([0,0,1,1]))/(len(yz)-1),1069,1179))
 # Tapas de fundición con el goterón vuelto.
 for ind in [0,-1]:
  q=p[ind];centro=q.mean(0);sgn=1 if ind else -1
  for a,b in zip(q,np.roll(q,1,axis=0)):m.face([centro,a,b],'pino',U*sgn)
 if m.lod==1:
  for x in (-8.317,-5.875,-1.94,1.94,5.875,7.101,8.48):
   dz=-.025 if x>8 else 0
   dy=-.016 if x>8 else 0
   m.box([x-.024,-8.449+dy,3.803+dz],[x+.024,-8.231+dy,4.016+dz],['hierro',None,'hierro','hierro',None,'hierro'])
  # El nervio desprendido sigue empernado al primer y último cabio.
  m.beam([7.107,-8.211,3.916],[7.786,-8.194,3.659],.061,.038,'teja',ends=False)
  m.beam([7.786,-8.194,3.659],[8.413,-8.197,3.886],.061,.038,'pino',ends=False)
def bajante_nueva(f,x,rota=False):
 l=f.m.lod;n=8 if l==1 else 5
 # Los codos comparten inglete, no hay anillos sueltos. Boca ennegrecida y labio doblado.
 y=-.177
 path=[(x,-.412,5.94),(x,-.412,5.578),(x,y,5.274),(x,y,1.813)]
 if rota:path.extend([(x+.027,-.213,1.463),(x+.145,-.366,1.128)])
 else:path.extend([(x,y,.554),(x,-.439,.297)])
 def collar(p,v,r):return coords([p+(cos(a)*v+sin(a)*cross(t,v))*r for a in np.arange(n)*2*pi/n])
 path=f.p(path);d=[unit(b-a)for a,b in zip(path,path[1:])]
 conjunto=[];s=0.;uv=[]
 for i,p in enumerate(path):
  t=unit(d[max(0,i-1)]+d[min(i,len(d)-1)])
  v=unit(f.u-t*(t@f.u))
  if i:s+=np.linalg.norm(p-path[i-1])
  conjunto.append(collar(p,v,.074));uv.append(s)
 t=d[-1];v=unit(f.u-t*(t@f.u))
 conjunto.extend([collar(path[-1]+t*.024,v,.084),collar(path[-1]+t*.027,v,.065)])
 uv.extend([s+.025,s+.053])
 for j in range(len(conjunto)-1):
  a,b=conjunto[j:j+2]
  for k in range(n):
   z=(k+1)%n
   q=coords([a[k],a[z],b[z],b[k]])
   u,v=uv[j]/3.,uv[j+1]/3.
   pts=[[u,.28+.089*k/n],[u,.28+.089*(k+1)/n],[v,.28+.089*(k+1)/n],[v,.28+.089*k/n]]
   curva(f.m,q,'pino',q.mean(0)-(a.mean(0)+b.mean(0))*.5,pts)
 a=conjunto[-1];b=a-t*.077
 for i in range(n):
  j=(i+1)%n
  q=coords([a[i],a[j],b[j],b[i]])
  f.m.face(q,'carbon',(a.mean(0)+b.mean(0))*.5-q.mean(0))
  f.m.face([b[i],b[j],b.mean(0)],'carbon',t)
 if l!=1:return
 f.tube([x,-.412,5.749],[x,-.412,5.956],.078,'pino',8,.172,False)
 for z in (4.72,2.24,1.805):
  f.box(x-.078,x+.078,y+.009,.005,z-.021,z+.021,[None,None,None,'hierro','hierro','hierro'])
  f.tube([x,y,z-.037],[x,y,z+.037],.089,'teja' if z<2. else 'hierro',8,close=False)
