from travesias import *
from andenes import nodos
def fronteras(t):
 a=t.reshape(-1,3)
 b=t[:,[1,2,0]].reshape(-1,3);q=np.stack([a,b],1)
 k=np.rint(q[:,:,::2]*330).astype('int64');k=k[:,:,0]*5000000+k[:,:,1]
 key=np.ascontiguousarray(np.sort(k,axis=1)).view('V16').ravel()
 _,i,n=np.unique(key,return_index=True,return_counts=True)
 return q[i],n
def vertices_restriccion(t,ed):
 # Cruces con cada línea de la retícula. Dos superficies afines alcanzan los extremos en su subdivisión común.
 a=ed[:,0];b=ed[:,1];d=b-a
 vivos=[np.unique(t.reshape(-1,3),axis=0)]
 for s in [np.array([1.,0.]),np.array([0.,1.]),np.array([1.,1.])]:
  aa=a[:,::2]@s;bb=b[:,::2]@s
  lo=np.ceil(np.minimum(aa,bb)/6.+.00000008);hi=np.floor(np.maximum(aa,bb)/6.-.00000008)
  for j in range(int(np.max(hi-lo))+1):
   ix=np.flatnonzero(lo+j<=hi)
   u=(6*(lo[ix]+j)-aa[ix])/(bb[ix]-aa[ix])
   vivos.append(a[ix]+d[ix]*u[:,None])
 # Nodos interiores mediante consulta al triángulo compilado, también en las plazas de cruce.
 enc=Plano(t)
 idx=np.unique(tabla_nodo(vivos[0][:,::2])[0].ravel())
 p=nodos(idx);i,j,y=enc.muestras(p)
 vivos.append(np.stack([p[i,0],y,p[i,1]],axis=1))
 return np.vstack(vivos)
def preparar_geometria():
 t=np.load(V/'rueda04.npy');old=np.load(F/'firmes.npy')
 assert len(t)==271972 and len(old)==67670
 ed,n=fronteras(t)
 # No fusionar por altura para el límite de tierra. Cada triángulo aporta sus propios bordes, incluidos solapes.
 total=t.reshape(-1,3);allp=np.stack((total,t[:,[1,2,0]].reshape(-1,3)),1)
 p=vertices_restriccion(t,allp)
 borde=ed[n==1];mid=(borde[:,0]+borde[:,1])*.5
 longitud=leng((borde[:,0]-borde[:,1])[:,::2])
 oldpx=Image.new('L',(2048,2048),0);cd=ImageDraw.Draw(oldpx)
 for tri in old:cd.polygon(np.rint((tri[:,::2]*[1,-1]+[0,N])/6).astype(int).ravel().tolist(),1)
 oldd=ndi.distance_transform_edt(np.asarray(oldpx)==0).astype('f')*6
 np.savez(C/'campos.npz',p=p,borde=mid,metros=longitud,otros=oldd)
 print('control',len(p),'perfil',len(mid),longitud.sum(),flush=True)
def resumir(q,ids,reportar=False):
 if not np.any(ids):return []
 return np.round(np.percentile(q[ids],[0,1,5,10,25,50,75,90,95,99,100]),4)
@lru_cache(1)
def cierres():
 im=Image.new('L',(2048,2048),0);d=ImageDraw.Draw(im)
 for a in atlas['cross']+atlas['bridges']:
  x,y=np.rint((np.array(a['x'])*[1,-1]+[0,N])/6)
  r=4 if 'train'in a else np.ceil((a['span']*.5+14)/6)
  d.ellipse([x-r,y-r,x+r,y+r],fill=1)
 mask=rv|hum|campo['apoyos']|campo['navegable']|campo['isla']|campo['firme']|campo['tren']|np.asarray(im).astype(bool)
 return mask
def proteger():
 # Previa a las transiciones nuevas. Conservar los dos triángulos contiguos a cauces, obras y líneas existentes.
 guardia=ndi.maximum_filter(cierres(),3)|(agua<=14)|(tren<13)|(h<1.375)
 return guardia
