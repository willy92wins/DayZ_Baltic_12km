from alamedas import *
def preparar(g,ancho=9.,paso=.5):
 # Corredor alrededor de la llegada a pie. El itinerario sigue el suelo pisado
 # siempre que el espacio a la altura de los hombros y bajo las ramas lo permita.
 p=g.p
 L=cum(p)[-1];pl=equi(p,.21)
 xz=np.floor(pl.min(0)/paso)*paso-ancho-3.
 mx=pl.max(0)+ancho+3.
 x,z=np.ceil((mx-xz)/paso).astype(int)+3
 m=Image.new('L',(x,z));ImageDraw.Draw(m).line((np.rint((p-xz)/paso).astype(int)).ravel().tolist(),1,width=int(ancho*2/paso))
 mm=ndi.binary_dilation(np.array(m),iterations=2)
 i,j=np.where(mm)
 q=xz+np.c_[j,i]*paso
 vals=cKDTree(pl).query(q)[0]
 ok=(vals<ancho)&~g.mascara(q)
 i=i[ok];j=j[ok];q=q[ok];l=vals[ok]
 ref=cKDTree(q).query(p[[0,-1]])[1]
 q[ref]=p[[0,-1]]
 crop=grid(*q.T)
 red=g.a.red[crop]
 cost=1.0+.037*l*l+.28*(red==0)
 # El contorno de un humedal no coincide con los centros de celda. Aplicar distancia de
 # resguardo antes de suavizar aquí evita rozar una celda no transitable en las curvas.
 for r,k in [(.29,53.),(.62,2.4),(1.01,.57)]:
  pasos=np.array([[r,0],[-r,0],[0,r],[0,-r],[r,r],[r,-r],[-r,r],[-r,-r]])
  cost+=k*np.logical_or.reduce([g.mascara(q+d)for d in pasos])
 cost[ref]=1.
 # Cruzar el carril por el centro de las tablas de E4 o por el eje peatonal existente en Gdov.
 if g.orig['pasos']:
  k0=g.orig['pasos'][0];u=q-k0
  valor=g.a.cruces['E4']['normal'] if g.k=='L0100' else next(v['dir']for v in read(D/'pasos.json')if leng(np.array(v['p'])-k0)<.01)
  cost+=np.maximum(0.,abs(u@perp(np.array(valor)))-.26)**2*15.*(leng(u)<4.4)
 rg=g.muestra(q)
 ids=np.full(mm.shape,-1,'i');ids[i,j]=np.arange(len(i))
 ii=[];jj=[]
 for dx,dz in ((1,0),(0,1),(1,1),(1,-1),(2,1),(2,-1),(1,2),(1,-2)):
  cand=np.where(ids[i+dz,j+dx]>=0)[0];fin=ids[i[cand]+dz,j[cand]+dx]
  mid=(q[cand]+q[fin])*.5
  flag=~g.mascara(mid)
  if dx and dz:
   flag&=~g.mascara((q[cand]+mid)*.5)&~g.mascara((q[fin]+mid)*.5)
  ii.append(cand[flag]);jj.append(fin[flag])
 a=np.hstack(ii);b=np.hstack(jj)
 d=leng(q[a]-q[b]);z=suelo(q,g.a.t)
 gr=np.abs(z[a]-z[b])/d
 if g.k in ('L0000','L2339','L2124','L0089'):
  traza=[z[a],*(suelo((1.-u)*q[a]+u*q[b],g.a.t)for u in (.25,.5,.75)),z[b]]
  gr=np.max(abs(np.diff(traza,axis=0)),axis=0)*4/d
 def buscar(d0=2.24,p0=1.24,h0=.91,f0=.146,cluster=1.):
  k=cost+cluster*(np.maximum(0.,np.array([d0,p0,h0])-rg)**2)@[5.,26.,28.]
  c=(.5*(k[a]+k[b])+12.*gr**2+3600.*np.maximum(0.,gr-f0)**2)*d
  red=csr_matrix((c,(a,b)),shape=(len(q),)*2)
  dist,ant=dijkstra(red,indices=int(ref[0]),directed=False,return_predecessors=True)
  ix=ref[-1];assert np.isfinite(dist[ix]),g.k
  xs=[ix]
  while ix!=ref[0]:
   ix=ant[ix];assert ix>=0
   xs.append(ix)
  return q[np.asarray(xs[::-1])]
 return buscar

def curva(p,radio):
 q=equi(p,.275);z=smooth(q,radio/.275)
 n=min(int(7.5*radio/.275),len(q)//2)
 for j in (0,-1):
  w=np.arange(n)if j==0 else -1-np.arange(n)
  f=(1.-fundir(np.arange(n)/(n-1)))[:,None]
  z[w]+=f*(q[j]-z[j])
 return np.round(np.array(sh.simplify(sh.LineString(z),.066).coords),3)
def ruta(g):
 f,v=g.diagnostico(g.p)
 if not v and f['maxima']<16. and f['invasion']==0 and not len(f['pasos']):return g.p,f
 solve=preparar(g)
 opciones=[]
 for pars in [(2.26,1.33,1.03,.138,1.),(2.48,1.64,1.28,.116,3.),(2.13,1.32,.93,.12,4.)]:
  p=solve(*pars)
  for rad in (2.12,1.61,1.07,.695,.48):
   q=curva(p,rad);t,_=g.diagnostico(q)
   if t['invasion']>0 or len(t['pasos'])!=len(g.orig['pasos']):continue
   coste=1e4*t['pies']+400*t['otros']+6000*max(0.,.9-t['tronco'])+2000*max(0.,.57-t['ramaje'])+1200*max(0.,1.61-t['raiz'])
   coste+=18.*max(0.,t['maxima']-16.)+.05*t['metros']+.12*(100.-t['proporcion'])-2.7*rad
   opciones.append((coste,q,t))
  if opciones and min(a[0]for a in opciones)<.05*f['metros']+6:break
 if not opciones:return g.p,f
 return min(opciones,key=lambda x:x[0])[1:]
def revision(fichero='lazos1.json',casos=()):
 a=Laderas();todos={};stats={}
 for k,u in a.urb.items():
  if casos and k not in casos:continue
  g=a.tramo(k);p,f=ruta(g);g.informe(p)
  assert np.array_equal(p[[0,-1]],g.p[[0,-1]])
  todos[k]=dict(u,p=p,metros=round(f['metros'],1),pendiente=round(f['maxima'],1),pies=f['pies'],arbustos=f['otros'],
   desnivel=round(f['altura'],2),por_camino=round(f['proporcion']),pasos=f['pasos'])
  stats[k]=f
 save(real/fichero,dict(rutas=todos,datos=stats))
