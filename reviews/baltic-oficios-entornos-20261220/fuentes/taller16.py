"""Mobiliario específico de las dieciséis paradas. Medidas en metros, ejes X Z altura."""
from cine16 import *
import compilar20 as cp
from fabrica import Mesh,Z as ARRIBA
from math import sin,cos,pi,sqrt,atan2,hypot,radians,degrees
from itertools import pairwise
def arranque(m,grupo,x,z,g=0.,ad=0.):
 f=m.en(grupo,x,z,float(piso(m.l,[x,z]))+ad,g)
 # Diferencias de veta y corrosión entre elementos del mismo conjunto.
 m.uvshift=.38*sin(2.51*x+1.8*z+m.l.i*.88)
 return f
def nivel(f,x,z):
 return float(piso(f.m.l,f.pt(x,z,0.)[:2]))-f.o[2]
def perno(f,x,z,h,r=.015):
 if f.m.lod==1:f.tube((x,z+.014,h),(x,z-.023,h),r,'aceroK',6)
def tornillos(f,ancho,z,alto):
 for a in [-1,1]:
  for b in [-1,1]:perno(f,ancho*a,z,alto[0]+b*alto[1],.012)
def cartel(f,x,z,h,w,H,tex,mar='hierroK'):
 f.box(x-w*.5,x+w*.5,z,z+.034,h-H*.5,h+H*.5,[mar,mar,tex,mar,mar,mar],None,True)
def caja(f,x,z,h,w=.73,d=.46,a=.32,mat='maderaK',cerrada=False):
 # Duelas, ranuras de agarre, herrajes de esquina y fondo visible.
 i=f.m.lod;u,v=w*.5,d*.5
 t=f.sub(x,z,h)
 if i>=3:
  t.box(-u,u,-v,v,0,a,mat);return
 t.box(-u,u,-v,v,0,.048,'colaK',None,True)
 t.box(-u,u,-v,v,.002,a-.001,None,'wood')
 for s in (-1,1):
  for b in (-1,1):
   t.box(s*(u-.032)-.031,s*(u-.032)+.031,b*(v-.042)-.039,b*(v-.042)+.039,.044,a,'colaK')
  for j in range(3):
   y=.044+j*(a-.044)/3
   t.box(-u,u,s*v-.014,s*v+.014,y,y+(a-.044)/3-.012,mat,None,True)
   if j==2:
    for side in (-1,1):
     t.box(s*(u+.004)-.012,s*(u+.004)+.012,.076*side,(v-.009)*side,y,a-.008,mat)
    t.box(s*(u+.004)-.012,s*(u+.004)+.012,-.08,.08,a-.038,a-.008,mat)
   else:t.box(s*(u+.004)-.012,s*(u+.004)+.012,-v,v,y,y+(a-.044)/3-.015,mat)
   if i==1:perno(t,s*(u-.034),-v-.013,y+.032,.009)
 if cerrada:
  for j in range(4):t.box(-u,u,-v+j*d/4,-v+(j+1)*d/4-.005,a,a+.027,mat)
def banco(m,tag,x,z,g=0.,L=1.84,asiento='maderaK',roto=False):
 i=m.lod;f=arranque(m,tag,x,z,g);u=L/2
 f.box(-u,u,-.212,.221,.393,.47,None,'wood')
 for lado in (-1,1):
  a=(u-.218)*lado
  for b in (-.162,.166):
   f.box(a-.041,a+.041,b-.04,b+.04,nivel(f,a,b)-.091,.39,'hierroK','iron',True)
   if i<3:f.box(a-.076,a+.076,b-.068,b+.068,nivel(f,a,b)-.079,nivel(f,a,b)+.047,'sillarK')
  f.box(a-.052,a+.052,-.212,.223,.348,.417,'verdeK',None,True)
  f.beam((a,.163,.41),(a,.321,.956),.048,.043,'hierroK',phys='iron',shade=True)
 if i<=2:
  for j in range(4):
   z0=-.22+j*.114
   f.box(-u+(.11 if j==0 and roto else 0),u,z0,z0+.103,.411,.468,asiento,None,True)
   if i==1:
    for a in [u-.218,.218-u]:f.tube((a,z0+.044,.465),(a,z0+.044,.474),.011,'hierroK',5)
  for j in range(2):
   z0=.201+j*.047
   f.beam((.13 if roto and j else -u,z0,.663+j*.15),(u,z0,.663+j*.15),.049,.135,asiento,shade=True)
   if roto and j:f.beam((-u,z0,.813),(-u+.234,z0-.016,.802),.049,.126,'colaK')
 else:
  f.box(-u,u,-.212,.221,.409,.47,asiento)
  f.box(-u,u,.206,.271,.592,.76 if roto else .894,asiento)
 f.box(-u,u,.196,.275,.594,.74 if roto else .86,None,'wood')
 return f
