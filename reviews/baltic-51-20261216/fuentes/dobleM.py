from secciones import *
from suavizarO import variant
@lru_cache(None)
def optimize(k):
 assert k=='O-H'
 return variant(k,.00186,.00031,1.,2.10,.004)
from scipy.interpolate import CubicHermiteSpline
TILE=r'dz\structures_bliss\data\concrete\concrete_dark_01_co.paa'
OLD=r'dz\structures_bliss\data\concrete\concrete_old_co.paa'
MUTED=r'dz\structures\data\metal\metal_darkred_rusty_co.paa'
for tex in [TILE,OLD,MUTED,IRON,CAP,GRAVEL]:assert (V/tex).is_file()
def pieces():
 for k in ['O-H']:
  for row in sector(k)[2]:yield row
@lru_cache(None)
def curves(k):
 po=optimize(k);v=lines()[k]
 # Keep the real road chainages, XY, point count in memory and matching tangents across file boundaries.
 return {field:CubicHermiteSpline(v['s'],vals,np.gradient(vals,v['s']))for field,vals in po.items()}
def reads(k,s):
 v=lines()[k];p,n=align(k,s);t=curves(k)
 return x3(p,t['y'](s)),x3(n,t['xfall'](s))
def coords(k,Q,guess):
 # Local reconstruction of the lateral position, including the changing tangent.
 s=np.full(len(Q),guess)
 for j in range(10):
  c,n=reads(k,s);d=Q-c[:,::2];a=n[:,::2]
  s+=d[:,0]*a[:,1]-d[:,1]*a[:,0]
 c,n=reads(k,s);u=np.sum((Q-c[:,::2])*n[:,::2],axis=1)
 err=np.max(abs(c[:,::2]+u[:,None]*n[:,::2]-Q))
 assert err<.000003,err
 return c[:,1]+u*n[:,1]
def deck(h,c,v,k,org):
 # Continuous flange channels along the rail. The surface for the wheels is the road below.
 j=c['i'];u=np.array(c['u']);a0=np.array(c['x']);n=v['n'][j];t=np.array([-u[1],u[0]])
 B=v['width'][j]+.51
 def at(a,b):
  q=a0+u*((b-a*(t@n))/(u@n))+a*t
  return q
 # Use the same height at shared break lines. Fine lips at both outer edges.
 cuts=[-2.37,-2.16,-1.69,-1.28,-.885,-.813,-.779,-.768,-.672,-.658,-.617,-.562,-.27,0,.27,.562,.617,.658,.672,.768,.779,.813,.885,1.28,1.69,2.16,2.37]
 steps=np.linspace(-B,B,19)
 a,b=np.meshgrid(cuts,steps)
 Q=np.array([at(x,y) for x,y in zip(a.ravel(),b.ravel())])
 base=coords(k,Q,c['s']);profile=c['y']+c['gradient']*((Q-a0)@u)
 H=np.abs(a).flatten();heights=np.interp(H,[0,.562,.617,.658,.672,.768,.779,.813,.885,2.16,2.37],[.006,.006,.0038,.0038,.012,.012,.004,.004,.006,.006,.003])
 yy=base+heights
 held=(H>=.672-1e-5)&(H<=.768+1e-5)
 yy[held]=np.maximum(yy[held],profile[held]+.010)
 ys=x3(Q,yy).reshape(len(steps),len(cuts),3)-org
 for ia in range(len(cuts)-1):
  A=abs((cuts[ia]+cuts[ia+1])/2)
  tex=TILE if (A<.562 or A>.885)else CAP if .672<=A<=.768 else MUTED if .617<A<.658 or .779<A<.813 else IRON
  vecs=ys[:,ia:ia+2].reshape(-1,3)
  f=[ids for i in range(0,len(vecs)-2,2)for ids in ((i,i+1,i+2),(i+1,i+3,i+2))]
  unit=np.stack([a[:,ia:ia+2],b[:,ia:ia+2]],axis=-1).reshape(-1,2)
  if tex==TILE:uv=unit/[2.36,2.76]+[.015,.48]
  elif tex==CAP:uv=unit/[2.43,3.8]+[.5,.13]
  else:uv=unit/[1.81,2.44]+[.50,.64]
  block(h,vecs,f,tex,uv,orient=UP)
