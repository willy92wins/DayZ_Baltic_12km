from verde import *
from anclas import modelo
import scipy.sparse as sparse
# Estrella de un nodo del WRP. El lado común de las dos caras de una celda va de NO a SE.
HEX=matriz([[-6,0],[-6,6],[0,6],[6,0],[6,-6],[0,-6],[-6,0]])
def proteccion():
 # Solo se inmovilizan los apoyos reales, incluidos los triángulos por debajo del balasto.
 mm=masks()
 fijo=np.logical_or.reduce([mm[k] for k in ('hum','situacion_agua','situacion_reserva','situacion_navegable','situacion_apoyos','litoral_wet','zonasv_agua','zonasv_orillas','zonas2_agua')])
 componentes=[]
 for k in 'MU':
  q=pl(k)
  for ob in q['o'][~q['veg']]:
   n=nombres()[ob['model']]
   if '/rail/'not in n and '/via/'not in n:continue
   p=modelo(n);assert sha(p)==read(D0/'anclas.json')['datos'][n]
   m=od.ODOL.from_bytes(p.read_bytes(),strict=True)
   verts=[]
   for l in [m.lods[0],nearlod(m,1e13),nearlod(m,3e15)]:
    if l and l.vertices:verts.append(vertices(l,np.zeros(3))@ob['matrix'][:9].reshape(3,3)+ob['matrix'][9:])
   geo=sh.convex_hull(sh.multipoints(xz(np.vstack(verts)))).buffer(.5)
   ind,nd=nodes(geo.bounds,6.1)
   ix=sh.intersects(geo,sh.polygons(nd[:,None,:]+HEX))
   fijo[ind[0][ix],ind[1][ix]]=True
   componentes.append((n,geo))
 return fijo,componentes
def clave(o):return o.serie if o.uso=='calle'or o.serie in ('Ma','Mb','Mc','Md','Me')else o.ref
def apoyos(o):
 s=o.huella if o.futuro else sh.convex_hull(sh.union_all([o.cuerpo,o.solido]))
 return s
def muestras(o):
 r=apoyos(o)
 ls=sh.get_coordinates(sh.segmentize(r,1.2))
 return np.vstack([np.asarray([o.p]),ls[:-1],*[np.array([p-.85*n,p,p+.38*n]) for p,n in o.puertas]])
def suelo_base(o):
 h=suelo(muestras(o));return float(np.median(h))
# Medias de los conjuntos de entrada, a confirmar al resolver las cotas comunes.
GUIA={'Ma':5.47,'Mb':5.63,'Mc':4.92,'Md':5.68,'Me':5.73,'M01':5.86,'Mf1':5.43,'Mf2':5.2,'Ms3':5.33,'Ms5':4.08,
 'B01':8.17,'Ba9':8.13,'Ba10':8.68,'Ba11':9.04,'U01':1.985,
 'Us1':2.046,'P01':8.45,'Ps1':6.53,'Ps2':10.2,'Ps3':8.32,'Ps4':7.75,'Ps5':10.0}
def interp(p,ix):
 q=matriz(p);x,z=q[:,0]/6,2047-q[:,1]/6
 j,i=np.floor(x).astype('i'),np.floor(z).astype('i');u=x-j;v=z-i
 ind=np.stack([ix[i,j],ix[i+1,j+1],ix[i+1,j],ix[i,j+1]],1)
 assert ind.min()>=0
 return ind,np.stack([1-np.maximum(u,v),np.minimum(u,v),np.maximum(v-u,0),np.maximum(u-v,0)],1)
def lineal(geom,step):
 n=int(np.ceil(geom.length/step))+1
 return sh.get_coordinates(sh.line_interpolate_point(geom,np.linspace(0,geom.length,n)))
