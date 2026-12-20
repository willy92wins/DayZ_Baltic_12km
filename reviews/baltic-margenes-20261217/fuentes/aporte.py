from tierraX import *
from trias import points,add_mesh,setbounds
import gc
# Centros de los remansos medidos desde las dos vistas. Dispersión de arena y vegetación
# sobre el talud nativo, con ondulación continua en coordenadas mundiales.
parches={
 'Codo':(16830680,'ZT',.100,[(1407.4,1114.73,1.30,2.48,-.31),(1407.21,1113.52,1.48,1.46,.11),(1406.97,1116.02,1.18,1.67,.43)]),
 'Union':(16830688,'ZB',.100,[(1430.63,1151.07,1.53,1.98,-.38),(1430.08,1148.88,1.34,2.57,-.16),(1429.67,1147.,1.02,1.86,.19)]),
 'Lado':(16830688,'ZHEL',.100,[(1425.96,1150.66,1.01,1.77,.22),(1426.14,1149.65,1.24,1.85,.29)]),
 'Entrante':(16826258,'KUREYA',.075,[(5874.13,1237.26,1.03,1.98,.14),(5873.59,1236.71,1.77,.72,-.06),(5874.65,1236.61,.80,1.17,.06)]),
 'Playa':(16827273,'SABA',.125,[(5968.64,4490.54,2.71,1.23,-.27),(5971.87,4489.86,3.54,.96,-.29),(5975.44,4489.19,2.75,.92,-.13),(5976.8,4488.95,1.41,.84,-.23)])}
focos={k:[i for i,v in parches.items()if v[0]==k]for k in sorted({s[0]for s in parches.values()})}
def region(n,X,Z):
 parts=parches[n][3]
 y=np.zeros_like(X)
 for x,z,a,b,ang in parts:
  c,s=np.cos(ang),np.sin(ang)
  u=(X-x)*c+(Z-z)*s
  v=(Z-z)*c-(X-x)*s
  d=np.hypot(u/a,v/b)
  y=np.maximum(y,1.-d)
 # Fragmentos pequeños siguiendo la misma orilla. Dejar bordes desiguales sin dientes.
 p,t=oleos(X,Z)
 r=.43*np.sin(3.21*X+.91*Z)+.31*np.cos(1.47*Z-4.9*X)+.26*np.sin(2.23*X-4.2*Z)
 return np.where(y>0,y-.123+.076*p+.063*t+.091*r,-.19)
@lru_cache(2)
def conjunto(n):
 i,tag,step,parts=parches[n]
 p=np.array([t[:2]for t in parts])
 x,z=p.mean(0)
 L=max(abs(t[0]-x)+abs(t[1]-z)+max(t[2:4]) for t in parts)*2+3.1
 d=mesa(x,z,L,2*int(np.ceil(L/.055))+1)
 return {k:d[k] for k in ('x','z','n','st','h','road','terra','w','g','dist','wet','rocks','pw')}
def uv(tag,pts):
 r=reg[tag];a,b=r['centro']
 u0=pts/[4.8,-4.8]-np.round(np.array([a,b])/[4.8,-4.8])
 v=(pts-[a,b])/[r['lado'],-r['lado']]+.5
 assert v.min()>.012 and v.max()<.988,(tag,v.min(),v.max())
 return u0,(r['esquina']+v*672.)/4096.
def costra(n):
 # La cuadrícula fina respeta exactamente la diagonal y todos los nudos de 6 m.
 # La capa se entierra antes de las aristas exteriores y del contacto con el agua.
 i,tag,step,parts=parches[n]
 d=conjunto(n)
 xx=[a for a,b,*_ in parts];zz=[b for a,b,*_ in parts]
 pad=max(max(r[2:4])for r in parts)+.34
 a=np.arange(np.floor((min(xx)-pad)/step),np.ceil((max(xx)+pad)/step)+1)*step
 b=np.arange(np.floor((min(zz)-pad)/step),np.ceil((max(zz)+pad)/step)+1)*step
 X,Z=np.meshgrid(a,b[::-1]);Y=alturas(X,Z)
 m=region(n,X,Z)
 s,t=oleos(X,Z)
 wet=tomar(d,'wet',X,Z,0)
 top=tomar(d,'h',X,Z)
 W=tomar(d,'w',X,Z)
 R=tomar(d,'pw',X,Z)
 visible=tomar(d,'dist',X,Z)
 # Un punto de contacto visible o físico nunca recibe una elevación nueva.
 # Incluir sólo el fondo bien sumergido y la parte seca a más de un paso de la orilla.
 ok=(~wet)&(visible>step*1.52)
 safe=ndi.minimum_filter(np.maximum(W,R)-Y,size=3)>.049
 ok|=safe&wet
 ok&=(top-Y)<.068
 offset=(.025+.0037*s+.0026*t)*fade((m+.073)/.176)-.0085
 offset=np.where(ok,offset,-.011)
 y=Y+offset
 r=np.arange(X.size).reshape(X.shape)[:-1,:-1].ravel()
 N=X.shape[1];t=np.vstack([np.c_[r,r+1,r+1+N],np.c_[r,r+1+N,r+N]])
 # El recorte siempre se cierra debajo del terreno de origen.
 t=t[np.max(offset.ravel()[t],axis=1)>0.]
 assert len(t)
 p,idx=np.unique(t.ravel(),return_inverse=True)
 g=np.c_[X.ravel()[p],y.ravel()[p],Z.ravel()[p]]
 idx=idx.reshape(-1,3)
 e=np.sort(np.vstack((idx[:,[0,1]],idx[:,[0,2]],idx[:,[1,2]])),axis=1)
 j,c=np.unique(e,axis=0,return_counts=True)
 assert c.max()==2 and offset.ravel()[p[np.unique(j[c==1])]].max()<=0.
 assert abs(6./step-round(6./step))<1e-8
 tr=g[idx];test=tr.mean(1)
 y0=alturas(*test[:,::2].T)
 assert np.max(test[:,1]-y0)<.024 and np.min(test[:,1]-y0)>-.013
 return g,idx
def pincel(h,p,n):
 i,tag,step,parts=parches[n]
 g,ix=costra(n)
 a,b=uv(tag,g[:,::2])
 name=mat.replace('.rvmat',('_ribera' if tag=='ZHEL' else '_arena')+'.rvmat')
 start=len(h.facenormals)
 add_mesh(h,g-p,ix,r'dz\water\streambed\data\cp_stream_gravel_co.paa',name.replace('/','\\'),uv=a,uv1=b)
 # Las normales se calculan sobre el talud de apoyo y las zonas de transición con el lecho.
 d=conjunto(n);st=d['st'];base=ndi.gaussian_filter(d['h'],.207/st)
 gz,gx=np.gradient(base,st)
 x,z=g[:,::2].T
 normal=np.c_[tomar(d,gx,x,z),-np.ones(len(g)),-tomar(d,gz,x,z)]
 normal/=np.linalg.norm(normal,axis=1)[:,None]
 assert np.all(normal[:,1]<-.44)
 for pos,u in enumerate(normal):h.facenormals[start+pos]=tuple(u)
 return dict(pieza=i,atlas=tag,caras=len(ix),puntos=len(g),max_altura=float(np.max(g[:,1]-alturas(x,z))),radio=parts)
if __name__=='__main__':
 for n in parches:
  g,t=costra(n);i,k,*_=parches[n]
  uv(k,g[:,::2])
  print(n,len(t),g.min(0).round(2).tolist(),g.max(0).round(2).tolist())
