"""Buscar grupos de casas que compartan el tramo de calle sin repetir la misma alineación."""
from alinear_b import *
from dataclasses import dataclass
def longitud(k):
 return {'Aldea':33.,'Pueblo':29.,'Cabecera':26.,'Ciudad':24.}[POB[k]['tipo']]
def curvas(s,t,l):
 """Camino suavemente curvado entre el eje de la calle existente y el descansillo."""
 r=proyeccion(l[:,2]);u=np.linspace(0,1,16)[None,:,None]
 p=l[:,3:5];n=l[:,5:7];q=girar(r,MED[t]['entrada'])+l[:,:2]
 f=np.array([0.,1.])@giro(MED[t]['ofrece'])@r
 long=dist(p-q)[:,None]
 a=p+.32*long*n+l[:,10:11]*.22*n[:,::-1]*[1,-1];b=q+.34*long*f
 return (1-u)**3*p[:,None]+3*u*(1-u)**2*a[:,None]+3*u*u*(1-u)*b[:,None]+u**3*q[:,None]
def contacto(s,pols,paths):
 cnt=len(pols)
 if not len(s.xz)or not cnt:return np.zeros(cnt)
 roots=sh.points(s.xz);ar=sh.STRtree(roots)
 er=np.maximum(s.rad[:,0],np.maximum(s.rad[:,2],s.rad[:,1]))
 e=np.maximum(s.rad[:,0],s.rad[:,1]*.83)
 # Coste más alto si hay coníferas y árboles de copa grande en el ámbito.
 peso=np.where(np.isin(s.tip,['conifera','frondosa']),1.3+.11*s.rad[:,2],.54)
 def medir(gs,alcance):
  ii,jj=ar.query(gs,predicate='dwithin',distance=float(max(alcance)))
  ok=sh.distance(gs[ii],roots[jj])<alcance[jj]
  return np.bincount(ii[ok],weights=peso[jj[ok]],minlength=cnt)
 return medir(pols,er+.52)+.62*medir(paths,e+1.12)
@dataclass
class Lista:
 t:str
 x:np.ndarray
 z:np.ndarray
 score:np.ndarray
 pol:np.ndarray
 path:np.ndarray
 acceso:np.ndarray
 pendientes:np.ndarray
 def aceptar(self,s,j):
  l=self.x[j]
  return dict(tipo=self.t,p=l[:2],angulo=l[2],y=self.z[j],prioridad=self.score[j],via=s.vias[int(l[7])][0],segmento=int(l[7]),patio=l[9],acceso=self.acceso[j],grad=self.pendientes[j],lado=int(l[8]),centro=l[:2]+np.array(MED[self.t]['centro'])[::2]@giro(l[2]))
def ampliar(s,t,extra):
 a=bandas(s,t,extra=2)
 a=a[dist(a[:,:2]-[4746,5399])<23]
 gen=np.random.default_rng(551);p=np.repeat(a,14,axis=0)
 p[:,2]+=gen.uniform(-17,17,len(p));p[:,9]+=gen.uniform(-1.5,1.5,len(p))
 p[:,9]=np.clip(p[:,9],9.5,None);p[:,10]+=gen.uniform(-1,1,len(p))
 p[:,:2]=p[:,3:5]+p[:,5:7]*p[:,9:10]+p[:,[6,5]]*[-1.,1.]*p[:,10:11]-girar(proyeccion(p[:,2]),MED[t]['entrada'])
 p[:,12]=dist(p[:,:2]-s.p)
 return np.vstack([a,p])
def franjas(s,t,extra=False):
 if s.k=='L1883':return ampliar(s,t,extra)
 if extra=='amplia'and s.k in ('L0104','L0910','L1883','L0089','L0092','L2339','L0129','L2623'):return np.vstack([bandas(s,t),bandas(s,t,extra=True),bandas(s,t,extra=2)])
 if extra=='amplia':return np.vstack([bandas(s,t),bandas(s,t,extra=True)])
 return bandas(s,t,extra=extra)