def modelo_cotas(loc,items,bloqueado):
 from scipy.sparse.linalg import spsolve
 v=V[loc];ix,nodos=nodes(v,98)
 nv=len(nodos);y0=alturas()[ix].astype(float)
 index=np.full(alturas().shape,-1,dtype='i');index[ix]=np.arange(nv)
 ob=[o for o in items if o.loc==loc]
 fund=[o for o in ob if o.permanente or o.uso in ('calle','carga')or o.ref in ('P-a21','P-a25','Ba8-wc','Ba11-wc','Ua1-wc','P-a23','P-a24')]
 gs=defaultdict(list)
 for o in fund:gs[clave(o)].append(o)
 claves=list(gs);gkey={k:nv+i for i,k in enumerate(claves)}
 base=np.r_[y0,[GUIA.get(k,np.mean([suelo_base(o)for o in ls]))for k,ls in gs.items()]]
 A=[];B=[];no=[]
 def cond(ind,coef,x,weight):
  k=np.asarray(ind,dtype='i')
  if not k.size:return
  if k.ndim==1:k=k[:,None]
  assert k.min()>=0
  wt=np.broadcast_to(weight,len(k)).reshape(-1,1)
  A.append(k)
  B.append(wt*np.broadcast_to(coef,k.shape))
  no.append(np.broadcast_to(x,len(k))*wt[:,0])
 def valor(uv,val,peso):
  ii,w=interp(uv,index);cond(ii,w,val,peso)
 def agrup(uv,j,wt):
  ii,w=interp(uv,index)
  cond(np.c_[ii,np.full(len(ii),j)],np.c_[w,-np.ones(len(ii))],0.,wt)
 # Recorte geométrico para aplicar la mejora exclusivamente en la vecindad de obra.
 formas=[o.huella for o in fund]
 if loc!='U':
  for paso in calles_loc(loc):
   if paso.nom=='P-playa':continue
   formas.append(paso.libre)
 compuesto=sh.union_all(formas)
 dist=sh.distance(compuesto,sh.points(nodos))
 libres=(~bloqueado[ix])&(dist<30)&(y0>1.55)
 if loc=='U':libres&=(dist<9)&(y0>1.78)
 # El interior de cada parcela mantiene el nivel local. Entre frentes se minimiza curvatura.
 cond(np.arange(nv),1.,y0,(.72+(dist/16)**2)*(.89 if loc!='U'else 5.))
 posibles=np.flatnonzero(dist<37.)
 a,b=ix[0][posibles],ix[1][posibles]
 for u,v in [(0,1),(1,0),(1,1),(1,-1)]:
  ii=index[a-u,b-v];jj=index[a+u,b+v]
  fac=(1.68 if loc!='U'else .78)/(abs(u)+abs(v))
  cond(np.stack([ii,posibles,jj],1),[1,-2,1],(y0[ii]+y0[jj]-2*y0[posibles])*np.clip(dist[posibles]/18,.08,.96),fac)
  cond(np.stack([posibles,jj],1),[-1,1],(y0[jj]-y0[posibles])*.88,.31*fac)
 for k,ls in gs.items():
  g=gkey[k];ancho=max(o.w for o in ls)
  cond([g],1.,base[g],max(1.7,(ancho*.22))if k not in GUIA else 5.65)
  if k=='Ps1':cond([g],1.,6.54,44.)
  if k=='Us1':cond([g],1.,2.046,480.)
  for o in ls:
   objetivo=apoyos(o)
   # Terreno horizontal bajo la planta. Las piezas menores admiten algo de pendiente.
   w=300 if o.futuro else 170 if k=='Ps1'else 79 if o.k in ('misc_greenhouse','misc_polytunnel')else (96 if o.uso in ('vivienda','negocio','calle','taller','carga')else 63 if o.uso=='servicio'else 39)
   boca=np.asarray([u for pt,n in o.puertas for u in (pt,pt-.95*n)]).reshape(-1,2)
   if len(boca):agrup(boca,g,31 if w>50 else 12.8)
   ls1=sh.get_coordinates(sh.segmentize(objetivo.exterior,1.0))
   agrup(np.vstack([ls1[:-1],o.p]),g,w*.30)
   # Control de las aristas que cortan las caras del terreno mediante los vértices de su intersección.
   nn=np.flatnonzero(norm(nodos-o.p)<max(o.w,o.l)*.82+9.)
   ids=nn[sh.intersects(objetivo,sh.polygons(nodos[nn,None,:]+HEX))]
   d=sh.distance(sh.points(nodos[ids]),objetivo)
   wt=w*np.where(d<.01,.60,.105*np.exp(-d/1.55))
   cond(np.stack([ids,np.full(len(ids),g)],1),[1.,-1.],0.,wt)
 # Enseres y pavimento comparten pequeñas áreas de apoyo, siempre subordinadas a los edificios.
 for o in ob:
  if o in fund or o.uso in ('verde','cerca','barca')or o.k.startswith(('lamp_','power_pole')):continue
  p=sh.get_coordinates(o.cuerpo)
  if len(p)<3:continue
  ii,w=interp(np.vstack([o.p,p[:-1]]),index)
  cond(np.c_[ii[1:],np.tile(ii[0],(len(ii)-1,1))],np.c_[w[1:],np.tile(-w[0],(len(w)-1,1))],0.,2.8 if o.w+o.l<6 else 3.7)
 for paso in calles_loc(loc):
  if loc=='U':continue
  ll=lineal(paso.linea,3.8)
  if len(ll)<3:continue
  t=np.gradient(ll,axis=0);n=t[:,::-1]*[1,-1]/norm(t)[:,None]
  off=paso.ancho*.45*n
  a,b=interp(np.vstack([ll+off,ll-off]),index)
  i=len(ll);s=4.5 if paso.firme in ('calzada','grava')else 1.25
  cond(np.c_[a[:i],a[i:]],np.c_[b[:i],-b[i:]],0.,s*.7)
  a,b=interp(ll,index)
  cond(np.c_[a[:-2],a[1:-1],a[2:]],np.c_[b[:-2],-2*b[1:-1],b[2:]],0.,s*1.6)
  cond(np.c_[a[:-1],a[1:]],np.c_[b[:-1],-b[1:]],0.,s*.41)
  valor(ll,suelo(ll),.87 if loc=='P'else 1.25)
  if paso.nom=='P-playa':
   z0=suelo(ll)
   iz=ll[:,0]
   d=np.clip((iz-3135)/43.,0,1)
   valor(ll,z0*(1.-d)+d*np.interp(iz,[3140,3150,3160,3172,3178],[6.68,7.40,8.06,8.45,8.55]),np.where(iz>3130,8.,1.))
   cond(np.c_[a[:-2],a[1:-1],a[2:]],np.c_[b[:-2],-2*b[1:-1],b[2:]],0.,26.)
  if paso.nom=='P-carga':
   guia=np.array([5.29,5.31,5.48,5.82,6.23,6.67,7.11,7.52,7.86,8.19,8.45,8.69,8.93,9.11,9.24,9.33,9.38,9.40])
   for xx in (3174,3180):
    zz=np.arange(8736,8797,6)
    valor(np.stack([np.full_like(zz,xx),zz],1),guia[2:2+len(zz)],np.where(zz<=8778,72.,21.))
   for offset in (-2.2,0.,2.2):
    valor(ll+offset*n,np.interp(ll[:,1],8724+np.arange(len(guia))*6.,guia),24.)
  if paso.nom=='P-giro':
   a2=ll[:,0];b2=ll[:,1]
   valor(ll,np.interp(b2,[8754,8760,8773],[6.78,7.13,7.95])+np.clip((a2-3180)/13.,0,1.3)*.74,16.)
  if paso.nom in ('M-taller','M-andén','M-reloj','M-paseo','M-mercado','M-oeste','M-estación','M-plaza','B-camino','P-carga','P-giro'):
   cond(np.c_[a[:-2],a[1:-1],a[2:]],np.c_[b[:-2],-2*b[1:-1],b[2:]],0.,55.)
   pts=lineal(paso.linea,.72)
   ci,cv=interp(pts,index)
   cond(np.c_[ci[:-2],ci[1:-1],ci[2:]],np.c_[cv[:-2],-2*cv[1:-1],cv[2:]],0.,210. if paso.nom in ('P-carga','P-giro')else 98.)
 n=np.concatenate(no);cd=np.cumsum([0]+[len(q)for q in A])
 row=np.concatenate([np.repeat(np.arange(cd[j],cd[j+1]),v.shape[1])for j,v in enumerate(A)])
 col=np.concatenate([q.ravel()for q in A]);data=np.concatenate([q.ravel() for q in B])
 op=sparse.csr_matrix((data,(row,col)),shape=(len(n),len(base)))
 u=np.r_[libres,np.ones(len(claves),bool)]
 t=op[:,u]
 dlt=spsolve((t.T@t).tocsc(),t.T@(n-op@base))
 final=base.copy();final[u]+=dlt
 assert np.isfinite(final).all()
 fs=final[:nv];ids=np.flatnonzero(libres&(abs(fs-y0)>.001))
 return (ix[0][ids],ix[1][ids]),fs[ids],{k:float(final[gkey[k]]) for k in claves}
