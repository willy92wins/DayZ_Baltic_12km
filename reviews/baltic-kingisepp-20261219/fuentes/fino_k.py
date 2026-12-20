"""Perfiles visibles recortados por bandas. Las tapas a testa no se generan entre tramos."""
import numpy as np
from itertools import pairwise
from math import cos,sin,pi,hypot,sqrt,radians
UP=np.array([0.,0.,1.])
def tramos(m):
 return (16,8,5,4,2)[m.lod-1]
def faja(f,x,X,h,H,r,s,R,S,k,side=-1):
 # Perfil unido de extremo a extremo. r,s son la profundidad y altura de la primera arista.
 vs=[[x,r,h+s],[X,r,H+s],[X,R,H+S],[x,R,h+S]]
 if side:f.face(vs,k,side)
 else:f.m.face(f.p(vs),k,UP if R>r else -UP)
def curva(f,R,h,dh,top,t,rev,prof):
 m=f.m
 if m.lod==1:
  u0=np.linspace(-R,R,9)
  a0=h+dh*(1-(u0/R)**2)
  for (x,X),(u,v) in zip(pairwise(u0),pairwise(a0)):
   f.section([(x,u),(X,v),(X,top),(x,top)],0,prof,None,'bricks',True)
 xs=np.linspace(-R,R,tramos(m)+1);zz=h+dh*(1-(xs/R)**2)
 yeso=t=='ocre';mold='molduraK' if yeso else 'cobreK'
 for j,((x,X),(u,v))in enumerate(zip(pairwise(xs),pairwise(zz))):
  for lado,r,tex in ((-1,0,t),(1,prof,rev)):
   f.face([(x,r,u),(X,r,v),(X,r,top),(x,r,top)],tex,lado)
  faja(f,x,X,u,v,prof,0,0,0,t,0)
  if m.lod>=4:continue
  # Albardilla ligera y guardapolvo biselado. Solo el frente y los cantos expuestos.
  faja(f,x,X,u,v,.002,-.021,-.088,-.021,mold,0)
  faja(f,x,X,u,v,-.088,-.021,-.088,.151,mold)
  if m.lod==1:
   faja(f,x,X,u,v,-.088,.149,-.111,.177,'huesoK'if yeso else'hierroK')
   faja(f,x,X,u,v,-.111,.177,-.104,.206,'sillarK')
   if j and j%2==0:
    b=.0045
    f.face([(x-b,-.0893,u-.019),(x+b,-.0893,u-.019),(x+.014,-.0893,u+.146),(x+.003,-.0893,u+.146)],'colaK')
  faja(f,x,X,u,v,-.104 if m.lod==1 else -.088,.206 if m.lod==1 else .151,.004,.211,mold,0)
 if m.lod<=3:
  q=h+dh
  f.section([(-.104,q-.074),(.104,q-.074),(.157,q+.249),(-.157,q+.249)],-.151,.003,'molduraK' if t=='ocre' else 'sillarK')
def cerco(f,x,X,u,v,r,t):
 a,b=r-.067,r+.067
 for side,y in ((-1,a),(1,b)):faja(f,x,X,u,v,y,-.066,y,.014,t,side)
 faja(f,x,X,u,v,b,-.066,a,-.066,t,0)
 if f.m.lod==1:faja(f,x,X,u,v,a,-.06,a-.007,-.048,'aceroK')
def tela_calle(f):
 m=f.m
 l=m.lod
 # El borde delantero está cosido sobre la barra y el faldón se destensa entre anillas.
 xs=np.linspace(-1.28,1.28,33 if l==1 else 13);ys=np.linspace(0,1,6 if l==1 else 3)
 def borde(x,u):
  t=(x+1.28)/2.56
  seno=sin(pi*t)
  valle=(.093*seno+.015*cos(11.13*x))*sin(pi*u)
  d=.027*sin(x*24.4+u*.851)*(.38+.62*u)
  return [x,.431-1.034*u,2.336-.264*u-valle+d-.025*u*seno]
 from paleta_k import banda_uv
 for j,(a,b)in enumerate(pairwise(xs)):
  for u,v in pairwise(ys):
   p=f.p([borde(a,u),borde(b,u),borde(b,v),borde(a,v)])
   st=banda_uv('lonaK',np.array([a,b,b,a])/4.7+.759,.664*np.array([u,u,v,v]))
   for sg in (-1,1):m.face(p,'lonaK',sg*UP,st)
  def libre(x):
   x0,y,z=borde(x,1)
   return [x0,y-.014-.016*cos(10.47*x),z-.187+.039*cos(19.63*x)+.021*sin(6.11*x)]
  p=f.p([borde(a,1),borde(b,1),libre(b),libre(a)])
  st=banda_uv('lonaK',np.array([a,b,b,a])/4.7+.759,np.array([.67,.67,.992,.992]))
  for sg in (-1,1):m.face(p,'lonaK',sg*f.v,st)
 f.tube((-1.29,-.573,2.042),(1.29,-.573,2.042),.023,'aceroK',7)
 for x in (-1.25,1.25):
  f.tube((x,-.587,2.041),(x,.42,2.305),.021,'aceroK',7)
  f.tube((x,.412,2.22),(x,.412,2.395),.039,'cobreK',8)
