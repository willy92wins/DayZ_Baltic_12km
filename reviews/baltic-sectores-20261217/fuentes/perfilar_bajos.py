from contacto_litoral import *
from perfilar_franja import GEO,AR
def vecindad():
 u=[]
 for g,a in zip(GEO,AR):
  for p in np.unique(g):
   u.append((a-p,g-p))
 a=np.stack([q[0]for q in u])
 b=np.stack([q[1]for q in u])
 assert len(a)==12 and len(np.unique(a,axis=0))==12
 return a,b
ar,adj=vecindad()
def limites(x,modo):
 t=x['t'];ok=x['seguro'].copy()
 n=x['nivel']
 ra=datos();ids,co=ra['indices'],ra['pesos']
 r0=t.ravel()[ids];y=(r0*co).sum(1)
 cat=read(E/'especies.json')
 esp=np.array([cat[str(j)]['tipo']for j in ra['modelo']])
 lim=np.where(esp=='tronco',0.,np.where(esp=='carrizo',.072,.174))
 ad=n.ravel()[ids]
 nivel=np.where(ad>0,ad,0).max(1)
 protect=np.maximum(y-np.where(nivel==.75,.95,nivel+.11),0.)
 lim=np.minimum(lim,protect)
 if modo=='libre':lim.fill(0.)
 # Presupuesto por pie, incluso en las celdas compartidas.
 uso=ok.ravel()[ids]&(co>1.e-10)
 queda=(lim/np.maximum(1,uso.sum(1)))[:,None]/np.maximum(1.e-12,co)
 maximo=np.where(t<n,.455,np.minimum(.57,.42+abs(t-n)*.34))
 if '--cunas' in sys.argv:maximo=np.where((t<n)&(n==.75),.848,maximo)
 maximo=np.minimum(maximo,np.maximum(0.,t-n+1.025))
 np.minimum.at(maximo.ravel(),ids[uso],queda[uso])
 maximo[~ok]=0.
 p=read(WRK/'candidatos.json')
 nodos=np.array([v['vertices']for v in p if (maximo.ravel()[v['vertices']]>.0015).any()]).ravel()
 cerca=np.zeros_like(t,bool);cerca.ravel()[nodos]=True
 mask=(maximo>.0015)&ndi.maximum_filter(cerca,3)
 # Cota crítica costera y por lo menos una cara a cada lado a lo largo del arco de acción.
 ix=np.flatnonzero(mask);k=t.ravel()[ix[:,None]+np.r_[0,HX]]
 leve=n.flat[ix];delta=np.where(leve==.75,.10,0.)
 ix=ix[(k.min(1)<=leve+delta)&(k.max(1)>=leve-delta)]
 return ix,maximo.flat[ix]
def giros(t,k):
 p=t.ravel()[k[:,None,None,None]+adj]
 g=p[:,:,:,[1,3]]-p[:,:,:,[0,2]]
 vec=g/np.maximum(np.linalg.norm(g,axis=-1,keepdims=True),1.e-14)
 return ((vec[:,:,0]-vec[:,:,1])**2).sum(-1)
