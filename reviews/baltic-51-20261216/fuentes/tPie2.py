from tRelieve import *
import sBrazos
from curso25 import cv,un
from sBLecho import local
from scipy.interpolate import PchipInterpolator
def rampa(tol,k='ZS',a=.649,b=3.38,es=.081,rec=1.89):
 d,X,Z,W,G,J,U,T0,wet,real,s,lv,sd,F,x,z,blur=baseT(k,es)
 c,L,y,r=sBrazos.ruta('Z')
 Q=np.c_[X.ravel(),Z.ravel()]
 along,t,axis,rad,sw,extra=local('Z',Q)
 if k=='ZS':
  s0=14.21
  a0=a+(1.54-a)*fade(abs(t-s0)/b)
  shape=1.-fade((np.abs(along-s0)-3.03)/1.764)
 else:
  s0=40.65
  a0=PchipInterpolator([-6.,-3.,-1.6,0.,1.43,3.8,6.],[1.56,1.08,.823,a,.833,1.195,1.58])(np.clip(t-s0,-6,6))
  shape=(1.-fade((along-s0-.705)/(rec-.705)))*fade((along-s0+3.82)/1.86)
 dist=(-sw-a0).reshape(X.shape)
 shape=shape.reshape(X.shape)
 # Regla de transición continua en el borde y en la parte sumergida.
 rel=dist
 beta=.348 if k=='ZS'else .353
 hu=y(t).reshape(X.shape)-.006+beta*np.minimum(rel,0.)+.194*np.maximum(rel,0.)+.036*(1.-np.exp(-np.maximum(0.,rel)*4.))
 reach=fade((rel+.836)/.52)*(1.-fade((rel-.26)/.745))
 shape*=reach
 scope=1.-fade((np.hypot(x,z)-2.21)/1.36)
 g0=F-.094+(hu-F+.094)*shape*scope
 B=np.maximum(blur(g0,.111),g0-.012)
 h0=np.maximum(B,blur(np.maximum(g0,F),.192)-.003)
 H=B+fade((dist+.27)/.505)*shape*scope*(h0-B)
 # Suavizar el apoyo bajo el agua al pie del recrecido sin abombar el eje.
 R0=H
 J=R0
 for n in range(9):
  hand=np.pad(J,1,mode='edge')
  hand=np.lib.stride_tricks.sliding_window_view(hand,(3,3))
  ring=np.hypot(*np.mgrid[-1:2,-1:2])
  J=np.max(hand-tol*s*ring,axis=(-2,-1))
 bed=fade((lv-J-.064)/.069)
 H=np.maximum(H,F-.076+np.maximum(0,J-F+.076)*bed*(1.-fade((np.hypot(x,z)-2.84)/1.07)))
 t=simplificaP(d,H)
 return t[abs(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,1])>1.e-7]
def prueba(t):
 from sBLecho import nuevos,orillas
 parts={i:comp(i)for i in nuevos['Z']+orillas['Z']}
 i=16830680;g,w,r,u=parts[i];parts[i]=np.vstack([g,t]),w,np.vstack([r,t]),u
 return prueba_rapida('Z',parts)

from tTalud import corte
if __name__=='__main__':
 cambios()
 for tol in [.385,.437,.49,.332]:
  t=rampa(tol,'ZS',.676,5.88)
  print(tol,len(t),calcular('ZS',t));prueba(t)
