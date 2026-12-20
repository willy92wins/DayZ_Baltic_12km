"""Último nivel. Conserva los dos huecos, las cornisas, el ritmo de ventanas y la silueta."""
from cubiertas import *
def lejano(m):
 assert m.lod==5
 m.group='Nave · lejana'
 def paramento(f,a,b,z,h,tex='revoco'):
  f.panel(a,b,z,h,0,tex)
  f.panel(a,b,z,h,0,'vestibulo',1)
 def pared_baja(f,a,b,apertura=None):
  if apertura:
   x,X=apertura
   for u,v in [(a,x),(X,b)]:paramento(f,u,v,-.34,COTA)
   paramento(f,x,X,3.214,COTA)
  else:paramento(f,a,b,-.34,COTA)
  f.panel(a,b,5.48,5.932,-.09,'marfil')
 def marco(f,x):
  f.panel(x-.82,x+.82,1.116,4.087,-.056,'marfil')
  f.panel(x-.699,x+.699,1.217,3.973,-.086,'persiana')
 for back in (False,True):
  f=Frame(m,[0,NORTE,0],-U)if back else Frame(m,[0,SUR,0])
  if back:paramento(f,-NAVE,NAVE,-.35,HALL)
  else:
   paramento(f,-NAVE,-1.425,-.35,HALL);paramento(f,1.425,NAVE,-.35,HALL)
   paramento(f,-1.425,1.425,3.28,HALL)
  for j in (-1,0,1):
   x=BAHIA*j
   a=1.145 if j or back else 3.28
   f.panel(x-1.42,x+1.42,a,5.248,-.07,'opaco')
   f.circle(x,5.248,1.42,-.07,'opaco',5,b=pi)
   f.ribbon(x,5.248,1.413,1.65,-.123,-.01,'marfil',5,0,pi,False)
  for x in (-5.893,-1.94,1.94,5.893):f.panel(x-.261,x+.261,-.19,7.23,-.132,'marfil')
  f.panel(-5.178,5.178,7.49,8.314,-.062,'estacion')
  f.panel(-6.19,6.19,8.884,9.393,-.086,'marfil')
  f.panel(-6.01,6.01,9.293,10.38,.05,'revoco')
  for s in (-1,1):
   W=(LARGO-NAVE)/2
   ff=f.sub(s*(LARGO+NAVE)/2,0 if back else ALA-SUR)
   pared_baja(ff,-W,W)
   for x in (-4.194,-1.398,1.398,4.194):marco(ff,x)
 for s in (-1,1):
  f=Frame(m,[LARGO*s,0,0],V*s)
  if s<0:
   pared_baja(f,-NORTE,-ALA,(-6.05,-3.55))
   f.panel(-6.116,-3.45,3.326,3.908,-.06,'nombre')
   for x in (-1.69,1.295,4.28):marco(f,x)
  else:
   pared_baja(f,ALA,NORTE)
   for x in (-3.75,0.,3.75):marco(f,x)
  ff=Frame(m,[NAVE*s,0,0],V*s)
  if s==-1:
   paramento(ff,SUR,-ALA,5.65,HALL);paramento(ff,-ALA,NORTE,-.34,HALL)
  else:paramento(ff,SUR,NORTE,-.34,HALL)
  ff.panel(-6.5,6.5,8.83,9.398,-.088,'marfil')
  ala(m,s)
 m.box([-NAVE,SUR,8.871],[NAVE,NORTE,HALL],['boveda','zinc',None,None,None,None])
 m.box([-LARGO,ALA,-.14],[NAVE,NORTE,PISO],[None,'dameros',None,None,None,None])
 m.box([-NAVE,SUR,-.14],[NAVE,ALA,PISO],[None,'dameros',None,None,None,None])
 m.group='Torre · lejana'
 m.box([-2.14,CY-2.14,9.31],[2.14,CY+2.14,14.57],'revoco')
 m.box([-2.28,CY-2.28,14.57],[2.28,CY+2.28,14.86],'marfil')
 for j,f in enumerate(cuatro(m,2.14)):esfera(f,0,12.437,1.267,-.039,10,j==0)
 chapitel(m,0,CY,14.81,16.98,2.35,.124,'zinc',cerrar=True)
 m.box([-.037,CY-.037,16.96],[.037,CY+.037,18.384],'hierro')
 m.group='Marquesina · lejana'
 m.box([-8.5,-8.389,3.951],[8.5,ALA,4.134],'pino')
