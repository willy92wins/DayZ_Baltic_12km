from visor import *
import continuous_stream_pilot_v31 as st31, core as cc, subprocess as sp,_winapi
from collections import defaultdict
from functools import lru_cache
def code(b):return hashlib.sha256(b).hexdigest()
MLODS={}
for q in ('PREV_M','PREV_O','PAS_DEST','ORIG15'):
 d=Path(os.environ[q]);d=d/'modelos' if (d/'modelos'/'mlod').exists()else d
 for f in (d/'mlod').glob('*.p3d'):
  if f.name not in tables(0):continue
  if code(data('baltic_water_v30/'+f.name))!=sha(d/'odol'/f.name):continue
  item,=fijos['ids'][fijos['model']==names.index('baltic_water_v30/'+f.name)]
  i=int(item)
  assert np.array_equal(pose(i)[:3],np.eye(3))
  MLODS[i]=f
def fade(f):
 k=np.clip(f,0,1);return k*k*(3.-2*k)
def normal(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-14)
bed=r'dz\water\streambed\data\cp_stream_gravel_co.paa'
def totria(h,faces):
 a=points(h)
 return a[np.array([[v.point_index for v in f.vertices] for f in faces])]
def agregar(h,p,T,tex=bed,mat='',uv=None):
 v,idx=np.unique(T.reshape(-1,3),axis=0,return_inverse=True)
 if uv is None:uv=v[:,::2]/2.34-np.floor(p[::2]/2.34)
 st31.add_mesh(h,v-p,idx.reshape(-1,3),tex,mat,uv=uv)
def diag(x):return 1153.21004+(x-1424.89593)*(.35318/5.38843)
def cascada(h,pos):
 # Mantener los dos extremos y el desnivel. Curvar las líneas de nivel entre ambos.
 f=[f for f in h.faces if 'streams_flowmap' in f.texture]
 pt=points(h)+pos
 uniq=np.unique([v.point_index for face in f for v in face.vertices])
 x,y,z=pt[uniq].T;u=z-diag(x)
 val=np.zeros_like(u)
 for a in np.unique(x):
  ix=(x==a)&(u>.001)
  if not ix.any():continue
  q=u[ix]/u[ix].max()
  # Variar el punto de mayor pendiente sin crear otro escalón.
  bulge=.047*np.sin((a-1425.16)*2.46)+.017*np.cos((a-1427.41)*4.52)-.014
  val[ix]=(4*q*(1-q))**2*bulge*(1.55-.99*q)*fade((a-1425.32)/.72)*fade((1430.63-a)/.86)
 pt[uniq,1]+=val
 tri=np.array([[v.point_index for v in face.vertices]for face in f])
 a=pt[tri];N=normal(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]))
 assert np.all(N[:,1]<0)
 n=np.zeros_like(pt)
 for j in range(3):np.add.at(n,tri[:,j],N)
 n=normal(n)
 ww=fade(u/.18)*fade((x-1424.86)/1.1)*fade((1430.8-x)/.92)
 for j,k in enumerate(uniq):
  if abs(val[j])<1e-8:continue
  h.points[k].coords=tuple(pt[k]-pos)
  h.facenormals[k]=tuple(normal(.84*ww[j]*n[k]+(1-.84*ww[j])*np.array(h.facenormals[k])))
 return float(max(abs(val)))
def refine(ids):
 # Hermite por parches. Mismo gradiente y punto medio para piezas que comparten borde.
 parts={i:only('gravaV',i) for i in ids}
 allT=np.vstack(list(parts.values()))
 v,ix=np.unique(allT.reshape(-1,3).round(5),axis=0,return_inverse=True);ix=ix.reshape(-1,3)
 nr=np.cross(allT[:,1]-allT[:,0],allT[:,2]-allT[:,0])
 nr=normal(nr*np.sign(nr[:,1,None]))
 n=np.zeros_like(v)
 for k in range(3):np.add.at(n,ix[:,k],nr)
 gradient=-n[:,::2]/n[:,1,None]
 # Evitar extrapolación en perímetros externos y bajo las rutas.
 ed=np.sort(np.vstack([ix[:,[0,1]],ix[:,[1,2]],ix[:,[0,2]]]),axis=1)
 seg,count=np.unique(ed,axis=0,return_counts=True)
 outer=np.unique(seg[count==1])
 gain=np.ones(len(v));gain[outer]=0
 out={};shift={};at=0
 # Trisección de cada arista. Todos los puntos siguen en la misma proyección XZ.
 degree=3
 pairs=[(i,j)for i in range(degree+1)for j in range(degree+1-i)]
 w=np.array([[degree-i-j,i,j]for i,j in pairs],float)/degree
 faces=[]
 for i,j in pairs:
  if i+j==degree:continue
  a=[(i,j),(i+1,j),(i,j+1)]
  faces.append([pairs.index(t)for t in a])
  if i+j<degree-1:faces.append([pairs.index(t)for t in [(i+1,j),(i+1,j+1),(i,j+1)]])
 for i,t in parts.items():
  b=ix[at:at+len(t)];at+=len(t)
  r=w@t
  d=np.sum((r[:,:,None,::2]-t[:,None,:,::2])*gradient[b][:,None,:,:],axis=3)
  a=np.sum(w[None,:,:]*(d+t[:,None,:,1]-r[:,:,None,1]),axis=2)*.53
  delta=.037*np.tanh(a/.037)*fade((gain[b]@w.T)*1.12)
  r[:,:,1]+=delta
  out[i]=r[:,faces].reshape(-1,3,3).round(6)
  shift[i]=float(abs(delta).max())
 return out,shift
