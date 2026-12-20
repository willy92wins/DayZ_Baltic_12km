from contacto_flora import *
from scipy.sparse import csr_matrix
from scipy.interpolate import PchipInterpolator
@lru_cache(1)
def ha():return np.load(C/'ha.npy')
@lru_cache(1)
def hb():return np.load(C/'hb.npy')
@lru_cache(1)
def pistas():
 ps=[];em=[];ss=[]
 desc=read(E/'cruces_sin_firme.json')
 for i,e in ejes.items():
  g=equi(e,2.25);s=cum(g);idx=celda(*g.T)
  keep=(agua[idx]>=11)&(tren[idx]>6)&(pend[idx]<.14)&(musgo[idx].sum(1)<130)
  for a in desc:
   if a['eje']==i:keep&=(s<a['dist'][0]-68)|(s>a['dist'][1]+68)
  ps.extend(g[keep]);em.extend([i]*int(keep.sum()));ss.extend(s[keep])
 return cKDTree(ps),np.asarray(em),np.asarray(ss)
@lru_cache(1)
def asfaltada():
 # Sólo se toma como empalme un borde de calzada sin voladizo sobre suelo o cara de puente.
 g=fisico()
 pts=np.vstack([g.reshape(-1,3),((g+np.roll(g,1,1))*.5).reshape(-1,3)])
 pts=np.unique(pts.round(4),axis=0)
 x=pts[:,::2];a=celda(*x.T)
 v=(agua[a]>11)&(tren[a]>6)&(abs(suelo(x,hb())-pts[:,1])<.17)&(pend[a]<.16)
 return cKDTree(x[v])
@lru_cache(1)
def via():
 t=np.vstack([equi(p,.8)for p in atlas['tracks']]);return cKDTree(t)
@lru_cache(1)
def grilla():
 # 3 m, distancias a agua y vías. Ejes del ferrocarril muestreados cada 80 cm.
 n=4096
 sel0=np.rint(np.arange(n)*1.5).astype(int).clip(0,6143)
 agua3=ndi.maximum_filter(mascara2()['agua'],3)[np.ix_(sel0,sel0)]
 dt=ndi.distance_transform_edt(~agua3).astype('f')*3
 q=np.ones((n,n),bool)
 p=via().data;j=np.rint((p*[1,-1]+[0,N])/3).astype(int);q[j[:,1],j[:,0]]=0
 tren3=ndi.distance_transform_edt(q).astype('f')*3
 return dt,tren3
