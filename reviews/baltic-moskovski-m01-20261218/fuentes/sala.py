"""Molduras interiores, reloj suspendido, lámparas y suelo de la sala de espera."""
from cubiertas import *
def interiores(m):
 l=m.lod
 if l>3:return
 yeseria(m)
 mosaico(m)
 if l<=2:
  suspendido(m)
  luces(m)
def cenefa(m,a,b,an):
 u=unit(coords(b)-coords(a))
 v=cross(Z,u)*an*.5
 h=coords([0,0,PISO])
 k=h+coords([a[0],a[1],0]);j=h+coords([b[0],b[1],0])
 s=np.linalg.norm(j-k)/1.28
 m.face([k-v,j-v,j+v,k+v],'mosaico',Z,coords([[0,1914],[s*2048,1914],[s*2048,1798],[0,1798]])/2048)
def mosaico(m):
 m.group='Vestíbulo · cenefa'
 # Los filetes quedan embutidos en huecos recortados en el damero.
 def azulejo(a,b,c,d):
  m.face([[a,c,PISO],[b,c,PISO],[b,d,PISO],[a,d,PISO]],'dameros',Z)
 def marco(x,X,y,Y,p,q,v,V):
  t=.208
  # Baldosas del borde exterior y del campo central.
  azulejo(x,X,y,v);azulejo(x,X,V,Y)
  azulejo(x,p,v,V);azulejo(q,X,v,V)
  azulejo(p+t,q-t,v+t,V-t)
  cenefa(m,[p,v+t/2,0],[q,v+t/2,0],t)
  cenefa(m,[q,V-t/2,0],[p,V-t/2,0],t)
  cenefa(m,[p+t/2,V-t,0],[p+t/2,v+t,0],t)
  cenefa(m,[q-t/2,v+t,0],[q-t/2,V-t,0],t)
 marco(-LARGO,-NAVE,ALA,NORTE,-17.565,-7.246,-4.785,5.125)
 marco(-NAVE,NAVE,SUR,NORTE,-4.973,4.981,-5.195,5.121)
def yeseria(m):
 m.group='Vestíbulo · yesería y bóvedas'
 l=m.lod
 for s in (-1,1):
  # Friso interior y gola a la altura de imposta.
  y=s*6.14
  m.box([-5.845,y,7.119],[5.846,y-.176*s,7.315],'marfil')
  m.box([-5.804,y,8.668],[5.83,y-.277*s,8.88],'marfil')
  if l<=2:
   m.box([-5.80,y,7.314],[5.83,y-.104*s,7.397],'marfil')
   m.box([-5.827,y,8.529],[5.833,y-.13*s,8.67],'marfil')
   for p in (-1.94,1.94):
    m.box([p-.183,y,4.921],[p+.183,y-.091*s,5.219],'marfil')
    m.box([p-.293,y,5.219],[p+.293,y-.221*s,5.351],'marfil')
  for x,X in [(-5.84,-1.49),(1.49,5.84)] if s<0 else [(-5.806,5.84)]:
   m.box([x,y,.054],[X,y-.042*s,.249],'roble')
  x=s*(5.807 if s<0 else 5.84)
  m.box([x,-6.14,8.597],[x-.256*s,6.14,8.868],'marfil')
  m.box([x,-6.137,7.14],[x-.135*s,6.137,7.33],'marfil')
  if l<=2:
   for y in (-3.19,.004,3.19):m.box([x,-.113+y,7.331],[x-.122*s,y+.113,8.626],'marfil')
 for x in (-5.652,-1.94,1.94,5.652):
  f=Frame(m,[x+.087,0,0],V)
  r=3.146
  for s,a in [(1,0),(-1,pi/2)]:
   n=7 if l==1 else 5
   f.ribbon(2.864*s,5.323,r,r+.224,-.027,.192,'marfil',n,a,a+pi/2)
   f.ribbon(2.864*s,5.323,r,r+.224,.192,0,'marfil',n,a,a+pi/2,edge=False,side=1)
   if abs(x)>5:
    f.box(5.94*s,6.14*s,-.043,.226,4.96,5.39,'marfil')
  f.box(-2.87,2.87,-.028,.193,8.467,8.873,'marfil')
  if l==1:f.box(-2.88,2.88,-.064,-.027,8.505,8.562,'marfil')
 for y in (-3.386,.0,3.386):m.box([-5.776,y-.088,8.725],[5.78,y+.088,8.87],'marfil')
 # Casetones y zócalos de la galería oeste.
 for y in (ALA+MURO,NORTE-MURO):
  m.box([-18.167,y,5.493],[-6.141,y-.271*np.sign(y),5.788],'marfil')
  m.box([-18.16,y,.067],[-6.159,y-.043*np.sign(y),.248],'roble')
  if l==1:m.box([-18.167,y,5.401],[-6.15,y-.148*np.sign(y),5.493],'marfil')
 for x in (-18.1,-15.146,-12.35,-9.554,-6.323):
  m.box([x-.088,ALA+.31,5.576],[x+.088,6.16,5.78],'marfil')
 for y in (-2.98,.219,3.42):
  m.box([-18.148,y-.07,5.651],[-6.191,y+.07,5.757],'marfil')
 for y,Y in [(-5.51,3.495),(6.084,6.16)]:
  m.box([-18.158,y,.056],[-18.098,Y,.219],'roble')
 m.box([5.795,-6.146,.053],[5.854,6.146,.229],'roble')
def suspendido(m):
 l=m.lod;m.group='Reloj de sala · 18 h 12'
 u=unit([.35,-.937,0])
 f=Frame(m,[-.213,.252,4.642],u)
 for x in (-.268,.268):
  f.box(x-.015,x+.015,-.015,.015,.498,4.212,'hierro')
  f.box(x-.037,x+.037,-.061,.061,.469,.558,'bronce')
 f.box(-.416,.416,-.074,.074,.457,.504,'hierro')
 n=18 if l==1 else 12
 f.tube([0,-.116,0],[0,.116,0],.512,'pino',n,close=False)
 for a in (0,pi):
  g=f.sub(a=a)
  g.circle(0,0,.49,-.116,'hora',n)
  g.ribbon(0,0,.463,.513,-.148,-.115,'bronce',n,0,2*pi)
 if l==1:f.box(-.322,.322,-.106,.106,-.40,.41,None,'metalplate')
def lampara(m,x,y,h,z,r):
 n=7 if m.lod==1 else 5
 m.box([x-.014,y-.014,z+.036],[x+.014,y+.014,h],'carbon')
 if m.lod==1:
  m.tube([x,y,h-.074],[x,y,h+.011],r*.29,'hierro',n,r*.58,False)
  m.tube([x,y,z+.03],[x,y,z+.142],r*.39,'bronce',n,r*.21,False)
 for a,b,w,q,c in [(0,.36,1,.48,'pino'),(-.11,0,1.036,1.,'bronce'),(-.53,-.11,.78,.97,'lino'),(-.87,-.53,.1,.78,'lino')]:
  m.tube([x,y,z+a*r],[x,y,z+b*r],w*r,c,n,q*r,False)
 if m.lod==1:m.tube([x,y,z-.97*r],[x,y,z-.87*r],.11*r,'carbon',n,close=False)
def luces(m):
 m.group='Iluminación · opalinas'
 for x,y,z in [(-3.82,-2.59,5.608),(-3.82,3.386,5.599),(3.82,3.386,5.581),(3.82,-2.59,5.588)]:
  lampara(m,x,y,8.868,z,.267)
 for x,y in [(-15.148,.219),(-9.554,.219)]:lampara(m,x,y,5.71,3.719,.237)
