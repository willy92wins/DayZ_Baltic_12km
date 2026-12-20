from pasos_ciudad import *
def puertos(a,p,dist=100.):
 v=fisico()
 v=v[np.min(leng(v[:,:,::2]-p),1)<dist+6.]
 pares=np.vstack([v[:,[j,(j+1)%3]]for j in range(3)])
 c=np.rint(pares[:,:,[0,2]]*25).astype(np.int64)
 m=c[:,:,0]*1000000+c[:,:,1];m.sort(axis=1)
 _,ix,cnt=np.unique(m,axis=0,return_index=True,return_counts=True)
 edges=pares[ix[cnt==1]];lon=leng(edges[:,0,::2]-edges[:,1,::2])
 e=edges[lon>.76]
 borde=np.vstack([e[:,0]*r+e[:,1]*(1-r)for r in [.1,.28,.4,.55,.72,.90]])
 q=borde[:,::2];g=grid(*q.T)
 margen=borde[:,1]-suelo(q,a.t)
 ok=(margen>=-.015)&(margen<=.18)&~a.agua[g]&~a.rail[g]&~a.protegida[celda(*q.T)]&(leng(q-p)<dist)
 return borde[ok],margen[ok]
# Corredores de búsqueda adicionales hacia otros arcenes utilizables de la misma red.
cajas={
 'L0000':(2259,2386,6826,6960,.45),'L0091':(2978,3243,8491,8796,.64),
 'L2124':(10621,11034,8748,9219,.68),'L2339':(2034,2148,5329,5461,.40)}
