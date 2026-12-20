from utillaje import *
from ribetes import mechones
def parterre(m,num):
 l=m.lod
 a=ABEDUL if num==0 else JARDIN
 x,y,X,Y,g=a
 z0=ABEDUL_Z if num==0 else JARDIN_Z
 h0=.061 if num==0 else .254
 m.group='Alcorque' if not num else 'Jardín de la espera'
 f=m.en((x,y,g),0.)
 r=random.Random(3107+num*320)
 n=(16 if num==0 else 24)
 u=4 if l==1 else 3 if l==2 else 2 if l==3 else 1
 ancho=.194 if not num else .246
 def rad(t,dz,p):
  return f.pt((X-p)*cos(t),(Y-p)*sin(t),dz)
 def enlazar(i,j,t,r,h,d,k,dir):
  va=rad(i,r,t);vb=rad(j,r,t);vc=rad(j,d,h);vd=rad(i,d,h)
  q=A([va,vb,vc,vd])
  v=dir if dir is not None else (va+vb)*.5-f.pt(0,0,r)
  m.face(q,k,v,seed=round(i*122))
 def terra_uv(p):
  return np.stack((.53+(p-f.o)@f.u/(X*2.15),(.5*(1024+1416)-((p-f.o)@f.v)/(Y*2.13)*376)/2048.),1)
 for i in range(n):
  t0=2*pi*i/n;t1=t0+2*pi/n
  falta=(num==1 and i in (15,16))
  hp=z0+r.uniform(-.005,.004)-(.039 if falta else 0)
  cara='canto'if i%3 else 'cantera'
  # Un par de albardillas se han perdido a la sombra del arbusto. El muro sigue cerrado.
  if l==1:
   if num and not falta:perfil=[(.009,-.071),(.009,hp-.095),(-.012,hp-.093),(-.017,hp-.022),(.006,hp),(ancho-.019,hp),(ancho,hp-.018),(ancho,h0-.052)]
   else:perfil=[(0,-.078),(0,hp-.016),(.016,hp),(ancho-.013,hp),(ancho,hp-.02),(ancho,h0-.061)]
  elif l==2:perfil=[(0,-.074),(0,hp-.02),(.017,hp),(ancho,hp),(ancho,h0-.05)]
  else:perfil=[(0,-.074),(0,z0),(ancho,z0),(ancho,h0-.061)]
  for jj in range(u):
   t=t0+(t1-t0)*jj/u;b=t0+(t1-t0)*(jj+1)/u
   # Uniones verticales con mortero oscuro. Sin ranuras abiertas.
   mtex=cara
   for j,((d,h),(w,z))in enumerate(pairwise(perfil)):
    k='cantera'if num and j==0 else mtex
    dv=f.pt(cos(.5*(t+b)),sin(.5*(t+b)),0)-f.o
    v=UP*(w-d)+dv*(z-h)
    enlazar(t,b,d,h,w,z,k,v)
   if l==1:
    a0=rad(t,hp-.005,.018);b0=rad(b,hp-.005,.018)
    a1=rad(t,hp-.005,ancho-.015);b1=rad(b,hp-.005,ancho-.015)
    m.roadface([a0,b0,b1,a1],'concrete_ext')
    for s,k in ((t,-1),(b,1)):
     if s not in (t0,t1):continue
     # Tapar las diferencias de altura, sin caras visibles coincidentes.
     if (s==t0 and jj==0)or(s==t1 and jj==u-1):
      delta=.003 if k<0 else -.003
      ii=s+delta
      cara0=[rad(ii,hp-.059,.011),rad(ii,hp-.059,ancho-.013),rad(ii,hp,.011),rad(ii,hp,ancho-.013)]
      m.face([cara0[0],cara0[1],cara0[3],cara0[2]],'herrumbre',(f.v*cos(ii)-f.u*sin(ii))*k)
    if jj==0:
     dim=math.hypot(X*sin(t),Y*cos(t))
     t2=t+.011/dim
     p=A([rad(t,hp+.0015,.016),rad(t2,hp+.0015,.016),rad(t2,hp+.0015,ancho-.016),rad(t,hp+.0015,ancho-.016)])
     m.face(p,'negro',UP)
     # Canto exterior de la junta.
     m.face([rad(t,hp-.015,-.0012),rad(t2,hp-.015,-.0012),rad(t2,hp-.124,-.0012),rad(t,hp-.124,-.0012)],'negro',dv)
   # Humus, hojas y un pequeño lomo contra las raíces.
   qa=f.pt(0,0,h0+.023)
   qb=rad(t,h0,ancho-.029)
   qc=rad(b,h0,ancho-.029)
   q=A([qa,qb,qc])
   m.face(q,'ornato',UP,terra_uv(q))
   if l==1:
    # El talón de la piedra es vertical. El contacto para pisar enlaza hacia el interior
    # sobre una anchura de 15 cm de mantillo, nunca por la pared de la albardilla.
    sa=rad(t,h0+.003,ancho+.135);sb=rad(b,h0+.003,ancho+.135)
    m.roadface([qa,sa,sb],'stone_ext')
    m.roadface([sa,sb,b1,a1],'concrete_ext')
  if l==1 and num:
   # Impedir pasar por debajo del murete sin una caja que invada los caminos.
   t=t0;b=t1
   q=[rad(t,-.129,.018),rad(b,-.129,.018),rad(b,-.129,ancho-.015),rad(t,-.129,ancho-.015)]
   m.prism(q,UP*(hp+.086),None,'concrete',True)