def cuadro(p0,ref,amp,paso=3):
 g=np.vstack((p0,np.asarray(ref).reshape(-1,2)))
 m=3 if paso==3 else 6
 x=np.arange(max(3,(g[:,0].min()-amp)//m*m),min(N-4,g[:,0].max()+amp),m)
 z=np.arange(max(3,(g[:,1].min()-amp)//m*m),min(N-4,g[:,1].max()+amp),m)
 X,Z=np.meshgrid(x,z);v=np.stack([X.ravel(),Z.ravel()],-1)
 return v,len(x),len(z)
def hallar(p0,ref=[],amp=430,paso=3,permit_hum=False,reserva=False,arranque=None,prefer='cualquiera',objetivo=None,radio=24,penal=None,prueba=None):
 v,W0,H0=cuadro(p0,ref,amp,paso)
 ij=celda(*v.T);elev=suelo(v,hb());a0,t0=grilla()
 zi,xi=np.rint((v*[1,-1]+[0,N])/3).astype(int).T[::-1]
 da=a0[zi,xi];dt=t0[zi,xi]
 bajo=pend[ij];mojado=hum[ij]
 inter=(da<4.2)|(dt<5.8)|(bajo>.275)|(elev<1.17)|campo['apoyos'][ij]|campo['navegable'][ij]
 if not reserva:inter|=rv[ij]
 if not permit_hum:inter|=mojado
 if arranque is not None:
  origen,lat,fw=arranque
  d=v-origen
  # Empieza por el costado del andén y gana espacio antes de girar.
  inter|=(leng(d)<28)&(d@lat<2.1)
  inter|=(leng(d)<14)&(d@fw<1.9)
 # Un camino busca los claros con paso bajo, las curvas largas y el terreno que drena.
 x,z=v.T
 precio=1.+np.minimum(bajo*3.,1.)+np.minimum(denso[ij]*.56,.84)+np.minimum(abajo[ij]*.68,.74)+.60*mojado
 precio+=.18*np.sin(x/39+z/61)*np.cos(z/48)-.11*np.sin(x*.087-z*.0261+1.6)+.095*np.cos(z*.117+x*.067)
 precio+=.085*np.maximum(13-da,0)+.16*np.maximum(13-dt,0)
 if penal is not None:precio+=penal(v)
 origen=leng(v-p0)
 ini=int(np.argmin(np.where(inter,1.e5,origen)))
 if origen[ini]>max(9.,paso*1.6):return None
 valid=np.flatnonzero(~inter)
 # Grafo local con diagonales y rumbos de 26,6 grados. Prohibido acortar atravesando un borde húmedo.
 active=np.zeros(len(v),bool);active[valid]=True
 starts=[];ends=[];vals=[]
 for dx,dy in [(1,0),(0,1),(1,1),(1,-1),(1,2),(2,1),(1,-2),(2,-1)]:
  if len(valid)>650000 and dx+abs(dy)>2:continue
  cost=np.hypot(dx,dy)*paso
  orig=valid[(valid%W0+dx<W0)&(valid//W0+dy>=0)&(valid//W0+dy<H0)]
  dest=orig+(dx+dy*W0);ok=active[dest]&(abs(elev[orig]-elev[dest])<.195*cost)
  if dx and dy:
   paso1=1 if dx>1 else W0*np.sign(dy) if abs(dy)>1 else dx
   ok&=active[orig+paso1]&active[dest-paso1]
  orig,dest=orig[ok],dest[ok]
  grad=(elev[orig]-elev[dest])/cost
  cl=((precio[orig]+precio[dest])*.5+36*grad**2+300*np.maximum(0.,abs(grad)-.10)**2)*cost
  starts.append(orig.astype('i'));ends.append(dest.astype('i'));vals.append(cl.astype('f'))
 links=csr_matrix((np.hstack(vals),(np.hstack(starts),np.hstack(ends))),shape=(len(v),)*2)
 del vals,starts,ends
 d,prev=dijkstra(links,indices=ini,directed=False,return_predecessors=True)
 del links
 def cerca(t):
  ij=np.rint((t-v[0])/paso).astype(int)
  ok=(ij[:,0]>=0)&(ij[:,0]<W0)&(ij[:,1]>=0)&(ij[:,1]<H0)
  return ok,ij[ok,0]+W0*ij[ok,1]
 tramo=[];rec=[]
 if objetivo is not None:
  ds=leng(v-np.array(objetivo))
  e=np.flatnonzero((ds<=radio)&np.isfinite(d));b=e
  if len(b):
   r0=d[b]+3.6*ds[b]+12.*denso[ij][b]+10.*abajo[ij][b]
   tt=b[np.argmin(r0)];tramo.append((r0.min(),int(tt),v[tt],'destino',''))
 else:
  ar,em,ss=pistas()
  for tipo,t in [('firme',asfaltada()),('tierra',ar)]:
   if prefer=='solo_firme'and tipo=='tierra':continue
   if prefer=='solo_tierra'and tipo=='firme':continue
   idx=t.query_ball_point(p0,amp*1.32);pp=np.asarray(t.data[idx])
   if not len(pp):continue
   good,b=cerca(pp)
   if not len(b):continue
   dd=d[b].copy()
   dd+=leng(pp[good]-v[b])
   if tipo=='tierra':
    dd=dd*(1.12 if prefer!='firme'else 1.5)+(15 if prefer!='firme'else 150)
   l=int(np.argmin(dd));dst=np.array(idx)[good][l]
   if np.isfinite(dd[l]):tramo.append((dd[l],int(b[l]),t.data[dst],tipo,int(em[dst])if tipo=='tierra'else ''))
 if not tramo:return None
 cost,m,end,tipo,eje=min(tramo,key=lambda t:t[0])
 if not np.isfinite(cost):return None
 while m>=0:
  rec.append(v[m]);m=prev[m]
 x=np.vstack([p0,*rec[::-1],end])
 x=x[np.r_[True,leng(np.diff(x,axis=0))>.12]]
 if len(x)<2:return None
 return dict(p=x,clase=tipo,eje=eje,coste=cost,inicial=origen[ini])
def alisar(p,l=8.):
 if len(p)<2:return np.asarray(p)
 x=equi(np.array(p),.85);y=smooth(x,l/.85)
 s=cum(x);y+=(x[0]-y[0])*np.maximum(0,1-s[:,None]/max(21,l*4))**2+(x[-1]-y[-1])*np.maximum(0,1-(s[-1]-s[:,None])/max(21,l*4))**2
 y[0]=x[0];y[-1]=x[-1]
 return equi(y,1.15)
def prueba(p,rigor=False):
 q=equi(p,.65)
 st=cum(q);y=suelo(q,hb())
 ix=celda(*q.T)
 a,b=grilla()
 da,dt=grid(*q.T)
 w=grid(*q.T)
 ki=np.rint((q*[1,-1]+[0,N])/3).astype(int).T[::-1]
 wet=int(np.count_nonzero(mascara2()['agua'][w]));rio=999.
 if rigor or wet:
  v=hidrografia().top(q,.82);rio=np.min(y-v)
 ang=np.unwrap(np.arctan2(*np.gradient(q,axis=0).T))
 return dict(longitud=st[-1],desnivel=max(abs(y-y[0])),maxima=max(abs(np.diff(y)/np.diff(st))),p95=np.percentile(abs(np.diff(y)/np.diff(st)),95),agua=wet,despeje=rio,húmedo=np.sum(hum[ix])*.65,vias=via().query(q)[0].min(),reserva=np.sum(rv[ix]),curva=max(abs(np.gradient(ang,st))))
def ruta(p,rigor=False,minvia=5.1,interior=0):
 mejor=99999;camino=None
 for l in [12.,8.,5.3,3.,1.4]:
  q=alisar(p,l)
  if interior:q=np.vstack([np.asarray(interior),q])
  mask=prueba(q,rigor)
  penal=mask['maxima']+mask['curva']*.28+max(0,minvia-mask['vias'])*4+mask['agua']*4+mask['reserva']+l*-.004
  if penal<mejor:
   mejor=penal;camino=q,mask,l
  if mask['agua']==0 and mask['vias']>=minvia and mask['maxima']<.145 and mask['curva']<.145:break
 return camino
def paradas():
 acc=actualizacion()
 sal=[]
 for e in acc:
  p,v,f=[np.asarray(e[k]) for k in ('inicio','normal','salida')]
  start=p+10.*f+5.*v
  results=[]
  for margen,humedo in [(380,False),(590,True),(865,True)]:
   if e['id']in ('10b','11b')and not humedo:continue
   paso=6 if margen>590 else 3
   src=hallar(start,amp=margen,paso=paso,permit_hum=humedo,arranque=(p,v,f))
   if src is None:continue
   seq=np.vstack([p,p+2*f,p+4.1*f+v*.45,p+7*f+v*2.7,src['p']])
   # Arranque perpendicular a la boca del andén, sin doblar sobre los carriles.
   q,calc,sg=ruta(seq,False,3.54)
   cal=calc['maxima']+calc['curva']*.25+max(0,3.65-calc['vias'])*12+calc['agua']+calc['húmedo']*.001
   results.append((cal,dict(id=e['id'],nombre=e['nombre'],p=q,clase=src['clase'],eje=src['eje'],tipo=e['tipo'],geo=calc,sigma=sg,origen=seq)))
   if calc['maxima']<.19 and calc['vias']>3.64 and not calc['agua']:break
  if not results:print('SIN SALIDA',e['id'],flush=True);continue
  c,r=min(results,key=lambda t:t[0]);sal.append(r)
  m=r['geo'];print(r['id'],r['clase'],r['eje'],round(m['longitud']),np.round([m['maxima'],m['curva'],m['vias']],2),m['agua'],int(m['húmedo']),flush=True)
 (D/'etapaB.json').write_bytes(enc(sal))
if __name__=='__main__':paradas()
