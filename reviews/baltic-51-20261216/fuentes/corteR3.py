from cantoR3 import *
from curso25 import qp,cv
def marcos(d):
 X,Z,S,R=[d[k]for k in ('x','z','sd','dist')];st=d['step']
 center=len(S)//2
 a,b=np.gradient(ga(S,.741/st))
 normal=np.array([b[center,center],-a[center,center]])
 normal/=lens(normal)
 B=cv(normal);pt=np.stack([X,Z],-1)-d['centro']
 return B,normal,pt@B,pt@normal
def ribera(d):
 B,A,T,V=marcos(d)
 u=np.linspace(-4.15,4.15,101);v=np.linspace(-4.60,4.60,351)
 q=np.asarray(d['centro'])+u[:,None,None]*B+v[None,:,None]*A
 g=eval2(d,d['sd'],q[:,:,0],q[:,:,1])
 r,b=np.where((g[:,1:]>0)&(g[:,:-1]<=0.))
 v0=v[b]-g[r,b]*(v[1]-v[0])/(g[r,b+1]-g[r,b])
 u0=np.argmin(abs(u))
 j=np.flatnonzero(r==u0)
 if not len(j):return
 base=np.full(len(u),np.nan)
 base[u0]=v0[j[np.argmin(abs(v0[j]))]]
 for sig in (-1,1):
  for i in range(u0+sig,len(u)if sig==1 else -1,sig):
   j=np.flatnonzero(r==i)
   if not len(j):break
   c=base[i-sig]
   cand=v0[j[np.argmin(abs(v0[j]-c))]]
   if abs(cand-c)>.47:break
   base[i]=cand
 sl=np.isfinite(base)
 return u[sl],base[sl],T,V
def curva(d,rad,cap,mar):
 q=ribera(d)
 if q is None:return
 s,h,T,V=q
 if len(s)<23:return
 B=np.eye(len(s));ds=s[1]-s[0]
 u=np.diff(B,axis=0)/ds;v=np.diff(u,axis=0)/ds;w=np.diff(v,axis=0)/ds
 # Curva unilateral. Minimizar la curvatura sin construir más de 1 m de playa desde el borde actual.
 F=np.vstack((B,.049*u,rad**2*v,rad**3*.25*w))
 r=fade(np.minimum(s-s[0],s[-1]-s)/1.57)
 prep=np.abs(np.gradient(h,ds)).clip(0,1.7)
 yes=cap*(1.+.22*prep)
 hi=np.minimum(1.37,yes)*r+.006
 lo=mar*r
 A=np.vstack((B,-B));b=np.hstack([h+hi,-h-lo])
 val=qp(h,F,np.r_[h+r*.016,np.zeros(len(F)-len(B))]-F@h,B[[0,-1]],A,b)
 bound=T.clip(*s[[0,-1]])
 curve=np.interp(bound,s,val)
 m=np.gradient(val,ds)
 orient=np.interp(bound,s,m).clip(-2.39,2.39)
 gap=V-curve
 distance=gap/np.sqrt(1.+orient**2)
 return distance,np.minimum(T-s[0],s[-1]-T),s,val,h
def campo(d,p):
 rad,mar,k=p
 ans=curva(d,rad,.93,mar)
 if ans is None:return None
 edge,dr,s,goal,old=ans
 st=d['step'];G=d['h'];J=d['j'];S=d['sd'];W=d['lv'];U=d['lf'];R=d['dist']
 X,Z=d['x'],d['z'];prot=d['protected'];out=d['out'];inn=d['inw'];pc=d['phys']
 sm=lambda u,f:ga(u,f/st)
 mx=lambda u,f:maximum_filter(u,size=1+2*round(f/st))
 # Una pequeña artesa sigue el agua local. Dejar enterrado todo el borde seco y el pie de la grava.
 y=W-k*edge
 rise=np.minimum(.014+.052*fade(out/.6),.053)
 h=np.minimum(y,sm(G,.27)+.14+.68*fade((.13-out)/.23))
 h=(1.-fade((out-.04)/.69))*y+fade((out-.04)/.69)*np.minimum(y,sm(G,.39)+rise)
 h=np.minimum(h,G+.635)
 release=fade((inn-.23)/.99)
 h-=.31*fade((out-.53)/.79)+.27*fade((inn-1.11)/.66)
 # El pie queda antes del hilo de agua de contacto. Su profundidad no se aplana en la garganta.
 cap=np.minimum(.97,mx(pc,1.23)*.557)
 core=sm(fade((pc-cap+.161)/.273),.12)
 h=np.minimum(h,U+.97*(1.-core)-.075*core+np.maximum(0.,-.12-S)*.19)
 w=fade((prot-.315)/.64)*fade((dr-.12)/.77)*fade((5.06-R)/1.36)
 h=G-.046+np.maximum(0.,h-G+.046)*w
 h-=.21*(1.-fade((prot-.28)/.46))+.09*fade((R-4.1)/.61)
 h-=.37*fade((abs(edge)-1.44)/.91)
 return h
def fit(name,folder=F/'R3',st=.237):
 k,i=ids0[name];d=info(k,i,.065)
 a=puesto(d)
 pre=checkR(d,[])
 options=[];best=(ranking(pre),-1,None,pre)
 for j,p in enumerate([(1.6,.044,.243),(1.91,.039,.194),(1.42,.045,.238),(2.18,.041,.22),(1.05,.075,.254),(.78,.059,.209)]):
  y=campo(d,p)
  if y is None:break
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
 for n in sys.argv[1:]or ids0:fit(n)
