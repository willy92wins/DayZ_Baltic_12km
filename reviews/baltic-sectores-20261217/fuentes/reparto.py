from ramaje import *
from scipy.stats import qmc
def por_motivo():
 a=np.load(C/'alertas.npz');r=np.load(C/'ramas.npz');p=np.load(C/'pares.npy')
 motivo=Counter();grupo=defaultdict(list)
 def aplicar(nombre,ix):
  for j in ix:grupo[int(j)].append(nombre)
 aplicar('firme',np.load(C/'evitar.npy'));aplicar('tren',a['ferrocarril_ix'])
 aplicar('senda',np.load(C/'andar.npz')['ix']);aplicar('pista',a['suelo_ix'])
 for k in ('senda','tierra','firme'):aplicar('ramas_'+k,r[k])
 # No borrar un pie gemelo. Trasladar el pequeño hacia una ventana de luz próxima, bajo la copa de su misma masa.
 radio=catarr('copa')[mi];escala=np.linalg.norm(ob['matrix'][sel,:3],axis=1)
 radio*=escala
 for i,j in p:
  if (i not in grupo)and(j not in grupo)and (leng(xz[i]-xz[j])<.52 or min(radio[i],radio[j])>1.82):
   aplicar('doble',[i if radio[i]<radio[j]else j])
 return grupo
def mapa_d():
 p=C/'retirar.npz'
 if not p.exists():
  alf=mascara2();bb=vigente()
  b=alf['vial']|alf['tren'];m=bb['agua']|bb['orillas']
  def distancia(y):
   d=np.empty(y.shape,'B')
   for k in range(0,len(y),384):
    start=max(0,k-17);end=k+384+17
    t=ndi.distance_transform_edt(~y[start:end])
    d[k:k+384]=(np.clip(t[k-start:k+384-start]*20.,0,254)).astype('B')
   return d
  np.savez_compressed(p,estructura=distancia(b),agua=distancia(m))
 z=np.load(p)
 return z['estructura'],z['agua']