def perfiles(t,ix,val,lev,ref=None):
 # Un cambio de un vértice solo afecta a doce aristas. Al optimizar grupos disjuntos, se actualizan sus dos caras a la vez.
 p0=t.ravel()[ix[:,None,None,None]+adj]
 g0=p0[:,:,:,[1,3]]-p0[:,:,:,[0,2]]
 p=val[:,:,None,None,None]
 g=g0[:,None]+(p-t.flat[ix][:,None,None,None,None])*((adj[:,:,[1,3]]==0).astype(float)-(adj[:,:,[0,2]]==0))
 gx=g[:,:,:,0,0];gy=g[:,:,:,0,1];hx=g[:,:,:,1,0];hy=g[:,:,:,1,1]
 nx=gx*gx+gy*gy;ny=hx*hx+hy*hy
 d2=2.-2.*np.clip((gx*hx+gy*hy)/np.sqrt(np.maximum(1.e-20,nx*ny)),-1.,1.)
 q0=t.ravel()[ix[:,None,None]+ar].astype(float)
 q=np.where(ar==0,val[:,:,None,None],q0[:,None])
 left=np.minimum(q[:,:,:,0],q[:,:,:,1]);right=np.maximum(q[:,:,:,0],q[:,:,:,1])
 # Coste repartido entre la orilla media y los cuatro estados de la ola.
 mid=(left<=lev[:,None,None])&(right>lev[:,None,None])
 plus=np.zeros_like(d2)
 for nivel in (.65,.7,.8,.85):plus+=(left<=nivel)&(right>nivel)&(lev[:,None,None]==.75)
 w=mid*1.6+plus*.41
 pen=d2+1.5*np.maximum(0,d2-.14)**2+1.65*np.maximum(0,d2-.55)**2+.66*(d2>1.)+.32*(d2>.586)
 diff=np.maximum(0.,np.maximum(nx,ny)-np.maximum(1.45**2,(g0[:,None]**2).sum(-1).max(-1)))
 energia=w*pen+.61*diff*diff
 if ref is not None:
  c2,iz,de=ref
  empeora=np.maximum(d2-np.maximum(.355,c2[:,None,:]+.025),0.)
  incremento=np.maximum(d2-.66,0)
  aprox=np.zeros_like(d2)
  for level,valor in zip([lev,.65,.7,.8,.85],[1.55,.29,.29,.29,.29]):
   nivel=np.broadcast_to(level,lev.shape)[:,None,None]
   if isinstance(level,float):nivel=np.where(lev[:,None,None]==.75,nivel,-9999.)
   ahora=(left<=nivel)&(right>nivel)
   antes=(iz[:,None,:]<=nivel)&(de[:,None,:]>nivel)
   nuevos=ahora&(d2>1.)&((~antes)|(c2[:,None,:]<=1.))
   if '--nomas'in sys.argv:
    extra=.00001 if '--duro'in sys.argv else .093
    nuevos|=ahora&antes&(d2>1.)&(d2>c2[:,None,:]+extra)
   aprox+=valor*(nuevos*(1.e6 if '--sinpico'in sys.argv else 6.5) + ahora*np.where(antes,7.*empeora**2,4.7*incremento**2))
  energia+=aprox
 return energia.sum(-1),d2,mid
def cambio_simple(t,ix,lev,cota,base):
 p=t.ravel()[ix[:,None]+HX]
 # Un solo arco de agua y otro de tierra en la estrella del vértice = se mueve el borde sin crear charcos ni cortar islas.
 prohibido=np.zeros_like(cota,bool)
 for nivel in [lev,.65,.70,.80,.85,1.]:
  v=np.broadcast_to(nivel,lev.shape)
  wet=p<v[:,None];simple=((wet!=np.roll(wet,1,1)).sum(1)==2)&(wet.sum(1)>=2)
  cambia=(cota<v[:,None])!=(t.flat[ix]<v)[:,None]
  prohibido|=cambia&~simple[:,None]
  prohibido|=(abs(cota-v[:,None])<.014)&(cota!=base[:,None])&(abs(cota-v[:,None])+1.e-8<abs(base-v)[:,None])
 # Examinar todos los intervalos intermedios que atraviesa la subida y bajada del mar, incluso entre dos muestras.
 cortes=np.sort(np.clip(np.column_stack([p,np.full(len(ix),.50),np.full(len(ix),1.01)]),.50,1.01),axis=1).astype(float)
 actual=t.flat[ix].astype(float)[:,None]
 mi=np.minimum(actual,cota);ma=np.maximum(actual,cota)
 for a,b in zip(cortes.T,cortes.T[1:]):
  wet=p<=(a+(b-a)*.5)[:,None]
  simple=((wet!=np.roll(wet,1,1)).sum(1)==2)
  prohibido|=(mi<b[:,None])&(ma>a[:,None])&(mi!=ma)&((~simple)&(b>a)&(lev==.75))[:,None]
 # El lago tiene lámina fija y la orilla antigua no debe bajar al agua del mar.
 prohibido|=(lev[:,None]>1.1)&(cota<1.005)
 return prohibido
