from tRama import *
def nueva(k='SB',a=.074,b=.231,es=.102):
 d,X,Z,W,G,J,U,T0,wet,real,s,lv,sd,F,x,z,blur=baseT(k,es)
 if k=='SB':
  u=z-(.701-1.6*fade((x+1.93)/4.3)+a)
  H=2.442-.004-b*u
  zone=fade((x+3.83)/1.53)*(1.-fade((x-1.35)/1.4))*fade((1.21-abs(u))/.78)
  q=F-.077+(H-F+.077)*zone
  q=np.maximum(q,blur(np.maximum(q,F),.167)-.007-(1.-zone)*.125)
 elif k in ('ZP','ZT','SA'):
  H=blur(F,a)+b
  zone=1.-fade((np.hypot(x,z)-1.21)/1.47)
  q=F-.06+zone*(H-F+.06)
 t=simplificaP(d,q)
 return t[abs(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])[:,1])>1.e-7]
def corte(k,t):
 d=estadoT(k,.031);x,z,L=focusT[k]
 a=raster(t,x,z,d['step'],len(d['x']))
 for i,v in [('h','w'),('j','u')]:
  before=d[i];after=np.maximum(a,before)
  F=before.copy()
  for f in [before,after]:
   A=d[v]>f+.008;B=ndi.label(A)
   dis=ndi.distance_transform_edt(~A)*d['step']
   zone=(np.hypot(d['x']-x,d['z']-z)<2.06)&(dis<1.)
   slope=np.hypot(*np.gradient(f,d['step']))*zone;w=np.unravel_index(slope.argmax(),slope.shape)
   print(i,'slope',np.percentile(slope[zone],[95,99,100]).round(3),np.array([d['x'][w],d['z'][w]]).round(2),'bodies',B[1],end=' ')
  print('delta',round(float((after-F).max()),3))
if __name__=='__main__':
 cambios()
 for k in sys.argv[1:]:
  for a,b in ([(.074,.231),(.108,.256),(.128,.218),(.161,.23)]if k=='SB'else [(.57,.049),(.66,.037),(.83,.053),(.81,.021)]):
   t=nueva(k,a,b)
   print(k,a,b,len(t),calcular(k,t),flush=True)
   if k=='SB' or a==.66:corte(k,t)
   if k=='ZT':prueba(t)
