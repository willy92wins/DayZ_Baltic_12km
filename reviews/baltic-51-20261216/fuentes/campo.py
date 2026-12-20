from orillas import *
import shapely as sh
catalog={int(i):r for i,r in read(D/'piezas51.json').items()}
vanilla={int(i):r for i,r in read(D/'vanilla.json').items()} if (D/'vanilla.json').is_file() else {}
catalog.update(vanilla)
def raster(t,x,z,step,n):
 # north-up floor and water heights from barycentric coordinates on the contact triangles
 y=np.full((n,n),-90.,'f8')
 if not len(t):return y
 q=(t[:,:,::2]-[x,z])/[step,-step]+(n-1)/2.
 lo=np.minimum(n,np.maximum(0,np.ceil(q.min(1)-1e-7).astype(int)))
 hi=np.maximum(-1,np.minimum(n-1,np.floor(q.max(1)+1e-7).astype(int)))
 good=np.all(hi>=lo,axis=1)
 lo=lo[good];hi=hi[good];t=t[good];q=q[good]
 cum=np.cumsum(np.prod(hi-lo+1,axis=1));ix0=0
 while ix0<len(q):
  j0=min(len(q),int(np.searchsorted(cum,cum[ix0]+500000)))
  sl=slice(ix0,j0);ix0=j0
  bound=lo[sl];size=hi[sl]-bound+1;counts=size[:,0]*size[:,1]
  k=np.repeat(np.arange(len(counts)),counts)
  o=np.arange(len(k))-np.repeat(np.cumsum(counts)-counts,counts)
  j=bound[k,0]+o%size[k,0];i=bound[k,1]+o//size[k,0]
  a=q[sl,0];u=q[sl,1]-a;v=q[sl,2]-a
  det=u[:,0]*v[:,1]-u[:,1]*v[:,0]
  dx,dy=j-a[k,0],i-a[k,1];scale=np.where(abs(det[k])<1e-12,np.nan,det[k])
  al=(dx*v[k,1]-dy*v[k,0])/scale;be=(dy*u[k,0]-dx*u[k,1])/scale
  ok=(al>=-1e-7)&(be>=-1e-7)&(al+be<=1.0000001)
  data=t[sl][k[ok],:,1]
  np.maximum.at(y,(i[ok],j[ok]),data[:,0]*(1-al[ok]-be[ok])+data[:,1]*al[ok]+data[:,2]*be[ok])
 return y

def visual(t):return t.endswith(('cp_stream_gravel_co.paa','cp_gravel_co.paa'))
def car(t):return t.endswith('gravel_small_ext.paa')
def pond(t):return t.endswith('water_ext.paa')
def geom(i,o):
 g=triangles(i,o.lods[0],visual);w=triangles(i,o.lods[0],agua)
 r=triangles(i,o.lods[-1],car);u=triangles(i,o.lods[-1],pond)
 if i==19400239:
  # No confundir la grava del ferrocarril elevada varios metros con el fondo del Suyda.
  g=g[g[:,:,1].mean(1)<4.5];r=r[r[:,:,1].mean(1)<4.50]
 return g,w,r,u
def buildold():
 (D/'geo').mkdir(exist_ok=True)
 for i,c in catalog.items():
  if i in vanilla:continue
  f=D/'geo'/(str(i)+'.npz')
  if not f.exists():
   b=data(model(i));assert code(b)==c['sha'];m=od.ODOL.from_bytes(b,strict=True)
   np.savez(f,*geom(i,m))
@lru_cache(140)
def prim(i):
 assert model(i)==catalog[i]['name']
 with np.load(D/'geo'/(str(i)+('-dv' if i in vanilla else '')+'.npz'))as f:return [f[k]for k in f.files]
def reach(x,z,half):
 for i,c in catalog.items():
  if c['lo'][0]<x+half and c['lo'][2]<z+half and c['hi'][0]>x-half and c['hi'][2]>z-half:yield i
def collect(x,z,width,obtain=prim,add=()):
 ids0=sorted(set(reach(x,z,width/2))|set(add))
 for i in ids0:
  group=[clipped(t,x,z,width/2+.1)for t in obtain(i)]
  if any(len(q)>0 for q in group):yield i,group
def scene(x,z,width,n,obtain=prim,add=()):
 xx,zz,st=grid0(x,z,width,n)
 ground=alturas(xx,zz);layers=[np.full_like(xx,-90.)for _ in range(4)]
 owners=[np.zeros_like(xx,int)for _ in range(4)]
 for i,grp in collect(x,z,width,obtain,add):
  for j,tri in enumerate(grp):
   if len(tri)==0:continue
   v=raster(tri,x,z,st,n)
   use=v>layers[j]
   layers[j][use]=v[use];owners[j][use]=i
 g,w,r,u=layers
 return dict(x=xx,z=zz,step=st,t=ground,g=g,w=w,r=r,u=u,h=np.maximum(g,ground),j=np.maximum(r,ground),owner=owners)
def plans():
 out=[];stats={}
 for k,x,z,width in windows():
  v=scene(x,z,width,480)
  wet=v['w']>v['h']+.008;real=v['u']>v['j']+.008
  be,wa=v['owner'][:2];top=be.copy();top[v['g']<=v['t']]=0
  dat={**v,'wet':wet,'bed':top,'water':wa,'counts':{},'floor':v['t']}
  p,q=coordenadas(pending[k])
  p0=renderdata('Base',k,dat,p,q);out.append(p0)
  def counts(w):
   lab,n=ndi.label(w)
   return sorted([round(float(s*v['step']**2),1) for s in np.bincount(lab.ravel())[1:]if s*v['step']**2>1],reverse=True)
  def seams(w,y):
   h=v[y]
   st=v['step'];edge=w&~ndi.binary_erosion(w)
   edge[:4]=edge[-4:]=edge[:,:4]=edge[:,-4:]=0
   depth=h-(v['h']if y=='w'else v['j'])
   return round(edge.sum()*st,2),round(float((edge&(depth>.08)).sum()*st),2),round(float(np.max(depth[edge],initial=0)),3)
  stats[k]=dict(visual=counts(wet),fisico=counts(real),delta=round(float((wet^real).sum()*v['step']**2),3),singV=seams(wet,'w'),singF=seams(real,'u'))
  a=stats[k]
  if a['delta']>.8 or len(a['visual'])>1 or a['singV'][1]>1.:print(k,a['visual'],a['fisico'],a['delta'],a['singV'],flush=True)
 save(D/'planos/Base/indice.json',out);save(D/'planos/Base/estudio.json',stats)
if __name__=='__main__':buildold();plans()
