"""Comparar explanadas existentes sin rellenar ríos ni desplazar vegetación."""
from diez20 import *
# Centro deseado, tolerancia X/Z, orientación del frente -Z, semiejes del conjunto, radio libre por delante.
LIMITES={
 7:(7553.35,11080.,1.8,11.,81.,1.65,.42,1.12),
 8:(1896.9,7347.,6.,6.,134.,1.38,.67,1.25),
 9:(1140.,7003.,17.,7.5,194.,2.45,1.45,2.52),
 10:(10247.,7847.,7.2,9.,-130.,1.75,.46,1.66),
 11:(8130.,8088.,16.,11.,23.,3.59,3.54,1.81),
 12:(2553.,4757.,8.4,5.25,-28.,2.34,1.83,1.65),
 13:(8444.7,6187.,7.2,4.7,154.,.75,.46,1.04),
 14:(5646.,4517.,13.,8.,175.,1.34,.9,1.32),
 15:(4777.25,5381.,13.,31.,-118.,2.08,1.34,1.55),
 16:(11443.,2025.,13.,7.5,-47.,2.12,1.34,1.54)}
DIST={7:2.,8:6.4,9:5.7,10:5.1,11:11.,12:8.7,13:2.,14:5.1,15:15.,16:11.}
def evalua(i,dx=.5):
 k=str(i);x,z,rx,rz,a,w,b,delante=LIMITES[i]
 pts=np.stack(np.meshgrid(np.arange(-rx,rx+.01,dx),np.arange(-rz,rz+.01,dx)),2).reshape(-1,2)+[x,z]
 R=giro(a)
 rad=np.hypot(w,b)
 u=sh.points(pts);ok=np.ones(len(pts),bool)
 red=trozos(k,110)
 marginada=np.full(len(pts),99.)
 for nm,v in red.items():
  if v.is_empty:continue
  t=sh.distance(v,u)
  marginada=np.minimum(marginada,t)
  ok&=(t>=dict(caminos=1.81,pistas=2.49,principales=6.9,carreteras=5.86,tren=7.8,playa=2.,senderos=1.66)[nm]+(rad if nm!='caminos'else b))
 ix,q=nodos(x,z,110.)
 aq=q[np.logical_or.reduce([v[ix]for v in limites().values()])]
 ds=np.full(len(pts),100.)if not len(aq)else cKDTree(aq).query(pts)[0]
 ok&=(ds>4.+rad)
 ok&=(np.linalg.norm(pts-np.asarray(CENT[k]),axis=1)>DIST[i])
 pts=pts[ok];ds=ds[ok];md=marginada[ok]
 free=np.full(len(pts),99.)
 for o in vecinos(k,85):
  if o['model']not in GR:continue
  s=GR[o['model']];r=np.linalg.norm(o['matrix'][:3])*s['copa']
  xz=(raiz(o)[::2]-pts)@R.T
  dist=np.linalg.norm(np.maximum(abs(xz+[0.,delante*.5])-[w,b+.5*delante],0.),axis=1)
  free=np.minimum(free,dist-np.clip(r,.61,3.64))
 ix=free>.13
 pts=pts[ix];ds=ds[ix];md=md[ix];free=free[ix]
 if not len(pts):print(i,'sin candidatos');return
 sq=np.stack(np.meshgrid(np.linspace(-w,w,7),np.linspace(-b,b,7)),2).reshape(-1,2)
 y=cot(pts[:,None]+(sq@R)[None])
 X=np.c_[sq,np.ones(len(sq))]
 B=np.linalg.lstsq(X,y.T,rcond=None)[0];res=np.ptp(y.T-X@B,axis=0)
 slope=np.hypot(*B[:2])
 ajuste=np.hypot(*((pts-[x,z])/[rx,rz]).T)
 score=ajuste+.24*np.maximum(0,1.2-free)+27*slope+res*90
 if i in (8,9,15):score+=.092*np.maximum(0,ds-9.)+15*np.maximum(0,1.95-y.min(1))
 if i in (11,12,16):score+=.15*np.maximum(0,13-np.linalg.norm(pts-CENT[k],axis=1))
 if i in (7,13):score+=.25*np.maximum(0,md-4.3)
 if i==12:score+=.12*np.maximum(0,12.-np.linalg.norm(pts-CENT[k],axis=1))
 sel=[]
 for j in score.argsort():
  if any(np.linalg.norm(pts[o]-pts[j])<2.78 for o in sel):continue
  sel.append(j)
  if len(sel)==4:break
 print(i,len(pts),'x z cota inclinación% ajusteMM flora agua camino')
 for j in sel:print(' ',*np.round([*pts[j],B[2,j],100*slope[j],1000*res[j],free[j],ds[j],md[j]],2))
if __name__=='__main__':
 for i in ZP:evalua(i)
