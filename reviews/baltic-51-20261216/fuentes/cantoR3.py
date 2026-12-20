from focoR import *
from pieN import reduce
from scipy.special import expit
def params(start):
 if start>0:return [(a,b,c)for a,b,c in [(1.26,.056,.28),(.93,.059,.25),(.71,.035,.23),(1.54,.013,.26),(1.8,.022,.23),(.53,.049,.18)]]
 else:return [(a,b,c)for a,b,c in [(1.46,.036,.26),(.97,.005,.28),(1.16,.037,.24),(.64,.02,.28),(1.67,.022,.18)]]
def papel(d,p):
 rad,mar,slope=p;t=d['step']
 wet=d['wet'];real=d['real']
 G=d['h'];J=d['j'];S=d['sd'];W=d['lv'];U=d['lf'];R=d['dist']
 X,Z=d['x'],d['z'];prot=d['protected'];out=d['out'];inn=d['inw'];pc=d['phys']
 near=d['dist']
 sm=lambda u,f:ga(u,f/t)
 mx=lambda u,f:maximum_filter(u,size=1+2*round(f/t))
 # Esquina de tierra o lengua de agua. Abrir la tangente antes de que el talud existente invada la curva.
 g=sm(S,rad);mid=len(g)//2;cross=float(g[mid,mid])
 g1=g/np.maximum(np.hypot(*np.gradient(g,t)),.70)
 a0=1.37*rad+.55
 a1=a0+.97
 l=1.-fade((R-a0)/.96)
 dis=g1-S
 # Ajuste unilateral de la nueva curva que mantiene entera la rasante anterior y deja anchura en ambos sentidos.
 peak=np.max(np.where((R<.61)&(abs(S)<.094),dis,-999.))
 pad=mar+max(peak,.0)*.985
 n=.031*np.cos(.74*X+.61*Z)+.024*np.cos(.48*Z-.52*X)
 edge=(S+(dis-(pad+n*.32))*(1.-fade((R-.48*rad)/(.57+rad*1.67))))
 if cross>0:
  edge=g1-(pad+n*.26)
  edge=S+(edge-S)*(1.-fade((R-max(.51,rad*.86))/(rad*1.35+.37)))
 h=sm(W,.119)-slope*edge
 # Perfil de playa achaflanada, unido con el talud por el lado seco de la arista.
 d0=fade((out-.12)/.77)
 h=(1.-d0)*h+d0*np.minimum(h,sm(G,.41)+.023+.61*n)
 # Cubrir sólo el arco interior, evitando introducir un escalón en la salida o una cresta paralela.
 cap=np.minimum(.75,mx(pc,1.14)*.535)
 core=sm(fade((pc-cap+.181)/.244),.129)
 h=np.minimum(h,U+.83*(1.-core)-.069*core+np.maximum(0.,-.12-S)*.19)
 h=np.minimum(h,np.maximum(G+.27+fade((.09-out)/.11)*.34,W+.102))
 h-=.31*fade((out-.71)/.71)
 h-=.27*fade((inn-1.11)/.66)
 gate=fade((prot-.385)/.71)*l
 h=np.minimum(h,G-.048+np.maximum(0.,h-G+.048)*gate)
 h-=.20*fade((.71-prot)/.43)+.13*fade((R-a0-.40)/.55)
 return h
def moldeR(d,Y,st):
 x,z=d['centro']
 n=round(5.3/st);u=st*np.arange(-n,n+1)
 X,Z=np.meshgrid(x+u,z+u)
 X=X+st*.118*np.sin(.86*X+.47*Z);Z=Z+st*.092*np.sin(.83*Z-.63*X)
 a=lambda f:eval2(d,f,X,Z)
 y=a(Y);G=a(d['h']);J=a(d['j']);F=alturas(X,Z);lo=np.minimum(G,J)
 dry=a(d['out']);P=a(d['protected'])
 keep=(y>lo+.001)&(P>st*1.62)
 if not keep.any():return np.empty((0,3,3))
 y=np.clip(y,np.maximum(lo-.097,F-.069),np.where(keep,lo+.91,lo-.019))
 y=np.where(P<st*1.72,np.minimum(y,lo-.047),y)
 pts=np.c_[X.ravel(),y.ravel(),Z.ravel()]
 tri=gridfaces(*X.shape)
 take=keep.ravel()[tri].any(1)
 tri=tri[take]
 assert not any([keep[0].any(),keep[-1].any(),keep[:,0].any(),keep[:,-1].any()])
 return pts[tri]