def panorama(a,k):
 x0,x1,z0,z1,paso=cajas[k]
 ids=np.flatnonzero((a.a[:,0]>x0-20)&(a.a[:,0]<x1+20)&(a.a[:,1]>z0-20)&(a.a[:,1]<z1+20))
 g=Sendero(a,k,ids)
 p=g.p[0]
 borde,margen=puertos(a,p,max(np.hypot(x0-p[0],z0-p[1]),np.hypot(x1-p[0],z1-p[1]))+32.)
 excl=(borde[:,0]<x0+2)|(borde[:,0]>x1-2)|(borde[:,2]<z0+2)|(borde[:,2]>z1-2)
 borde=borde[~excl];margen=margen[~excl]
 # Anclar cada llegada a una muestra del firme real en vez de un nodo hipotético de la red.
 print('Preparando',k,len(ids),len(borde),flush=True)
 x,z=np.meshgrid(np.arange(x0,x1,paso),np.arange(z0,z1,paso))
 q=np.stack((x,z),-1)
 activo=~g.mascara(q.reshape(-1,2)).reshape(x.shape)
 # Mantener libre toda vía de tren en estas cuatro llegadas que no pasan por estación.
 activo&=~a.rail[grid(x,z)]
 activo[:3,:]=activo[-3:,:]=activo[:,:3]=activo[:,-3:]=False
 i,j=np.where(activo);q=q[activo]
 tree=cKDTree(q);ref=int(tree.query(p)[1]);q[ref]=p
 dm,df=tree.query(borde[:,::2])
 libre=(dm<paso*1.1)&(~g.mascara((borde[:,::2]+q[df])*.5))
 fin=np.flatnonzero(libre)
 print('muestras válidas',len(q),len(fin),flush=True)
 sw=grid(*q.T)
 origen=g.muestra(q)
 apoyo=a.red[sw];distancia=cKDTree(g.pts).query(q)[0]
 penal=.12*np.minimum(1.,distancia/19.)+.64*(apoyo==0)
 for r,w in [(.37,8.35),(.77,1.3)]:
  pasos=np.array([[r,0],[-r,0],[0,r],[0,-r],[r,r],[r,-r],[-r,r],[-r,-r]])
  penal+=w*np.logical_or.reduce([g.mascara(q+d)for d in pasos])
 seg=np.full(x.shape,-1,'i');seg[i,j]=np.arange(len(q))
 h=suelo(q,a.t)
 arcs=[]
 for dx,dz in ((1,0),(0,1),(1,1),(1,-1),(2,1),(2,-1),(1,2),(1,-2)):
  cand=np.where(seg[i+dz,j+dx]>=0)[0];otro=seg[i[cand]+dz,j[cand]+dx]
  dist=leng(q[cand]-q[otro])
  anterior=h[cand];pico=np.zeros(len(cand));ok=np.ones(len(cand),bool)
  for u in (.25,.5,.75,1.):
   pt=q[cand]*(1.-u)+q[otro]*u
   if u!=1.:ok&=~g.mascara(pt)
   sig=h[otro] if u==1. else suelo(pt,a.t)
   pico=np.maximum(pico,4.*abs(sig-anterior)/dist)
   anterior=sig
  arcs.append((cand[ok],otro[ok],dist[ok],pico[ok]))
 eje,dst,lo,gr=[np.concatenate([v[j]for v in arcs])for j in range(4)]
 print('aristas',len(eje),flush=True)
 coleccion=[]
 for esp,grade,arbol,ramaje in [(1.,.139,1.95,.94),(1.6,.107,2.1,1.1),(2.,.145,2.35,1.19)]:
  base=1.+penal*esp+np.maximum(0.,np.array([arbol,1.24,ramaje])-origen)**2@[16.,50.,48.]
  coste=(.5*(base[eje]+base[dst])+9.*gr*gr+880.*np.maximum(0.,gr-grade)**2)*lo
  red=csr_matrix((coste,(eje,dst)),shape=(len(q),)*2)
  dist,ant=dijkstra(red,indices=ref,directed=False,return_predecessors=True)
  tar=dist[df[fin]]+abs(margen[fin])*62.+dm[fin]
  ensayados=[]
  for t in np.argsort(tar):
   if not np.isfinite(tar[t]) or len(ensayados)>=11:break
   ix=fin[t];b=borde[ix,::2]
   if ensayados and np.min(leng(np.array(ensayados)-b))<2.8:continue
   j0=df[ix];reg=[j0]
   while j0!=ref:
    j0=ant[j0];assert j0>=0
    reg.append(j0)
   raw=q[reg[::-1]]
   if leng(raw[-1]-b)<.32:raw[-1]=b
   else:raw=np.vstack([raw,b])
   ensayados.append(b)
   for radio in [1.97,1.42,.97,.62,.40]:
    pp=curva(raw,radio)
    # Asegurar la rasante exacta de la última muestra. La curva no puede moverse al trozo de calzada contiguo.
    pp[-1]=b;pp[0]=p
    f,z0=g.diagnostico(pp)
    if f['invasion']>0 or f['via']>0 or len(f['pasos']):continue
    penalidad=max(.91-f['tronco'],0.)*3100.+max(.584-f['ramaje'],0.)*820.+max(1.63-f['raiz'],0.)*2400.+max(f['maxima']-18.,0.)*62.
    alg=penalidad+f['metros']*.2+f['maxima']*.58-.096*f['proporcion']-radio*2.7+abs(margen[ix])*28.
    coleccion.append((alg,dict(p=pp,cota=borde[ix,1],borde_cm=margen[ix]*100.,inicio=b),f))
   if coleccion and min(t[0]for t in coleccion)<g.orig['metros']*.21+3 and len(ensayados)>=4:break
  if coleccion and min(t[0]for t in coleccion)<g.orig['metros']*.21+3:break
 if not coleccion:
  print('sin propuesta',k,flush=True);return
 coleccion.sort(key=lambda t:t[0])
 cost,sol,f=coleccion[0];g.informe(sol['p']);print(k,'metros',round(f['metros'],1),'sobre camino',round(f['proporcion'],1),'acceso',sol['inicio'],round(sol['borde_cm'],1),flush=True)
 return dict(solucion=sol,datos=f,variantes=sorted([(float(t[0]),float(t[-1]['maxima']),float(t[-1]['ramaje']),float(t[-1]['tronco']))for t in coleccion])[:6])
def evaluar(titulo,casos):
 a=Laderas()
 for k in casos:
  archivo=real/(titulo+'-'+k+'.json')
  if not archivo.exists():
   x=panorama(a,k)
   if x:save(archivo,x)