def cuerda(f,p,q,flecha,r=.013,t='colaK',n=9):
 i=f.m.lod;n=max(2,n//i)
 def a(u):return np.array(p)*(1-u)+np.array(q)*u-[0.,0.,flecha*4.*u*(1.-u)]
 for j in range(n):
  f.tube(a(j/n),a((j+1)/n),r,t,6 if i==1 else 4,close=False)
 return a
def aro(f,x,z,h,r,ancho,tex='hierroK',vertical=True,n=18):
 i=f.m.lod;n=max(7,n//i)
 def p(a):
  if vertical:return [x+r*cos(a),z,h+r*sin(a)]
  return [x+r*cos(a),z+r*sin(a),h]
 for j in range(n):f.tube(p((j-.036)*2*pi/n),p((j+1.036)*2*pi/n),ancho,tex,6 if i==1 else 4,close=False)
def piedra(m,x,z,a,b,h,g,tex='sillarK',sol=False):
 f=arranque(m,'Piedra de borde',x,z,g)
 j=m.lod
 if j>2 and h<.136:return
 # Una corona erosionada, irregular en planta y en altura. La colisión se reserva para los bloques grandes.
 n=7 if j==1 else 5
 o=np.arange(n)*2*pi/n
 fase=x*5+z*13
 k=1.+.085*np.sin(o*2.+fase)+.08*np.cos(o*3.+fase)
 p=np.c_[a*k*np.cos(o),b*k*np.sin(o),np.full(n,-max(.18,h*.76))]
 q=p*np.array([.92,.88,0])+np.c_[0.*o,0.*o,h*(.58+.18*np.sin(o*2.+fase))]
 v=q*np.array([.51,.59,0])+[.083*a,-.09*b,h*.945]
 for l in range(n):
  r=(l+1)%n;normal=f.u*cos(o[l])+f.v*sin(o[l])
  for s,t in ((p,q),(q,v)):
   for tri in [[s[l],s[r],t[r]],[s[l],t[r],t[l]]]:m.face(f.p(tri),tex,normal)
  m.face(f.p([v[l],v[r],[0.,0.,h]]),tex,ARRIBA)
 if sol or h>.21:f.box(-a*.763,a*.763,-b*.768,b*.768,-.14,h*.85,None,'concrete',True)
def grava(m,zonas,tono='sillarK'):
 r=np.random.default_rng(m.l.i*1603)
 for x,z,d,n in zonas:
  for j in range(n):
   dx,dz=r.uniform(-d,d,2);a=r.uniform(.055,.185)
   if (m.lod==2 and a<.11)or m.lod>=3:continue
   piedra(m,x+dx,z+dz,a,a*r.uniform(.58,.93),a*r.uniform(.32,.68),r.uniform(-55,55),tono)
def tarima(m,x,z,w,d,g,mat='colaK',n=7,alto=.028):
 # Tablas embutidas en la arena. Ajuste independiente de los dos extremos.
 f=arranque(m,'Pisada de tablones',x,z,g)
 if m.lod==4:return
 n=n if m.lod<3 else max(3,n//2)
 rng=np.random.default_rng(413+m.l.i)
 for j in range(n):
  a=z0=(j+.5)*d/n-d/2
  a,b=-w/2+rng.uniform(-.041,.044),w/2+rng.uniform(-.045,.071)
  y1,y2=nivel(f,a,z0),nivel(f,b,z0)
  f.beam((a,z0,y1+alto-.036),(b,z0,y2+alto-.036),d/n-.013,.072,mat if j%5!=1 else 'maderaK')
  if m.lod==1:
   for u in (-w*.38,w*.38):
    y=y1+(u-a)*(y2-y1)/(b-a)+alto
    f.tube((u,z0,y-.006),(u,z0,y+.004),.008,'hierroK',5)
