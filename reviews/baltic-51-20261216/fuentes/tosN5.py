from tosN import *
from ribeteN5 import pack
def construir(cap,extent):
 aplicar()
 k='TOS2';d=sitio(k,.047)
 X,Z=d['x'],d['z'];G=d['h'];J=d['j'];F=d['t'];st=d['step']
 W=d['w'];U=d['u']
 wet=(W>G+.008)|(U>J+.008)
 dist=edt(~wet)*st
 sm=lambda q,v:ga(q,v/st)
 x,z,r,s,b,i=areaN[k];L=st*len(X)
 t=overlay(i).copy()
 P=t[:,:,0];Q=t[:,:,2];H=t[:,:,1]
 def a(q,x=P,z=Q):return medio.eval2(d,q,x,z)
 r0=np.hypot((P-10025.15)/4.3,(Q-8637.2)/3.7)
 h0=a(sm(G,.7))
 base=np.maximum(a(F),a(W)+.039)
 # El interior del labio se reduce mirando a la parte seca. Conservar su traza contra el agua.
 alpha=fade((a(dist)-.36)/1.24)*fade((1-r0)/.29)
 H-=alpha*np.clip(H-h0+.042,0,cap)
 print('rebaje',round(float((overlay(i)[:,:,1]-H).max()),3))
 Y=np.maximum(sm(G,.57)+.011,G-.027)
 A=.015*np.cos(1.6*X+Z)+.018*np.sin(1.17*Z-1.6*X)
 uv=np.hypot((X-10024.13)/5.63,(Z-8637.68)/4.54)
 w=fade((1.-uv)/.52)*fade((dist-.132)/.94)
 level=sm(G,.44)*.32+sm(G,1.14)*.68+.021+A
 Y=np.minimum(level,G+extent)
 Y=G+(Y-G)*w-.067*(1.-w)**2-.19*fade(edt(wet)*st/.19)
 q=pack(k,d,Y)
 print('ext',len(q))
 result=np.vstack([t,q])
 def alt(j):
  if j==i:
   g,w,r,u=prim(i)
   return np.vstack([g,result]),w,np.vstack([r,result]),u
  return compiled(j)
 e=scene(x,z,L,len(X),alt,list(extra(x,z,L)))
 for kk,b0 in [('h','w'),('j','u')]:
  yy=e[kk]
  diff=yy-d[kk]
  print(kk,np.round([diff.min(),diff.max()],4),'delta',round(st**2*np.sum((d[b0]>d[kk]+.008)^(e[b0]>yy+.008)),4),'agua',moderno.sizes(d[b0]>d[kk]+.008,st)[:3],moderno.sizes(e[b0]>yy+.008,st)[:3])
  if kk=='j':continue
  for f in (yy,):
   dry=(uv<.83)&(dist>.42)
   rise=np.hypot(*np.gradient(f,st))
   drop=f-sm(f,.52)
   point=np.unravel_index((rise*dry).argmax(),X.shape);print(np.round([X[point],Z[point]],2),np.round(np.percentile(rise[dry],[50,95,99,100]),3),np.round(np.percentile(drop[dry],[0,99,100]),3))
 return result
if __name__=='__main__':
 for j,(cap,ext)in enumerate([(.143,.132),(.08,.106),(.108,.077),(.132,.061)]):np.save(D/('tosv'+str(j)+'.npy'),construir(cap,ext))