def gridtri(x,z,y):
 v=np.stack([x,y,z],axis=2);a,b,c,d=v[:-1,:-1],v[1:,:-1],v[1:,1:],v[:-1,1:]
 return np.stack([a,b,d,d,b,c],axis=2).reshape(-1,3,3)
def earth(p,x,z):
 # terreno y superficies sólidas en altura de mundo
 t=localT('grava',x,z,14)
 return np.maximum(floor(p),lamina(t,p))
def bank():
 # Talud redondeado y falda enterrada en la península de tierra bajo la caída.
 X,Z=np.meshgrid(np.linspace(1427.34,1433.30,41),np.linspace(1151.3,1159.4,53))
 X+=.026*np.cos(1.7*Z+3.26*X);Z+=.029*np.sin(1.76*X-3.72*Z)
 p=np.stack([X,Z],axis=2).reshape(-1,2)
 y=floor(p).reshape(X.shape)
 def hump(x,z,w,h):return np.exp(-((X-x)/w)**2-((Z-z)/h)**2)
 influence=(hump(1430.05,1153.44,1.33,1.52)+hump(1431.53,1153.33,1.26,1.33)+.88*hump(1429.67,1155.53,1.49,1.35)+.95*hump(1430.18,1156.52,1.23,.99))
 flow=Z-diag(X)
 bulk=.048+.023*np.cos(3.9*X-1.6*Z)+.017*np.sin(4.4*Z+.34*X)+.009*np.sin(9.*X-5.*Z)
 influence+=.13*np.cos(1.71*X+2.31*Z)+.075*np.sin(4.37*Z-.67*X)+.055*np.cos(4.9*X-3.66*Z)
 w=fade((influence-.241)/.78)*fade((X-1427.43)/.94)*fade((1433.21-X)/.73)*fade((Z-1151.39)/.93)*fade((1159.18-Z)/1.2)
 a=y-.094*(1-w)+bulk*w
 a=np.minimum(a,3.54)
 return gridtri(X,Z,a)
def shoal():
 # Lecho de cantos finos sobre el final a escuadra del modelo nativo.
 # La curva de transición se apoya primero en el fondo nativo y se hunde en la grava.
 x,u=np.meshgrid(np.linspace(1424.75,1431.43,46),np.linspace(-1.93,1.19,28))
 x+=.021*np.sin(3.2*x-5.8*u);u+=.02*np.sin(1.38*x+3.2*u)
 z=diag(x)+u
 p=np.stack([x,z],axis=2).reshape(-1,2)
 under=lamina(only('gravaV',zt),p).reshape(x.shape)
 first=-.62+.294*np.sin(x*2.45)+.271*np.cos(x*1.82-2.6)+.12*np.sin(4.4*x-.17)
 spread=fade((u-first+.39)/.40)*fade((.92+.19*np.sin(2.4*x)-u)/.82)*fade((x-1424.8)/.71)*fade((1431.33-x)/.96)
 hi=3.055+.018*np.cos(3.7*x-2.2*z)+.011*np.sin(6.7*x+1.9*z)+.009*np.cos(11.9*z+2.7*x)
 a=(hi-.22*(1.-spread))-.27*fade((u+.066)/.98)
 v=lamina(localT('vista',1428,1154,8),p).reshape(x.shape)
 a=np.minimum(a,v-.111)
 a=np.minimum(a,3.081-.35*(1.-fade((x-1424.8)/.82)*fade((1431.33-x)/.85)))
 a-=.48*(1.-fade((x-1424.8)/.45)*fade((1431.33-x)/.47)*fade((u+1.89)/.4)*fade((1.12-u)/.48))
 a=np.maximum(a,1.899)
 # Toda la falda queda por debajo de un suelo real y el cordón se funde con el lecho.
 base=earth(p,1428,1154).reshape(x.shape)
 native=lamina(tri(obj(oid).lods[0],pose(oid)),p).reshape(x.shape)
 base=np.maximum(base,native)
 edge=np.minimum.reduce([x-1424.79,1431.38-x,u+1.81,1.13-u])
 a=np.minimum(a,base-.149+.25*fade(edge/.41))
 a=np.maximum(a,1.832)
 return gridtri(x,z,a)

