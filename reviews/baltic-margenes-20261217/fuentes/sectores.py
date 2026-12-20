from base import *
from superficie import sel,raster,fade,land
import vanilla
cam=read(D/'camaras.json')
reg=mix['regiones']
sol=world+'/streams/data/'
kinds=['tierra','agua','riberas51_arena','riberas51_ribera','riberas51','vruda16','grava13','otra','roca','via']
def clase(t,m):
 if 'normalmap1' in t or 'flowmap'in t:return 1
 if 'gravel'in t or m.startswith(sol):
  n=Path(m).stem
  return kinds.index(n) if n in kinds else 7
 if 'stone_tex' in t:return 8
 return 0
def selector(l,g,road=False):
 out=[]
 for s in l.sections:
  t=l.textures[s.texture_index].lower().replace('\\','/') if s.texture_index>=0 else ''
  m=l.materials[s.material_index].material_name.lower().replace('\\','/') if s.material_index>=0 else ''
  val=(1 if 'water'in t else 7 if 'gravel'in t else 0)if road else clase(t,m)
  if val==0:continue
  ix=np.array([(f.vertex_indices[0],x,y)for f in sel(l,s)for x,y in pairwise(f.vertex_indices[1:])],dtype=np.int32).reshape(-1,3)
  if len(ix):out.append((val,ix))
 if not out:return [np.empty((0,3,3)),np.empty((0),np.uint8)]
 return g[np.vstack([q for c,q in out])],np.hstack([np.full(len(q),c,np.uint8)for c,q in out])
@lru_cache(120)
def pieza(i):
 path=D/f'geo/{i}.npz'
 if path.is_file():
  with np.load(path)as a:return [a[n]for n in ('p','t','c','u')]
 n=model(i)
 if n.startswith('dz/'):
  g,w,r,v=vanilla.normal(i)
  p=np.vstack([g,w]);t=np.hstack([np.full(len(g),7,np.uint8),np.ones(len(w),np.uint8)])
  c=np.vstack([r,v]);u=np.hstack([np.full(len(r),7,np.uint8),np.ones(len(v),np.uint8)])
 else:
  b=data(n)
  if i in hcat:assert code(b)==hcat[i]['despues']
  a=od.ODOL.from_bytes(b,strict=True)
  assert not a.lod_errors,(i,n)
  def take(l,road):
   return selector(l,np.array([xyz(q)for q in l.vertices]).reshape(-1,3)@pose(i)[:3]+pose(i)[3],road)
  p,t=take(a.lods[0],False)
  rd=next((l for l in a.lods if abs(l.resolution-3e15)<1e9),None)
  if rd:c,u=take(rd,True)
  else:c,u=np.empty((0,3,3)),np.empty((0),np.uint8)
 buf=io.BytesIO();np.savez_compressed(buf,p=p,t=t,c=c,u=u);put(path,buf.getvalue())
 return [p,t,c,u]
@lru_cache(None)
def vecinos():
 v=np.array([n.startswith(('baltic_water_v30/','baltic_stream_pilot/',world+'/streams/','dz/water/'))for n in names])
 return tab[v[tab['model']]]
def cuadro(k,l=41.):
 a=cam[k];p=np.array(a['feet'])[::2];q=np.array(a['target'])[::2]
 x,z=p+(q-p)*(.274*l/np.linalg.norm(q-p))
 return x,z,l
@lru_cache(160)
def cerca(x,z,r):
 more=set()
 for k,a in reg.items():
  if np.max(abs(np.array(a['centro'])-[x,z]))<=r+a['lado']/2+.23:
   more.update(a['vecinos']);more.update(a['id'])
 t=vecinos()
 dist=np.max(abs(t['matrix'][:,9::2]-[x,z]),axis=1)
 ix=np.nonzero(dist<r+68.)[0]
 for j in ix:
  n=names[t[j]['model']]
  if n.startswith('dz/') and dist[j]>r+21.:continue
  more.add(int(t[j]['ids']))
 return sorted(i for i in more if model(i).startswith(('baltic_water_v30/','baltic_stream_pilot/',world+'/streams/','dz/water/')))
def clip(p,x,z,L):
 q=p[:,:,::2]-[x,z]
 return (q.min(axis=1)<=L).all(1)&(q.max(axis=1)>=-L).all(1)
def grupo(x,z,L,rd=False):
 tris=[];types=[];owners=[]
 for i in cerca(x,z,L/2+.1):
  p,t=pieza(i)[(2 if rd else 0):][:2];keep=clip(p,x,z,L*.5+.063)
  if keep.any():
   tris.append(p[keep]);types.append(t[keep]);owners.append(np.full(keep.sum(),i,dtype='i4'))
 return np.vstack(tris),np.hstack(types),np.hstack(owners)
def mesa(x,z,L,N=671,contacto=True):
 paso=L/(N-1)
 u=(np.arange(N)-(N-1)/2)*paso
 X,Z=np.meshgrid(x+u,z-u)
 ter=alturas(X,Z)
 g,w,m=grupo(x,z,L)
 def y(t):return raster(t,x,z,paso,N)
 agua=y(g[w==1]);rocas=y(g[w==8])
 topo=np.full_like(ter,-90.);zona=np.full_like(ter,0,dtype='i4');tipo=np.zeros_like(zona)
 for i in np.unique(m):
  for a in np.unique(w[m==i]):
   if a in (1,8):continue
   v=y(g[(m==i)&(w==a)])
   sel=v>topo
   topo[sel]=v[sel];zona[sel]=i;tipo[sel]=a
 top=np.maximum(ter,topo)
 h2=w2=None
 wet=agua>top+.002
 if contacto:
  b,t,ix=grupo(x,z,L,True)
  h2=np.maximum(ter,y(b[t!=1]));w2=y(b[t==1]);wet|=w2>h2+.001
 dst=ndi.distance_transform_edt(~wet)*paso
 return dict(X=X,Z=Z,x=x,z=z,n=N,st=paso,terra=ter,g=topo,m=zona,tipo=tipo,h=top,w=agua,rocks=rocas,wet=wet,dist=dst,road=h2,pw=w2)
def tomar(d,t,x,z,ord=1):
 return ndi.map_coordinates(d[t] if isinstance(t,str) else t,np.stack([(d['z']-z)/d['st'],(x-d['x'])/d['st']])+(d['n']-1)/2,order=ord,mode='nearest')
if __name__=='__main__':
 for k in sys.argv[1:]:
  x,z,l=cuadro(k)
  d=mesa(x,z,l,323)
  print(k,len(cerca(x,z,l/2)),np.unique(d['m'][d['g']>d['terra']]),d['wet'].sum(),flush=True)
