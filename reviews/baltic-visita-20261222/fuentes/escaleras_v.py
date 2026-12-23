"""Muestreo de apoyo y gálibo a lo largo de los tramos. Las curvas no sustituyen la prueba del jugador."""
from accesos_v import *
import shapely as sh
def segmentar(seq):
 q=[]
 for a,b in zip(seq,seq[1:]):
  q.extend(np.linspace(a,b,1+max(2,round(np.linalg.norm(np.subtract(a,b))/.045)),endpoint=False))
 return A(q+[seq[-1]])
TRAZAS={
 'TO01':[(8.105,3.951,0),(8.105,3.27,0),(8.105,-2.047,3.47),(8.105,-2.85,3.47),(6.09,-2.85,3.47)],
 'KR01':[(-5.596,-1.7,0),(-5.596,-.66,0),(-5.596,4.,3.45),(-5.596,4.846,3.45),(-7.028,4.846,3.45),(-7.028,4.,3.45),(-6.822,-.66,6.9),(-6.765,-1.70,6.9),(-6.105,-1.91,6.9)],
 'SL01':[(8.7,1.53,0),(8.7,.72,0),(8.7,-4.08,3.3),(8.7,-4.68,3.3),(6.891,-4.68,3.3),(6.891,-4.08,3.3),(6.891,-.12,6.36),(6.891,2.426,6.36),(1.128,2.426,6.36)],
 'PU01':[(-10.07,3.906,0),(-10.07,3.27,0),(-10.07,-3.03,3.60),(-10.07,-4.197,3.60),(-8.505,-4.197,3.60),(-8.0,-3.54,3.60),(-6.27,-3.54,3.60)]
}
def altura(v,xy,ref,walk):
 n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
 good=abs(n[:,1])>1.e-8;v=v[good];n=n[good]
 t=sh.STRtree(sh.polygons(v[:,:,::2]))
 i,j=t.query(sh.points(xy),predicate='intersects')
 h=v[j,0,1]-((xy[i]-v[j,0,::2])*n[j,::2]).sum(1)/n[j,1]
 if walk:
  valid=abs(h-ref[i])<.206
  hi=np.full(len(ref),-100.)
  np.maximum.at(hi,i[valid],h[valid]);return hi
 else:
  hi=np.full(len(ref),100.)
  d=h-ref[i];m=d>.245
  np.minimum.at(hi,i[m],d[m]);return hi
def verificar(k):
 pasos=segmentar(TRAZAS[k]);v=parte(k,ROAD);g=parte(k,GEOM)
 rol=[]
 for r in (0.,.24):
  # Bandas transversales. Las dos plantas de los pies pueden apoyarse en peldaños de cotas distintas.
  a=np.gradient(pasos[:,:2],axis=0);der=np.column_stack((-a[:,1],a[:,0],np.zeros(len(a))))
  der/=np.linalg.norm(der,axis=1)[:,None]
  q=np.concatenate([pasos+der*d for d in (np.linspace(-r,r,9)if r else [0])])
  z=altura(v,q[:,:2],q[:,2],True);vac=np.count_nonzero(z<-50)
  dst=altura(g,q[:,:2],z,False);zmin=dst.min()
  idx=np.argmin(dst);a=np.where(z<-50)[0]
  rep=dict(radio=r,muestras=len(q),sin_apoyo=int(vac),techo=zmin,min_en=q[idx],ausencia=q[a[0]] if len(a)else None)
  if not r:rep['salto']=np.abs(np.diff(z)).max()
  print(k,r,len(q),'sin apoyo',vac,'gálibo',round(zmin,3),q[idx].round(3),'primer vacío',q[a[0]].round(3) if len(a)else'-','salto',round(rep.get('salto',0),3),flush=True)
  rol.append(rep)
 save(RES/(k+'-escaleras.json'),dict(odol=read(raiz(k)/'nativo.json')['sha'],traza=TRAZAS[k],muestras=rol))
if __name__=='__main__':
 for k in (sys.argv[1:]or TRAZAS):verificar(k)
