"""Líneas de visión contra las hojas, contando sus caras transparentes de forma conservadora."""
from fotos20 import *
@lru_cache(None)
def verde_alto(l):
 mods={q['id']:q['matrix']for q in read(DIR/'seleccion.json')['cambios']}
 q=[];n=[]
 def anade(s,m,nombre):
  v=plano_obra(l,s.mundo(m,'V'));f=v[s.f['V']]
  q.extend(f);n.extend([nombre]*len(f))
 for r in vecinos(l.reg,340 if l.reg=='K'else 145):
  if r['model']not in GR:continue
  t=r.copy()
  if t['ids']in mods:t['matrix']=mods[t['ids']]
  if np.linalg.norm(raiz(t)[::2]-l.p)>l.r*.81:continue
  anade(forma(N[t['model']]),t['matrix'],str(t['ids']))
 for r in RE:
  if r['zona']==l.n and r['uso']in ('ribera','rocas','control','ambiente'):
   anade(forma(r['nombre']),r['matrix'],r['ref'])
 v=np.asarray(q);return v,np.array(n),v.min(1),v.max(1)
def lineas(l,u,pts,lim=1.35):
 p=medir(l,np.asarray(u),lim);ojo=np.r_[u,p['suelo']+1.6-l.y]
 t,n,a,b=verde_alto(l)
 destinos=np.array(pts);lo=np.minimum(ojo,destinos.min(0));hi=np.maximum(ojo,destinos.max(0))
 rng=np.flatnonzero(((a<=hi)&(b>=lo)).all(axis=1))
 obst=[]
 for dest in destinos:
  i=rng[((a[rng]<=np.maximum(dest,ojo))&(b[rng]>=np.minimum(dest,ojo))).all(axis=1)]
  if not len(i):continue
  r=dest-ojo;v=t[i];e=v[:,1]-v[:,0];f=v[:,2]-v[:,0]
  h=np.cross(r,f);dot=lambda x,y:(x*y).sum(axis=1)
  det=dot(h,e);inv=np.divide(1.,det,out=np.zeros_like(det),where=abs(det)>1.e-9)
  c=ojo-v[:,0];g=np.cross(c,e)
  x=dot(c,h)*inv;y=dot(g,r)*inv;z=dot(g,f)*inv
  hit=(x>=0)&(y>=0)&(x+y<=1)&(z>.0)&(z<.988)
  if hit.any():obst.append(str(n[i[np.argmin(np.where(hit,z,2))]]))
 print(l.n,u,round(p['clear'],2),round(p['desnivel'],2),round(p['support'],2),len(obst),'/',len(pts),collections.Counter(obst).most_common(3),flush=True)
 return p
if __name__=='__main__':
 for p in ([21.85,-6.27],[-11.58,-1.47],[-12.25,-2.16],[-13.,.58],[-15.65,-.92],[-15.46,1.3],[-16.41,-3.25],[12.6,.41]):
  lineas(K,p,[[3.47*np.sign(p[0]),z,y]for z in (-6.2,-4,-1.5,0,2,4,6.2)for y in (-2.28,-1.1,.38,1.38)])
 for p in ([3.3,34.9],[-.8,31.7],[-2.2,32.64],[-.55,33.96],[-2.65,33.79],[-1.28,-6.27],[-1.04,-7.12]):
  lineas(K,p,[[x,13.63,y]for x in (-7.15,-3,0,3,7.15)for y in (.8,4,7,10)])