def checkR(d,t):
 X,Z,G,J,W,U=[d[u]for u in ('x','z','h','j','w','u')]
 st=d['step'];x,z=d['centro'];R=d['dist']
 Add=raster(t,x,z,st,len(X)) if len(t)else np.full_like(G,-90.)
 accepted=True;stats={}
 if len(t):
  guard=d['guard']
  if not guard.is_empty and np.any(sh.intersects(guard,sh.polygons(t[:,:,::2]))):accepted=False
 for k,water,surface,base in [('v',W,G,d['wet']),('f',U,J,d['real'])]:
  top=np.maximum(surface,Add)
  q=water>top+.008
  erase=base&~q
  area=float(erase.sum()*st*st)
  width=edt(base)*st;nextw=edt(q)*st
  for a,b in [(0.,0.),(.45,.32),(.76,.57),(1.12,.825)]:
   pre,n=ndi.label(width>a);post=ndi.label(nextw>b)[0]
   for j in np.unique(pre[erase])if a==0. else range(1,n+1):
    if j==0:continue
    ix=pre==j
    if ix.sum()*st*st<.3:continue
    hits=np.bincount(post[ix])[1:]
    if (hits*st*st>.18).sum()>1 or hits.max(initial=0)<ix.sum()*(.86 if not a else .63):accepted=False
  ang0=ang(d,q,2.1);v=ang(d,q,4.0)
  exposure=float(np.sum((water-top>.125)&q&~ndi.binary_erosion(q)&(R<3.96))*st)
  if area>5.28:accepted=False
  stats[k]=dict(c=ang0,a=v,m2=round(area,3),expuesto_m=round(exposure,3))
 slope=np.hypot(*np.gradient(np.maximum(Add,G),st))
 slope0=np.hypot(*np.gradient(G,st))
 made=Add>G+.001
 high=float(slope[made&(slope>slope0+.03)].max(initial=0))
 if high>.884:accepted=False
 stats.update(pendiente=round(high,4),valido=bool(accepted),caras=len(t))
 return stats
def ranking(q):
 v,f=[q[j]for j in ('v','f')]
 return sum(w*(.72*a['c'][0]+.023*a['c'][1]+.45*a['a'][0]+.021*a['a'][1]+.81*a['m2']+4*a['expuesto_m'])for w,a in [(1.,v),(.255,f)])+.0019*q['caras']+9*max(0.,q['pendiente']-.52)
def local(name,folder=F/'R1',st=.235):
 k,i=ids0[name];d=info(k,i,.065)
 a=puesto(d)
 pre=checkR(d,[])
 options=[];best=(ranking(pre),-1,None,pre)
 for j,p in enumerate(params(a['tipo'])):
  y=papel(d,p)
  t=moldeR(d,y,st)
  q=checkR(d,t)
  sc=ranking(q)
  if q['valido']and sc<best[0] and q['v']['c'][0]<pre['v']['c'][0]-3.2 and q['f']['c'][0]<pre['f']['c'][0]+6.5:
   best=(sc,j,t,q)
  options.append(q)
 sc,j,t,q=best
 folder.mkdir(exist_ok=True,parents=True)
 if t is not None:
  f=folder/(name+'.npy')
  if not f.exists():np.save(f,t)
  assert np.array_equal(t,np.load(f))
 record=dict(nombre=name,coordenadas=d['centro'],referencia=pre,eleccion=j,valores=q,candidatos=options)
 save(folder/(name+'.json'),record)
 print(name,round(pre['v']['c'][0]),'->',round(q['v']['c'][0]),'fis',round(pre['f']['c'][0]),round(q['f']['c'][0]),q['caras'],flush=True)
 return record
if __name__=='__main__':
 cambiar(bajo)
 for n in sys.argv[1:]or ids0:local(n)
