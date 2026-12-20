from tRelieve import *
import sBrazos
from curso25 import cv,un
from sBLecho import local
from scipy.interpolate import PchipInterpolator
def z_rama(k='ZS',a=.649,b=3.38,es=.081,rec=1.89):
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
 t=simplificaP(d,H)
 return t[abs(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,1])>1.e-7]
def prueba(t):
 from sBLecho import nuevos,orillas
 parts={i:comp(i)for i in nuevos['Z']+orillas['Z']}
 i=16830680;g,w,r,u=parts[i];parts[i]=np.vstack([g,t]),w,np.vstack([r,t]),u
 return prueba_rapida('Z',parts)
if __name__=='__main__':
 cambios()
 for a,b,rec in [(.682,5.08,1.9),(.676,5.88,1.9),(.716,6.35,1.9),(.856,3.,1.68),(.84,3.,1.543)]:
  k='ZS'if b>4 else 'ZT'
  t=z_rama(k,a,b,rec=rec)
  print(k,a,b,rec,len(t),calcular(k,t),flush=True)
  d=estadoT(k,.031);x,z,L=focusT[k]
  ng=raster(t,x,z,d['step'],len(d['x']))
  a0=contours(d,(d['w']>np.maximum(d['h'],ng)+.008),1.08)
  print('pico zona',a0[a0[:,2].argmax()].round(2))
  if k=='ZT' or b==5.88:prueba(t)