def busca(x,modo,vueltas=12,feedback=True,registro=None,semilla=None):
 ix,lim=limites(x,modo)
 t=x['t'].copy();old=t.copy()
 if semilla is not None:t[:]=semilla
 base=old.flat[ix].astype(float)
 lev=x['nivel'].flat[ix]
 area=ix%3+3*((ix//Z)%3)
 coste=[]
 for rep in range(vueltas):
  inc=0;mej=0
  for g in np.random.default_rng(451+rep).permutation(9):
   i=np.flatnonzero(area==g);u=ix[i];maximo=lim[i];y=base[i];nv=lev[i]
   if not len(u):continue
   assert cKDTree(mundo(u)).query(mundo(u),k=2)[0][:,1].min()>=18.
   actual=t.flat[u]
   prop=np.column_stack([actual,y[:,None]-maximo[:,None]*np.linspace(0,1,29),actual[:,None]+np.linspace(-.024,.024,17),nv[:,None]+np.array([-.278,-.18,-.116,-.084,-.064,-.036,-.018,.016,.034,.065,.084,.116])])
   if '--fino'in sys.argv:
    prop=np.column_stack([prop,y[:,None]-maximo[:,None]*np.linspace(.025,1.,91),actual[:,None]+np.linspace(-.003,.003,17)])
   prop=np.clip(prop,y[:,None]-maximo[:,None],y[:,None]).astype('f').astype(float)
   prop[:,0]=actual
   err=cambio_simple(t,u,nv,prop,y)
   ref=None
   if '--suave'in sys.argv:
    extremos=old.ravel()[u[:,None,None]+ar]
    ref=(giros(old,u),extremos.min(-1),extremos.max(-1))
   a,gir,mi=perfiles(t,u,prop,nv,ref)
   value=a+3.4*(prop-y[:,None])**2+.085*np.minimum(1.,np.abs(prop-y[:,None])/.045)
   value[err]=np.inf
   assert np.all(np.isfinite(value[:,0]))
   j=value.argmin(1);y1=value[np.arange(len(i)),j]
   nueva=prop[np.arange(len(i)),j]
   mej+=np.sum(value[:,0]-y1)
   inc+=np.sum(nueva!=actual)
   if registro is not None:
    for a0,b0,c0 in zip(u,actual,nueva):
     if b0!=c0:registro.append((int(a0),float(b0),float(c0)))
   t.ravel()[u]=nueva
  if feedback:print('Vuelta',rep,'bajan',int(inc),'ganancia',round(mej,2),flush=True)
  coste.append([inc,mej])
  if not inc:break
 assert (t<=old).all() and np.max(old.flat[ix]-t.flat[ix]-lim)<1.e-6
 print('Ajustes',np.sum(t!=old),len(ix),float(np.max(old-t)),flush=True)
 return t,ix,coste
def aristas(t,nv,ix):
 pre=np.unique((ix[:,None,None]+ar).reshape(-1,2),axis=0)
 # Geometría exacta del par de caras a ambos lados de la arista.
 orig=pre[:,0]
 o=np.searchsorted([1,Z,Z+1],pre[:,1]-pre[:,0])
 assert np.all((orig[:,None]+AR[o])==pre)
 j=orig[:,None,None]+GEO[o]
 h=t.ravel()[j].astype(float)
 a=h[:,:,[1,3]]-h[:,:,[0,2]]
 g=np.linalg.norm(a,axis=-1)
 unit=a/np.maximum(g[:,:,None],1.e-14)
 giro=np.rad2deg(2*np.arcsin(np.minimum(1.,np.linalg.norm(unit[:,0]-unit[:,1],axis=1)*.5)))
 levels=nv.ravel()[j]
 mapa=np.zeros_like(t,bool);mapa.flat[ix]=True
 lvl=np.where(mapa.ravel()[j],levels,0).max((1,2))
 assert (lvl>0).all()
 h=t.ravel()[pre]
 muestras=[]
 for off in [0.,-.1,-.05,.05,.1]:
  y=lvl+off
  sel=(h.min(1)<=y)&(h.max(1)>y)
  if off:sel&=lvl==.75
  p=pre[sel]
  u,v=t.ravel()[p].T
  a=(y[sel]-u)/(v-u);q=mundo(p[:,0])*(1.-a[:,None])+mundo(p[:,1])*a[:,None]
  muestras.append((q,giro[sel],p))
 return muestras
def resultado(x,t,ix,ver=True):
 old=x['t'];n=x['nivel']
 a=aristas(old,n,ix);b=aristas(t,n,ix)
 for i,((pa,ga,_),(pb,gb,_))in enumerate(zip(a,b)):
  if ver:print(i,len(ga),len(gb),[(k,int(sum(ga>k)),int(sum(gb>k)))for k in (30,45,60,90,120,150)],flush=True)
 if ver:print('Cambian de lado',[(u,int(np.sum((t<u)!=(old<u))))for u in (.65,.70,.75,.80,.85,1.)],flush=True)
 return a,b
if __name__=='__main__':
 from dibuja_costera import lugares,esquema
 x=cargar()
 for modo in [v for v in sys.argv[1:]if not v.startswith('--')]:
  t,ix,c=busca(x,modo)
  aa,bb=resultado(x,t,ix)
  esquema({**x,'t':t},t,lugares,'opcion_'+modo+('_fi'if '--sinpico'in sys.argv else '')+('_cu'if '--cunas'in sys.argv else '')+('_re'if '--suave'in sys.argv else ''),marcas=False)
