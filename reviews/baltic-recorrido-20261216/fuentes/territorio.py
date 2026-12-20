from rio import *
from aforo import rawscene
from functools import lru_cache
mdw=read(O/'Baltic-Natural.json')
assert mdw['mapa']=='76a3f91df80666803a066a581600b504da612cb24bb70a37ce91029ed5d7fce9'
G0=np.load(a0/'W.npy')
for x,z,src,dst,_ in mdw['terreno']['alturas']:assert G[where(x,z)]==src and G0[where(x,z)]==dst
G[:]=G0
X0=Path(os.environ['RECORRIDO'])
gal=read(O/'Baltic-Natural-Fotos/indice.json')['items']
fotos=[f for r in gal for f in r['frames']]
eyes=np.unique(np.array([f['feet'][::2]+f['target'][::2] for f in fotos]),axis=0)
eTree=cKDTree(eyes[:,:2])
def fuera(q,dist=42.):
 d,j=eTree.query(q,k=min(len(eyes),24),distance_upper_bound=dist)
 r=eyes[np.minimum(j,len(eyes)-1)];a=q[:,None,:]-r[:,:,:2];b=r[:,:,2:]-r[:,:,:2]
 ok=np.sum(a*normal(b),axis=2)>d*.68
 return ~np.any(ok,axis=1)
def localizar():
 a,recs,*_=rawscene(a0/'baltic_trial.wrp',names+mdw['terreno']['catalogo'])
 assert a['names']==names+mdw['terreno']['catalogo']
 return a['names'],recs
def extraer():
 ns,reg=localizar()
 mask=np.array([not n.startswith('dz/plants') for n in ns])
 fijo=reg[mask[reg['model']]]
 np.save(a0/'fijos.npy',fijo)
 print(len(ns),len(fijo),len(eyes),len(fotos))
 sheets={}
 for s,n in zip(namespaces,mdw['archivos']):
  f=(a0/n).open('rb');tab=pbo_table(f,(a0/n).stat().st_size)[1];sheets[s]=(f,tab)
 @lru_cache(40)
 def pieza(n):
  if n.startswith('dz/'):b=data(n)
  else:
   k=next(s for s in namespaces if n.startswith(s+'/'))
   f,tab=sheets[k];row=tab[n[len(k)+1:]];f.seek(row.offset);b=f.read(row.size)
  return load(n,b)
 reg=defaultdict(list);missing=[]
 for idx,m in enumerate(fijo[np.argsort(fijo['model'])]):
  i=int(m['ids']);n=ns[m['model']]
  if n.startswith('dz/structures/'):continue
  a=m['matrix'].reshape(4,3).astype(float);b=pieza(n)
  v=materialize(b,a,n)
  if not any(len(t) for t in v.values()):missing.append([i,n])
  for k,t in v.items():
   if len(t):reg[k].append((i,t))
  if idx%3000==0:print(idx,len(missing),n)
 for k,vals in reg.items():
  ids=np.repeat(np.array([i for i,t in vals],np.uint32),[len(t) for i,t in vals]);y=np.vstack([t for i,t in vals])
  print(k,len(ids),len(vals));np.save(a0/(k+'.npy'),y);np.save(a0/(k+'id.npy'),ids)
 print('sin capa',len(missing),missing[:2]);save(a0/'sin.json',missing)
def capa(k,m='r'):return np.load(a0/(k+'.npy'),mmap_mode=m)
if __name__=='__main__':extraer()