def nivelar(li):
 bloq,comps=proteccion()
 h=alturas().copy();g={}
 for loc in 'MBUP':
  ix,v,alt=modelo_cotas(loc,li,bloq)
  assert np.all(h[ix]==alturas()[ix])
  h[ix]=v;g.update(alt)
  print(loc,'vértices',len(v),'cambio',np.round(np.percentile(v-alturas()[ix],[0,50,100]),3),flush=True)
 assert not np.any((h!=alturas())&bloq)
 return h,g
def anotar(li,h,g):
 d={}
 for o in li:
  if clave(o) not in g:continue
  y=g[clave(o)]
  ps=muestras(o)
  a=coords(h,ps)-y
  d[o.ref]={'cota':y,'min':float(a.min()),'max':float(a.max()),'extremo':float(np.max(abs(a))),'uso':o.uso}
 for uso in ('reserva','vivienda','negocio','taller','calle','carga','anexo','servicio','detalle'):
  ls=[(k,v)for k,v in d.items()if v['uso']==uso];ls.sort(key=lambda i:-i[1]['extremo'])
  print(uso,' '.join('%s %.3f/%.3f'%(k,v['min'],v['max'])for k,v in ls[:5]))
 print('guía', {k:round(g[k],3) for k in GUIA if k in g})
 return d
def trabajo():
 li=traer()
 h,g=nivelar(li)
 reporte=anotar(li,h,g)
 np.save(D0/'nivel.npy',h)
 (D0/'cotas.json').write_bytes(enc(g))
 (D0/'soleras.json').write_bytes(enc(reporte))
def firme():return np.load(D0/'nivel.npy'),read(D0/'cotas.json')
if __name__=='__main__':trabajo()