def candidatos(s,t,fijos,extra=False):
 a,b=fijos
 x=franjas(s,t,extra)
 r=proyeccion(x[:,2]);pol=sh.polygons(girar(r,MED[t]['area'])+x[:,None,:2])
 bien=~invadir(a,pol);l=x[bien];pol=pol[bien]
 ok,y,sc=plano(t,l);l,y,sc,pol=[v[ok]for v in (l,y,sc,pol)]
 cur=curvas(s,t,l)
 elev=cot(cur,H);grad=np.max(np.abs(np.diff(elev))/dist(np.diff(cur,axis=1)),axis=1)
 path=sh.linestrings(cur)
 ic=(grad<.165)&(elev.min(axis=1)>1.16)&~invadir(b,path)
 l,y,sc,pol,cur,path,grad=[v[ic]for v in (l,y,sc,pol,cur,path,grad)]
 coste=contacto(s,pol,path)
 # Preferir solares claros cerca del núcleo. Dejar los árboles grandes bordeando el patio.
 score=sc+coste*.92+l[:,11]+l[:,12]*.114+grad*19.
 if s.k in HITOS:score+=np.abs(dist(l[:,:2]-HITOS[s.k])-34.)*.075
 if s.k=='L0103':score+=np.abs(dist(l[:,:2]-s.p)-47)*.33
 js=[]
 for j in np.argsort(score):
  if not js or np.min(dist(l[js,:2]-l[j,:2]))>3.9:js.append(j)
  if len(js)==76:break
 return Lista(t,l[js],y[js],score[js],pol[js],path[js],cur[js],grad[js])
def compatibilidad(s,a,b):
 r=longitud(s.k)
 d=dist(a.x[:,None,:2]-b.x[None,:,:2]);e=sh.distance(a.pol[:,None],b.pol[None,:])
 cam=np.minimum(sh.distance(a.pol[:,None],b.path[None,:]),sh.distance(a.path[:,None],b.pol[None,:]))
 pasa=sh.distance(a.path[:,None],b.path[None,:])
 # Las distancias se miden al alero, no al centro de cada modelo.
 ok=(e>4.5)&(cam>2.65)&(pasa>1.18)&(d>17.8)
 t=a.x[:,None,2]-b.x[None,:,2];paralelo=abs(np.sin(np.radians(t)))<.03
 cola=abs(a.x[:,None,9]-b.x[None,:,9])
 via=a.x[:,None,7]==b.x[None,:,7];lado=a.x[:,None,8]==b.x[None,:,8]
 sesgo=.5+.4*((int(s.k[1:])%4)==1)
 if s.k in ('L0164','L0100','L0105','L0004','L0186','L0142','L0104','L0910'):sesgo=1.5
 if s.k in ('L0266','L0095','L0185','L2623','L0085','L0197'):sesgo=-.72
 co=np.maximum(0,(r-d)*.27)+np.maximum(0,(d-r)*.155)+np.maximum(0,(d-r-12)*.43)+np.maximum(0,7.8-e)*.37
 co+=2.2*(paralelo&(cola<1.6))-.68*via-sesgo*(via&lado)
 return np.where(ok,co,1e6)
def armar(s,tipos,extra='amplia'):
 fijos=resguardo(s)
 arrays=[candidatos(s,t,fijos,extra)for t in tipos]
 counts=[len(c.pol)for c in arrays]
 if min(counts)==0:return counts,None
 comp={(i,j):compatibilidad(s,arrays[i],arrays[j])for j in range(len(tipos))for i in range(j)}
 states=[(0.,[])]
 for j,b in enumerate(arrays):
  prev=np.array([v[0]for v in states]);pos=np.array([v[1]for v in states],int)
  score=(prev[:,None]+b.score[None,:])
  if j:
   ajustes=np.stack([comp[i,j][pos[:,i],:]for i in range(j)])
   score+=.82*ajustes.min(0)+.34*ajustes.mean(0)
  flat=score.ravel();idx=np.flatnonzero(flat<800)
  if not len(idx):return counts,None
  idx=idx[np.argsort(flat[idx])[:650]]
  states=[(flat[k],states[k//len(b.pol)][1]+[int(k%len(b.pol))])for k in idx]
 best=states[0]
 return counts,[c.aceptar(s,j)for c,j in zip(arrays,best[1])]
def resolver(carpeta,claves):
 root=T/carpeta
 for k in claves:
  if k=='L0103':continue
  s=Solar(k);td=BARRIO[k]['tipos']
  counts,ls=armar(s,td)
  if ls:
   save(root/(k+'.json'),ls);l=np.array([a['p']for a in ls]);d=dist(l-l[:,None,:]);mx=round(float(d.max()));dx=round(float(dist(l-s.p).max()))
   print(k,counts,'ext',mx,'radio',dx,'vías',[u['via'][0:3]for u in ls],flush=True)
  else:print(k,'SIN',counts,td,flush=True)
if __name__=='__main__':resolver(sys.argv[1],sys.argv[2:]or list(BARRIO))