def aceras():
 if not (C/'campos.npz').is_file():preparar_geometria()
 with np.load(C/'campos.npz')as r:
  p=r['p'];mid=r['borde'];dz=r['otros'];longitud=r['metros']
 # La planta del camino es la realmente compilada. Propuesta por proyección del arcén al terreno circundante.
 G=proteger()|(dz<12)
 a0=ha().copy()
 guardia=G|(a0!=h)
 it=(vial<29)&~guardia
 idx=np.flatnonzero(it)
 q=nodos(idx);plano=Plano(np.load(V/'rueda04.npy'))
 u=sh.points(q)
 selg,ds=plano.tree.query_nearest(u,max_distance=26,return_distance=True,all_matches=False)
 pts=sh.get_coordinates(sh.shortest_line(u[selg[0]],plano.pol[selg[1]]))[1::2]
 tr=plano.t[selg[1]];O=tr[:,0];A=tr[:,1]-O;B=tr[:,2]-O;r=pts-O[:,::2]
 det=cruza(A[:,::2],B[:,::2])
 good=np.abs(det)>1.e-7
 y=O[:,1]+(A[:,1]*cruza(r,B[:,::2])+B[:,1]*cruza(A[:,::2],r))/np.where(good,det,1.)
 old=a0.ravel()[idx[selg[0]]].astype(float)
 x,z=q[selg[0]].T
 sway=np.cos(x/53+z/19)*np.sin(x/35-z/32)
 # Transición irregular hacia el talud nativo. Evitar elevar calzadas o coronas, únicamente cerrar el escalón exterior.
 lang=np.clip((18.+1.8*sway-ds)/14,0,1)
 area=np.clip((y-old-.034-.021*ds+.008*sway),0,.86)
 grad=np.clip((1.1-(y-old-.17*ds))/.33,0,1)
 peso=lang*lang*(3-2*lang)*grad*good
 base=np.zeros_like(a0,dtype=np.float64)
 base.ravel()[idx[selg[0]]]=area*peso
 shape=ndi.gaussian_filter(base,.78)
 propuesta=.75*base+.25*shape
 propuesta[~it]=0
 # Evitar dientes en el extremo de las áreas de exclusión.
 ft=np.minimum(1,ndi.distance_transform_edt(~guardia)/2.1)
 propuesta*=ft*ft*(3-2*ft)
 nodes,k=tabla_nodo(p[:,::2]);previa=p[:,1]-suelo(p[:,::2],a0)
 parte=np.any((propuesta.ravel()[nodes]*k)>.00025,axis=1)
 u=nodes[parte];b=k[parte];l=np.maximum(0,previa[parte]-.071)
 # Relajar la coronación y el pie del talud, sin generar nueva explanación al otro lado de una ladera.
  # La suavidad se mide también fuera del arcén.
 ri,ci=np.unravel_index(idx,h.shape)
 activo=(propuesta.ravel()[idx]>.001)
 rg=idx[activo];ri=ri[activo];ci=ci[activo]
 radio=np.array([1,-1,2048,-2048])
 inner=(np.minimum(np.minimum(ri,ci),2047-np.maximum(ri,ci))>=2)
 rg=rg[inner];ri=ri[inner];ci=ci[inner]
 w0=np.clip(vial.ravel()[rg]/11.,0,1)
 phi=propuesta.ravel()[rg];px=a0.astype(float).ravel()
 Y=px+propuesta.ravel()
 for _ in range(13):
  med=Y[rg[:,None]+radio].mean(1)
  temp=Y[rg]+(.13+.59*w0)*(med-Y[rg])+.074*(px[rg]+phi-Y[rg])
  Y[rg]=np.clip(temp,px[rg],px[rg]+np.minimum(.89,phi*1.14+.16))
 propuesta=Y.reshape(h.shape)-a0
 parte=np.any((propuesta.ravel()[nodes]*k)>.00025,axis=1)
 u=nodes[parte];b=k[parte];l=np.maximum(0,previa[parte]-.071)
 # Proyección conservadora por apoyo, con el exceso redistribuido por pesos baricéntricos.
 delta=propuesta.ravel()
 for z in range(18):
  error=(b*delta[u]).sum(1)-l
  mal=error>1.e-6
  if not np.any(mal):break
  j=u[mal];f=b[mal]*(delta[j]>.0000001)
  correction=(error[mal]/np.maximum(.0000001,(f*f).sum(1)))[:,None]*f
  change=np.zeros(delta.shape)
  np.maximum.at(change,j,correction)
  delta[:]=np.maximum(0,delta-change)
 delta[delta<.002]=0.
 post=(a0+delta.reshape(a0.shape)).astype('f')
 control=p[:,1]-suelo(p[:,::2],post)
 joint=abs(control-previa)>1.e-6
 assert np.min(control[joint])>.07097 and np.all(post[guardia]==a0[guardia]),np.min(control[joint])
 assert np.min(control-np.minimum(previa,.071))>-.000012
 v0=mid[:,1]-suelo(mid[:,::2],a0);v1=mid[:,1]-suelo(mid[:,::2],post)
 elegida=(v0-v1>.003)
 pts=mid[:,::2]
 grupos=[]
 for k,s in enumerate(ls):
  a,b=divmod(k,4)
  ix=((pts[:,0]//3072)==b)&(((12288-pts[:,1])//3072)==a)&elegida
  if not ix.any():continue
  grupos.append(dict(sector=k+1,nombre=s,longitud_borde=longitud[ix].sum(),antes=resumir(v0,ix),despues=resumir(v1,ix)))
 out=dict(entrada=code(h.tobytes()),andenes=code(a0.tobytes()),resultado=code(post.tobytes()),nodos=int((post!=a0).sum()),movimiento_pico=np.max(post-a0),restricciones=len(p),minimo=control[joint].min(),borde_m=longitud.sum(),borde_tratado=longitud[elegida].sum(),antes=resumir(v0,elegida),despues=resumir(v1,elegida),sectores=grupos)
 print('borde tratado',out['borde_tratado'],'nodos',out['nodos'],'min',out['minimo'],flush=True)
 print(out['antes'],out['despues'],flush=True)
 print(np.round(np.percentile((post-a0)[post!=a0],[0,50,90,100]),3))
 (D/'arcenes.json').write_bytes(enc(out));np.save(C/'hb.npy',post)
if __name__=='__main__':aceras()
