from vanos import *
def lam(t):
 # Densidad uniforme a ambos lados de cada arista. Mantener el contorno y las cotas de los extremos.
 n=7;s=[]
 def a(i,j):return [1-(i+j)/n,i/n,j/n]
 for i in range(n):
  for j in range(n-i):
   s.append([a(i,j),a(i+1,j),a(i,j+1)])
   if i+j<n-1:s.append([a(i+1,j),a(i+1,j+1),a(i,j+1)])
 tri=np.einsum('abc,tcd->tabd',s,t).reshape(-1,3,3)
 p,idx=np.unique(np.round(tri.reshape(-1,3),7),axis=0,return_inverse=True)
 x,y,z=p.T
 # Redondear el labio, dejar una lengua principal y un borde de corriente roto sobre las piedras.
 v=p[:,::2]
 wgt=np.exp(-np.sum((v-[7507.,6645.])**2,axis=1)/72.)
 co=sh.distance(sh.points(v),poly(t).boundary)
 wgt*=fade(co/1.76)
 wt=np.zeros(len(v));val=np.zeros(len(v))
 for dx in np.arange(-3,3.01,.50):
  for dz in np.arange(-3,3.01,.50):
   w=np.exp(-.44*(dx*dx+dz*dz));b=lamina(t,v+[dx,dz])
   wt+=w*(b>0);val+=w*np.maximum(b,0)
 mid=val/np.maximum(wt,.0001)
 rng=.037*np.cos(2.4*z-.78*x)+.015*np.cos(4.3*z+3.1*x)+.029*np.sin(x*.96+z*2.35)
 dy=wgt*(np.clip(mid-y,-.215,.185)+rng)
 # Conservar toda sección que ya está mojada.
 dy=np.maximum(dy,np.minimum(0,.12+suelo1(v)-y))
 y[:]+=dy
 return p[idx.reshape(-1,3)]
def cantos(h,p,w):
 fg=[f for f in h.faces if 'stone_tex' in f.texture];textures=list(sorted({(f.texture,f.material)for f in fg}))
 assert len(textures)==2
 starts=[(7502.6,6643.8,.47),(7504.5,6644.9,.38),(7508.8,6640.95,.61),(7510.8,6642.2,.57),(7511.5,6643.69,.67),(7514,6644.23,.47),(7505.6,6647.3,.49),(7507.32,6648.42,.51),(7515.39,6646.13,.53),(7504.3,6645.33,.41)]
 rng=np.random.default_rng(75584);cent=[]
 g=totria(h,[f for f in h.faces if 'gravel'in f.texture])+p
 for x,z,r in starts:
  for j in range(13):
   q=np.array([x,z])+rng.normal(size=2)*([.72,.39]if j else [.0,.0])
   ss=r if not j else r*rng.uniform(.14,.66)
   if any(np.linalg.norm(q-pt)<.69*(ss+rr)for pt,rr in cent):continue
   cent.append((q,ss))
 out=[]
 for c,r in cent:
  dx,dz=np.eye(2)*.14
  pr=np.stack([c,c+dx,c-dx,c+dz,c-dz])
  bed0=np.maximum(suelo1(pr),lamina(g,pr));water=lamina(w,pr)
  dep=water[0]-bed0[0]
  if dep<-.23 or dep>.26 or np.ptp(bed0)>.145:continue
  # Cada grupo permanece en el margen, con la parte alta de los cantos por debajo de un escalón.
  top=min(.182,r*rng.uniform(.44,.67))
  if top<dep-.055:continue
  ns=10;af=rng.uniform(0,6.28);kk=np.arange(ns)*2*np.pi/ns+rng.uniform(-.135,.135,ns)
  rad=r*rng.uniform(.78,1.08,ns)
  x=rad*np.cos(kk);z=rad*.67*np.sin(kk)
  shifts=np.c_[x*np.cos(af)-z*np.sin(af),x*np.sin(af)+z*np.cos(af)]
  pp=[[c[0]+r*.13,bed0[0]+top,c[1]]]
  for a,f in [(.49,.81),(.87,.41),(1.,-.53)]:
   xx=c+a*shifts;yy=suelo1(xx)
   hh=np.maximum(yy,lamina(g,xx))+top*(f+rng.uniform(-.16,.16,ns))-(.067 if f<0 else 0)
   pp.extend(np.c_[xx[:,0],hh,xx[:,1]].tolist())
  ix=[]
  for j in range(ns):
   u,v=j+1,1+(j+1)%ns;ix.append([0,u,v])
   for k in (0,ns):ix.extend([[u+k,u+ns+k,v+k],[v+k,u+ns+k,v+ns+k]])
  a=np.array(pp);tex,mat=textures[int(rng.integers(2))]
  st31.add_mesh(h,a-p,np.array(ix),tex,mat,uv=(a[:,::2]-p[::2])/.92)
  out.append([*map(float,c),float(top),dep])
 return out
def run(root):
 i=16820633;p=origen(i);assert not np.any(centro(i))
 m=ml(i);h,geo,mem,road=m.lods
 source=only('vista',i);view=lam(source)
 contact=only('agua',i)
 assert np.array_equal(contact[:,:,::2],source[:,:,::2])
 alpha=np.max(abs(contact[:,:,1]-source[:,:,1]))
 print('Δ nativa',alpha)
 ct=lam(contact)
 h.faces[:]=[f for f in h.faces if 'normalmap1'not in f.texture]
 tria(h,view,p,pooltex,poolmat,16.)
 r=py.LOD();r.resolution=road.resolution;r.properties.update(road.properties)
 tria(r,ct,p,st31.WATER_ROAD);m.lods[-1]=r
 stones=cantos(h,p,view)
 setbounds(h,centro(i));preparo(root)
 s=save_model(root,i,m,cauce='Ore1',cantos=len(stones))
 finish(root,{i:s})
 a=objnew(i,s|dict(serie=root.name))
 x,z=np.meshgrid(np.arange(7499,7516,.12),np.arange(6639,6652,.12))
 q=np.c_[x.ravel(),z.ravel()]
 stats={}
 for k,t in [('vista',source),('agua',contact)]:
  old=lamina(t,q);new=lamina(a[k],q)
  hit=(old>0)&(new>0)
  assert np.max(abs(old[hit]-new[hit]))<.24
  dry=(old>suelo1(q)+.025)&(new<suelo1(q))&hit
  stats[k]=[int(dry.sum()),float(abs(old[hit]-new[hit]).max())]
  assert not dry.any()
 print(stats,'cantos',len(stones));save(root/'estado.json',dict(cantos=stones,control=stats))
if __name__=='__main__':run(D/sys.argv[1])