def brote(m,x,y,h0,w,H,angulo,id,n=2):
 # Las hojas nacen bajo la cota de apoyo. Las dos caras conservan la misma UV.
 e=id%4*256;f=id//4*256
 uv=A([[e+3,f+252],[e+253,f+252],[e+253,f+4],[e+3,f+4]])/1024.
 for j in range(n):
  a=angulo+pi*j/n
  v=A([cos(a),sin(a),0])
  q=A([x,y,h0])
  top=UP*H*(1.-.11*j)+v*(.146*H*math.cos(id+j+angulo))
  top+=A([-sin(a),cos(a),0])*(.134*H*math.sin(1.25*j+id+.1*x))
  base=.19 if m.group=='Hierba en las juntas'else .37
  p=A([q-v*w*base,q+v*w*base,q+v*w*.52+top,q-v*w*.52+top])
  m.face(p,'brotes',None,uv)
  m.face(p[::-1],'brotes',None,uv[::-1])
def nacimientos(m):
 l=m.lod
 if l>2:return
 r=np.random.default_rng(85529)
 def paso(x,y,z,t,H,i,prof,siempre=False):
  if clave(x,y)not in PARTES[m.parte]or(l==2 and not siempre):return
  brote(m,x,y,z-min(.055,H*.139),H*t,H,prof,i,2 if l==1 or siempre else 1)
 m.group='Arriate y gramíneas'
 for i,(x,y,a,b,g) in enumerate([ABEDUL,JARDIN]):
  fi=math.radians(g);q=np.array([[cos(fi),sin(fi)],[-sin(fi),cos(fi)]])
  for j in range((51,114)[i]):
   h=r.uniform(0,2*pi);d=math.sqrt(r.uniform(.018,1))
   u,v=A([(a-.247)*d*cos(h),(b-.22)*d*sin(h)])@q+[x,y]
   alt=[.061,.254][i]+.023*(1-d)
   flor=(sin(h*4.)+.4*cos(h*6)+.25*r.normal())>.31 and i
   k=int(r.choice((4,5,6,8,9,11)if flor else (0,1,1,2,2,3,7,12,13,15,12)))
   H=r.uniform(.21,.455)*(.83 if not i else 1.02)
   paso(u,v,alt,r.uniform(.81,1.52),H,k,r.uniform(0,pi),j%3==0)
 m.group='Hierba en las juntas'
 # Tallos cortos en el centro de juntas comprobadas. La impresión de musgo comparte las raíces.
 for u,v,az,H,k,t,rot in mechones():
  paso(u,v,nivel(u,v),t,H,k,az+rot)
 # Unas matas asilvestradas en los arcenes de la bajada.
 for x,y,g,n in [(-5.864,-22.3,-84,15),(-6.609,-17.7,117,11),(-2.70,-20.41,96,12),(1.34,-15.977,0,14),(14.67,-15.63,23,10),
 (-20.89,-21.08,74,9),(-26.63,-15.29,-8,6),(20.29,-1.23,-84,9),(-10.96,8.19,-3,9),(3.74,8.35,10,14)]:
  for j in range(n):
   a=math.radians(g);dx=r.uniform(-1.22,1.22);dy=r.uniform(-.24,.24)
   u=x+dx*cos(a)-dy*sin(a);v=y+dx*sin(a)+dy*cos(a)
   k=int(r.choice([0,1,2,3,4,8,7,12,13,14,15]));H=r.uniform(.133,.394)
   t=r.uniform(.88,1.37);giro=r.uniform(0,pi)
   if planta()['losa'].distance(sh.Point(u,v))<.037:continue
   paso(u,v,nivel(u,v),t,H*.91,k,giro,j%5==1)
def hacer(parte,l):
 m=Barrio(l,parte)
 solera(m);rejas(m)
 hierro_patio(m);dotacion(m)
 if parte=='plazoleta':
  parterre(m,0);parterre(m,1)
 nacimientos(m)
 return m
def geometria(m):
 # Las coordenadas de las caras visuales deben tener área y UV orientadas.
 for g,k,p,u in m.faces:
  a=u[1]-u[0];b=u[2]-u[0]
  assert abs(a[0]*b[1]-b[0]*a[1])>1.e-11,(g,k,p,u)
  assert len(set(map(tuple,p.round(5))))==len(p)
  assert np.max(u)<1.86 and np.min(u)>-.4,(g,k,u)
 return m.info()
if __name__=='__main__':
 for parte in PARTES:
  for i in [1,2,3,4]:
   m=hacer(parte,i)
   d=geometria(m)
   print(parte,i,d['caras'],d['tris'],d['materiales'],d['colision'],d['sombras'],d['suelo'],flush=True)