def forestal(j):return (tipos[j]=='conifera')|(tipos[j]=='frondosa')
def sembrar(out):
 g=por_motivo();ix=np.array(list(g),int)
 print('encargos',len(g),Counter(a for b in g.values()for a in b),flush=True)
 dk,dw=mapa_d();hh=final();base=arbol()
 a=peatonal();tk=cKDTree(np.vstack([equi(p,.95)for p in a.values()]));to=cKDTree(np.vstack([equi(p,1.15)for p in ejes.values()]))
 tr=ob['matrix'][sel[ix]].astype(float);ra=puntos(sel[ix])
 delta=tr[:,9::2]-ra[:,::2]
 lo=48*np.floor(ra[:,::2]/48.);lt=48*np.floor(tr[:,9::2]/48.)
 left=np.maximum(lo,lt-delta)+.035;right=np.minimum(lo,lt-delta)+47.965
 # Mantener la celda original tanto de la raíz como del pivote. Cada candidato se lleva al escalado del ejemplar actual.
 rng=np.random.default_rng(20261217)
 res=ra[:,::2].copy()
 km=celda(*res.T);tipo=tipos[ix];site=denso[km]
 escala=leng(tr[:,:3]);rad=catarr('radio')[mi[ix]]*escala
 rd=catarr('radioV')[mi[ix]]*escala
 ramas=np.maximum(.34,np.minimum(rd,rad+1.25));r0=np.maximum(.15,np.maximum(rad,.76*ramas))
 fres=forestal(ix)
 req=np.where(fres,1.06,np.where(tipo=='tronco',.94,.76))
 faltan=np.ones(len(ix),bool);celdas=defaultdict(list)
 nombre=np.array([v[0]for v in g.values()])
 def pasar(inds,lvl):
  if not len(inds):return
  # Situar primero los troncos grandes. Usar muestras polares locales y, si falta sitio, el área común de las dos celdas.
  sample=qmc.Halton(d=2,seed=89+lvl).random([290,600,820][lvl-1])
  for ids in np.array_split(inds,1+len(inds)//280):
   ct=res[ids]
   u=(sample[None]+rng.random((len(ids),1,2)))%1.
   if lvl==1:
    ang=u[:,:,0]*2*np.pi;dist=1.45+17.1*u[:,:,1]**1.5
    p=ct[:,None,:]+dist[:,:,None]*np.stack([np.sin(ang),np.cos(ang)],axis=2)
   else:p=left[ids,None]+u*(right[ids,None]-left[ids,None])
   j,t=np.where(np.all((p>=left[ids,None,:])&(p<=right[ids,None,:]),axis=2))
   z=ids[j];pv=p[j,t];y=celda(*pv.T);b=grid(*pv.T)
   cross=grid(*ct[j].T)
   dst=leng(pv-ct[j])
   ra0=r0[z]
   valido=(dst>.94)&(dst<[21.,28.,43.][lvl-1])&(dw[b]>=10*(np.minimum(ra0,5.)+[2.1,1.42,.77][lvl-1]))&(dk[b]>=10*(np.minimum(ra0,6.)+[1.8,1.31,.32][lvl-1]))
   valido&=~(campo['apoyos'][y]|campo['navegable'][y]|campo['nucleo'][y])
   valido&=(campo['isla'][y]==campo['isla'][km][z])&(rv[y]==rv[km][z])&(pend[y]<[.23,.29,.39][lvl-1])
   if lvl<3:valido&=(hum[y]==hum[km][z])
   g0=valido.nonzero()[0];z=z[g0];pv=pv[g0];dst=dst[g0];ra0=ra0[g0]
   if not len(g0):continue
   m1=tk.query(pv,distance_upper_bound=12)[0];m2=to.query(pv,distance_upper_bound=13)[0]
   permitido=(m1>ra0+1.4)&(m2>ra0+2.01)
   z=z[permitido];pv=pv[permitido];dst=dst[permitido]
   if not len(z):continue
   # Reservar hueco al arbolado existente sin invadir un camino, romper el borde de un humedal ni cruzar el cauce.
   dif=base.query(pv,distance_upper_bound=3.1)[0].clip(0,3.1)
   ok=dif>req[z]*[1.,.89,.71][lvl-1];z=z[ok];pv=pv[ok];dst=dst[ok];dif=dif[ok]
   if not len(z):continue
   y=celda(*pv.T);b=grid(*pv.T)
   score=.17*dst+np.abs(site[z]-denso[y])*2.4+pend[y]*2.2-np.minimum(dif,np.where(fres[z],2.42,1.85))*.66
   score+=(hum[y]!=hum[km][z])*4.5
   score+=np.where((tipo[z]=='carrizo'),.086*dw[b],.0)
   score+=.027*np.maximum(0,(dw[b].astype(float)-dw[grid(*res[z].T)].astype(float))*.2)
   orden=np.lexsort((score,z))
   marcas=np.r_[0,np.flatnonzero(np.diff(z[orden]))+1,len(z)]
   for a0,b0 in pairwise(marcas):
    sub=orden[a0:b0];r=z[sub[0]];origen=res[r]
    for j in sub:
     f=pv[j];b=tuple((f//4.).astype(int));pp=[]
     for x in range(b[0]-1,b[0]+2):
      for l in range(b[1]-1,b[1]+2):pp+=celdas.get((x,l),[])
     if pp and np.min(leng(f-pp))<req[r]*.98:continue
     punto=origen+(f-origen)*np.linspace(0,1,int(dst[j]/.55)+2)[:,None]
     band=dw[grid(*punto.T)]==0
     if np.any(band)and(not band[0] or np.any(np.diff(band.astype(int))>0)):continue
     if np.any(band)and np.sum(band)*.55>3.1:continue
     res[r]=f;faltan[r]=False;celdas[b].append(f.copy());break
  print('ronda',lvl,'faltan',sum(faltan),Counter(nombre[faltan].tolist()),flush=True)
 for l in (1,2,3):
  ids=np.flatnonzero(faltan);pasar(ids[np.argsort(-r0[ids])],l)
 save(D/(out+'.json'),[dict(ix=ix[k],id=ob['ids'][sel[ix[k]]],anterior=ra[k],pos=res[k],cambio=not faltan[k],tipo=tipo[k],r=r0[k],causas=g[ix[k]])for k in range(len(ix))])
 print('metros',np.percentile(leng(res-ra[:,::2]),[0,50,90,99,100]).round(2))
if __name__=='__main__':sembrar(sys.argv[1])
