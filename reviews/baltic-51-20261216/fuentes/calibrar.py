from nuevo51 import *
import arco_firme as moderno
import curvas as medio
import arcos as primero
from alisar import sizes
from aprecia import evaluar2
# Fuerza del alisado, distancia máxima al borde, retirada y paso de las caras.
confs=[
 (0,.87,.79,-.116,1.05),(1,1.10,.96,-.154,1.16),(0,1.40,1.3,-.081,1.15),
 (0,.75,.88,-.061,1.23),(1,.82,.75,-.126,1.02),(1,1.02,1.25,-.138,1.19),
 (1,1.50,1.42,-.128,1.25),(1,1.78,1.62,-.159,1.26),(1,.95,1.12,-.066,1.12),
 (1,1.36,1.,0.,1.14),(0,1.,.80,-.055,1.11),(0,1.13,.97,-.012,1.15),
 (2,1.00,1.,.0,1.13),(2,1.20,1.16,-.062,1.1),(2,1.5,1.25,-.081,1.16)]
def topo(k,st):
 aplicar()
 return region(k,st,obtain=basenueva)
def score(k,d,t):
 x,z,r,s,b,i=tramos[k];st=d['step']
 ag=moderno.raster(t,x,z,st,len(d['x']))if t is not None else -90.
 stats=[];allg=0.;ok=True
 for mode,w,h in [(0,'w','h'),(1,'u','j')]:
  wet=d[w]>d[h]+.008
  g=np.maximum(d[h],ag)
  new=d[w]>g+.008
  change=(wet&~new)
  h0=(d[w]-d[h])
  w1=ndi.label(new)
  areas=np.bincount(w1[0].ravel())[1:]*st*st
  if t is not None:
   # Ningún brazo que entre en el círculo puede salir partido en dos.
   w0=ndi.label(wet)
   for e in range(1,w0[1]+1):
    q=w0[0]==e
    if q.sum()*st*st<.16:continue
    splits=np.bincount(w1[0][q])[1:]*st*st
    if np.sum(splits>.18)>1 or np.max(splits,initial=0.)<.6*q.sum()*st*st:ok=False
   # Un canal que ya tenía un interior despejado debe seguir fluyendo.
   for r0,r1 in [(.57,.30),(.90,.57)]:
    w0=ndi.label(edt(wet)*st>=r0);w1=ndi.label(edt(new)*st>=r1)
    for e in range(1,w0[1]+1):
     q=w0[0]==e
     if q.sum()*st*st<2.:continue
     splits=np.bincount(w1[0][q])[1:]*st*st
     if np.sum(splits>.25)>1 or np.max(splits,initial=0.)<.42*q.sum()*st*st:ok=False
  pp=[];g2=0.
  for side,cap,wt in [(1.15,30.,1.0),(2.7,47.,.47)]:
   allp=peaks(d,new,[x,z],r,side)
   a=allp[1]
   high=float(a.max(initial=0.))
   g2+=(high*.72+float(np.clip(a-cap,0,None).sum())*.09+int((a>cap).sum())*.4)*wt
   pp+=[round(high,1),int((a>cap).sum())]
  cut=round(float(change.sum()*st*st),2)
  area=round(float(wet.sum()*st*st),2)
  edge=new&~ndi.binary_erosion(new)&(np.hypot(d['x']-x,d['z']-z)<r)
  hard=round(float((edge&(d[w]-g>.125)).sum()*st),2)
  g2+=cut*.58+hard*12.
  allg+=g2*(1 if not mode else .19)
  stats.append([*pp,cut,area,hard])
 n=0 if t is None else len(t)
 if i in (16820633,16830419,16824012,16820890,16830688) and n>({16820633:2460,16830419:1900,16824012:2045,16820890:1995,16830688:1810}[i]):ok=False
 if n>3580:ok=False
 return dict(p=round(allg+.0015*n,3),ok=bool(ok),f=n,v=stats[0],r=stats[1])
def fabricar(k,d,param,custom=None):
 m,freq,trim,extra,propor=param
 algo=[medio,moderno,primero][m]
 y=algo.field(k,d,extra,trim,freq)
 if custom:y=custom(k,d,y)
 return moderno.fabricar(k,d,y,propor)
def search(k,root):
 d=topo(k,.101)
 qs=score(k,d,None)
 keep=None;top=1.e7
 acc={}
 for j,p in enumerate(confs):
  try:t=fabricar(k,d,p)
  except AssertionError:continue
  q=score(k,d,t)
  acc[str(j)]=q
  if q['ok'] and q['p']<top:top=q['p'];keep=j
 info=dict(antes=qs,mejor=keep,opciones=acc)
 save(root/(k+'.json'),info)
 print(k,keep,qs['p'],top,acc.get(str(keep),{}).get('v'),flush=True)
if __name__=='__main__':
 root=D/sys.argv[1];root.mkdir(exist_ok=True)
 for k in list(tramos)[int(sys.argv[2])::int(sys.argv[3])]:
  search(k,root)