def centro(k,v,start,end,org):
 cat=v['cat'];m,h,geo,me,rd=group(cat)
 ids=np.arange(start,end+1)
 dens=4
 section=np.arange(start*dens,end*dens+1)*1./dens
 s=np.interp(section,np.arange(len(v['s'])),v['s'])
 c,n=reads(k,s);c-=org
 w=np.interp(s,v['s'],v['width']);bd=w+[.88,.8,.68][cat]
 assert not v['steel'][ids].any() and (np.ptp(w)<.002 or (k=='O-33a' and min(w)>3.04 and max(w)<=5.851))
 sides=np.stack([c-n*w[:,None],c+n*w[:,None]],axis=1)
 tags(me,sides[[0,-1],::-1].reshape(4,3))
 each=np.stack([c-n*bd[:,None],c+n*bd[:,None]],axis=1)
 u=np.linspace(0,1,11)[None,:,None]
 web=(1-u)*sides[:,:1]+u*sides[:,1:]
 top=np.concatenate([each[:,:1],web,each[:,1:]],axis=1)
 for idx in range(top.shape[1]-1):surface(rd,top[:,idx:idx+2],ASPH if cat!=2 else RIP,3.,road=True)
 phase=s-25*np.floor(s[0]/25)
 ribbon(h,web,[ASF,RURAL,DIRT][cat],phase)
 surface(h,each-.021*UP,GRAVEL,2.5)
 surface(h,np.stack([each[:,0],sides[:,0]],1)-UP*.004,GRAVEL,2.)
 surface(h,np.stack([sides[:,1],each[:,1]],1)-UP*.004,GRAVEL,2.)
 x,z=(each+org)[:,:,::2].transpose(2,0,1)
 base=alturas(x,z)-org[1];dep=np.maximum(.55,each[:,:,1]-base+.8)
 low=each-UP*dep[:,:,None]
 # Tres bandas, 3 segmentos por cada vano de 2 m. Los extremos de cada pieza proceden de las secciones de apoyo.
 sec=np.arange(start*3,end*3+1)/3.
 sm=np.interp(sec,np.arange(len(v['s'])),v['s'])
 cc,nn=reads(k,sm)
 w=bd[0]
 grid=cc[:,None,:]+nn[:,None,:]*np.linspace(-w,w,4)[None,:,None]
 floor=alturas(grid[:,:,0],grid[:,:,2])
 bottom=grid-UP*np.maximum(.60,grid[:,:,1]-floor+.80)[:,:,None]
 for j in range(3):body(geo,grid[:,j:j+2]-org-.022*UP,bottom[:,j:j+2]-org,True)
 radius=np.min(np.abs(s[:,None]-np.array([a['s']for a in v['crossings']])),axis=1)
 for side,sign in enumerate([-1.,1.]):
  lane=each[:,side];bottom=low[:,side]
  across=n*sign;across[:,1]=0.
  # Rounded toe: bring the gravel down into the actual terrain without exposing a light concrete strip.
  effect=fade((43.-radius)/13.)
  drop=np.maximum(.44,lane[:,1]-base[:,side]+.12)
  out=(.88+effect*np.clip(drop*1.25-.52,0,.92))
  foot=lane+across*out[:,None]
  x,z=(foot+org)[:,::2].T
  ground=alturas(x,z)-org[1]
  dep=np.clip(lane[:,1]-ground+.105,.32,1.33)
  foot[:,1]-=.44+(dep-.44)*effect
  half=(lane+foot)*.5
  half[:,1]+=np.minimum(.082,(lane[:,1]-foot[:,1])*.143)*effect
  surface(h,np.stack([lane,half],1),GRAVEL,2.)
  surface(h,np.stack([half,foot],1),GRAVEL,2.)
  surface(h,np.stack([foot,bottom],1),OLD,3.,up=across[0])
 for a in v['crossings']:
  if start<=a['i']<end:
   deck(h,a,v,k,org);signs(h,geo,a,v,org)
 poles(h,v,start,end,n[::dens],c[::dens],bd[::dens])
 return m
def make(root,row):
 i=row['id'];k=row['key'];org=pose(i)[3]
 original=roadsource(i);prev=py.P3D(io.BytesIO(original.read_bytes()))
 v=dict(lines()[k]);v.update(optimize(k))
 m=centro(k,v,row['a'],row['b'],org)
 for l,t in zip(m.lods,prev.lods,strict=True):
  assert dict(l.properties)==dict(t.properties)
  assert len(l.faces)<30000 and len(l.points)<30000
 assert set(m.lods[2].selections)==set(prev.lods[2].selections)
 for a in (m,prev):
  assert len(a.lods[2].points)==4
 def ports(x):return np.array([q.coords for q in x.lods[2].points]).reshape(2,2,3).mean(axis=1)
 err=float(np.max(abs(ports(m)-ports(prev))))
 assert err<.00003,(i,err)
 b=io.BytesIO();m.write(b)
 f=put(root/'project/tramos'/original.name,b.getvalue())
 return dict(id=i,modelo=model(i),original=sha(original),mlod=sha(f),antes=code(data(model(i))),via=k,ini=row['a'],fin=row['b'],puerto_m=err,triangulos=[len(j.faces)for j in m.lods],serie='rasante51')
def build(root):
 out={};rows=list(pieces())
 for j,r in enumerate(rows):
  out[str(r['id'])]=make(root,r)
  if j%10==0:print(j+1,len(rows),flush=True)
 save(root/'fuentes.json',out)
 if not (root/'native.log').exists():native(root)
if __name__=='__main__':build(D/sys.argv[1])
