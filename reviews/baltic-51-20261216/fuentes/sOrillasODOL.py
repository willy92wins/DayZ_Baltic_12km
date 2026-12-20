from sCControl import *
from sDiseno import todo,piezas
from scipy import ndimage as ndi
# Incluye los modelos reasignados y la superficie que prevalece en cada punto.
ed={int(f.stem):f for series in ['Sb','Sc','Ssu2']for f in (D/series/'geo').glob('*.npz')}
assert len(ed)==71
@lru_cache(162)
def orilla(i):
 if i not in ed:return todo(i)
 with np.load(ed[i])as f:return list(f.values())
@lru_cache(None)
def limitesS():
 arr={}
 for i in ed:
  v=np.vstack(orilla(i))
  arr[i]=v.min((0,1)),v.max((0,1))
 return arr
def otrosS(x,z,r):
 add=con_base(x,z,r)
 if x<1500. and z<1210.:add.extend(piezas('Z'))
 if 3080<x<3220 and 4070<z<4200:add.extend(piezas('L'))
 return sorted(set(add)|{i for i,(l,h)in limitesS().items()if h[0]>x-r and h[2]>z-r and l[0]<x+r and l[2]<z+r})
def tablero(x,z,L,fn=orilla,st=.042):
 dim=int(np.ceil(L/st/2))*2+1
 return scene(x,z,L,dim,fn,otrosS(x,z,.51*L+.6))
def ang(d,w,x,z,L):
 a=contours(d,w,1.08)
 peaks=a[lens(a[:,:2]-[x,z])<.415*L]
 v=[]
 for j in range(5):
  if not len(peaks):break
  q=peaks[peaks[:,2].argmax()]
  v.append(q.round(2).tolist())
  peaks=peaks[lens(peaks[:,:2]-q[:2])>2.2]
 return v
def comparar(n):
 pts={**zonas,**centro,'MGAS':(11101.49,8716.75,16.),'VC':(5117.,5826.,21.),'ORE3':(7840.,6698.,41.)}
 x,z,L=pts[n];a=tablero(x,z,L,todo);b=tablero(x,z,L)
 s=a['step'];cell=s*s
 assert np.max(abs(a['t']-b['t']))==0
 beta=dict(centro=[x,z],lado=L,paso=s)
 guard=defend(x,z,L*.76)
 if not guard.is_empty:
  sh.prepare(guard)
  ix=sh.intersects_xy(guard,a['x'],a['z'])
  alt=max([abs(b[k]-a[k])[ix].max(initial=0.)for k in ('h','j')])
  beta['diferencia_protegido_m']=float(alt)
  assert alt<.00005,(n,alt)
 for nm,k,r in [('vista','w','h'),('contacto','u','j')]:
  err=np.max(abs(b[k]-a[k]));assert err<.00005,(n,k,err)
  w=a[k]>a[r]+.008;v=b[k]>b[r]+.008
  ca=edt(w)*s;cb=edt(v)*s
  dif=(w!=v);assert not np.any(v&~w)
  changes=[];seen=0
  for ar,br in [(0.,0.),(.42,.30),(.77,.54),(1.10,.83)]:
   pre,N0=ndi.label(ca>ar);post,N1=ndi.label(cb>br)
   for j in np.unique(pre[dif])if ar==0. else range(1,N0+1):
    if j==0:continue
    ix=pre==j
    if ix.sum()*cell<.30:continue
    seen+=1
    hits=np.bincount(post[ix])[1:]
    count=int((hits*cell>.18).sum())
    rat=float(hits.max(initial=0)/ix.sum())
    if count!=1 or rat<.60:changes.append([ar,int(j),count,round(rat,4),round(float(ix.sum()*cell),3)])
  beta[nm]=dict(cambio_m2=round(float(dif.sum()*cell),3),error_agua_m=float(err),areas_examinadas=seen,avisos=changes,antes=ang(a,w,x,z,L),ahora=ang(b,v,x,z,L))
  if changes:print(n,nm,'revisar',changes[:10],flush=True)
 g=beta['vista']
 print(n,g['cambio_m2'],g['antes'][:1],g['ahora'][:1],flush=True)
 return beta
if __name__=='__main__':
 cambios()
 res={}
 for n in sys.argv[1:]or ['MGC','TI','TCD','TOD','SA','VCA','ZB','VC','ORE3','ORE4','MGAS']:
  res[n]=comparar(n);gc.collect()
 if len(res)==11:save(S/'orillasS.json',res)
