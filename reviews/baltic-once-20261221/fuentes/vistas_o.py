"""Cámaras a altura de jugador. Vistas exteriores desde el suelo y de oficio desde el propio ODOL."""
from encaje_o import *
import vistas_n as vn

LETRAS={
 'TO01':('Llegada desde la calle','El patio de las ambulancias','La sala de espera','La consulta'),
 'KR01':('La torre del puesto de salvamento','El taller junto al dique','Interior del taller','El tornillo y los boyarines'),
 'PE01':('La galería de los jardines','La parte de servicio del invernadero','La nave de cultivo','Macetas y herramientas'),
 'SL01':('El acceso de los mineros','La torre y el patio de servicio','Cambio de turno','Las duchas'),
 'SI01':('El café del paseo','El acceso de servicio','El salón y la barra','La cafetera'),
 'PU01':('El pabellón del liceo','El patio de la escuela','El aula de la planta baja','La escalera del liceo'),
 'NI01':('Chimenea y secadero','El patio de carga','La nave de secado','El trabajo del ladrillo'),
 'VO01':('La cooperativa desde el pueblo','El muelle de la lechería','La recepción de leche','La sala de lavado'),
 'SO01':('La entrada de los baños','El lado del pinar','El vestuario','La sala de vapor'),
 'GR01':('Desde las eras','Por el extremo opuesto','Sobre el tablero','El indicador'),
 'AL01':('El colmenar desde el camino','Desde el cobertizo','Por el pasillo de tierra','Las piqueras')}
# Segunda visita. La cara de acceso y los detalles se complementan con una toma cercana desde el patio.
PATIO={
 'V06':((10.4,12.6),(-1.6,2.38,1.66)),
 'V09':((-6.15,-22.85),(-.8,3.98,-1.7)),
 'V10':((5.2,12.6),(3.3,2.38,3.2)),
 'V17':((5.32,-16.10),(.63,2.17,-2.36)),
 'V26':((-1.44,10.75),(-3.2,2.33,3.15)),
 'V41':((1.53,-6.84),(.04,.85,-.44)),
 'V42':((2.57,4.68),(.8,.88,.15))}
def norma(x):return np.linalg.norm(x,axis=-1)
def nombre(ref,i):
 k=ficha(ref)['k']
 return k,'V%02d'%(REFS.index(ref)*4+i+1),LETRAS[ref][i]
def objeto(ref,i,feet,goal,g,geo,veg,pend,riesgo,**ext):
 sl=ficha(ref);k,vid,nom=nombre(ref,i);delta=feet[1]-g
 assert -0.07<=delta<.525 and g>1.31,(ref,i,'apoyo',g,delta)
 assert geo>.32 and veg>.32 and norma(goal[[0,2]]-feet[[0,2]])>.61,(ref,i,geo,veg)
 info=dict(id=vid,ref=ref,sector=vn.K.get(k,k),ground=g,support=delta,geo=geo,vegetacion=veg,clear=min(veg,geo),desnivel=pend,distancia=norma(goal[::2]-feet[::2]),k=k,nombre=nom,riesgo=riesgo,**ext)
 print(vid,ref,np.round((feet-sl['origen'])@mat(sl['giro']).T,2),'libre',np.round([geo,veg,delta,riesgo],3),flush=True)
 return [vid,sl['ciudad']+' · '+nom,feet,goal],info
def obstaculos(ref,d):
 key=ficha(ref)['k'];c=vn.Ciudad(key)
 t,a,veg=vn.posiciones(c,[x for x in d if x['k']==key])
 return t,a,veg[norma(veg[:,:2]-ficha(ref)['p'])<58.]
def a_fachada(ref,i,z):
 sl=ficha(ref);t,altos,ve=z
 origen=np.array(sl['p']);rot=giro(sl['giro'])
 if ref=='GR01':rot=giro(90.)@rot
 W,D=(sl['ancho'],sl['fondo'])if ref!='GR01'else(3.45,10.)
 H=sl.get('altura_propuesta')or (1.25 if ref=='GR01'else 2.8)
 lado=1 if i else -1
 # Candidatos de pie a ambos lados de la fachada. Se comprueba la proyección de las ocho esquinas.
 ang=np.linspace(-54.,54.,75)
 ancho=max(W,.84*D)
 distmax=max(W*1.6,H*2.35,1.3*D)
 distmin=max(.48*ancho,.68*H,2.5)
 if ref=='GR01':ang=np.linspace(-67.,67.,75);distmax=11.;distmin=3.35
 ax,dist=[x.ravel()for x in np.meshgrid(np.deg2rad(ang),np.linspace(distmin,distmax,24))]
 l=np.c_[np.sin(ax)*dist,lado*(.5*D+np.cos(ax)*dist)]
 ps=origen+l@rot
 q=sh.points(ps)
 f=sh.distance(t.geometries[t.nearest(q)],q)
 if not len(ve):ve=np.array([[*origen+100.,.1]])
 def libre(points):
  return np.concatenate([(norma(pts[:,None]-ve[None,:,:2])-ve[:,2]).min(1)for pts in np.array_split(points,1+len(points)//150)if len(pts)])
 w=libre(ps)
 g=vn.elev(ps);dt=np.ptp(vn.elev(ps[:,None]+np.array([[.66,0],[-.66,0],[0,.66],[0,-.66]])),axis=1)
 mask=(w>1.12)&(f>1.3)&(g>1.37)&(dt<.14)&(vn.calidad(ps)==0)
 assert mask.any(),(ref,i,'posición exterior')
 ps,l,ax,dist,f,w,g,dt=[a[mask]for a in (ps,l,ax,dist,f,w,g,dt)]
 # Orientación horizontal centrada en la silueta y altura distribuida en torno al paso y los aleros.
 corners=np.array([[a,b]for a in (-W/2,W/2)for b in (-D/2,D/2)])
 rr=corners[None]-l[:,None];dir0=-l/norma(l)[:,None]
 delta=np.arctan2(np.sum(rr*(dir0@giro(90))[:,None],2),np.sum(rr*dir0[:,None],2))
 xangle=(delta.max(1)-delta.min(1))*.5
 mid=(delta.max(1)+delta.min(1))*.5
 focal=norma(l)-.2*D
 frente=np.cos(mid[:,None])*dir0+np.sin(mid[:,None])*(dir0@giro(90))
 target=l+frente*focal[:,None]
 eye=g+1.55-sl['cota']
 py0=np.arctan2(-eye,norma(rr).min(1))
 py1=np.arctan2(H-eye,norma(rr).min(1))
 yangle=(py1-py0)*.5
 escala=np.maximum(xangle/np.deg2rad(27.),yangle/np.deg2rad(16.))
 desvio=abs(escala-1.)+np.maximum(escala-1.08,0)*3
 # Frente de tres cuartos. Para la báscula se busca una vista cercana de la rodadura en el segundo ángulo.
 pref_ang=(21.,35.)[i]if ref!='GR01'else(53.,18.)[i]
 coste=desvio*10+abs(abs(np.rad2deg(ax))-pref_ang)*.028+dt*1.7-.035*np.minimum(f,5)-.027*np.minimum(w,4)
 coste+=(np.sign(ax)!=lado)*.12
 risk=np.zeros(len(ps))
 # Visibilidad desde el ojo a lo ancho de la fachada y a la boca del acceso.
 local=np.asarray(sl['soleras'][i]['centro'])[::2]@giro(sl['giro'])@rot.T
 for x,c in [(-.455*W,1.05),(-.235*W,1.5),(0.,5.),(.235*W,1.5),(.455*W,1.05),(local[0],3.7)]:
  pt=origen+np.array([x,lado*D*.5])@rot
  rayos=sh.linestrings(np.stack([ps,np.broadcast_to(pt,ps.shape)],1))
  if len(altos):risk+=np.where(sh.distance(altos.geometries[altos.nearest(rayos)],rayos)<.09,3.*c,0.)
  if len(ve):
   # Castigo proporcional a la distancia. Un tronco en primer plano pesa más que una rama al fondo.
   for ix in np.array_split(np.arange(len(ps)),1+len(ps)//180):
    d=pt-ps[ix];qv=ve[None,:,:2]-ps[ix,None]
    s=np.clip(np.sum(qv*d[:,None],2)/(d*d).sum(1)[:,None],0,1)
    r=norma(qv-s[:,:,None]*d[:,None])-.70*ve[:,2]
    risk[ix]+=c*np.max((1.-s*.4)*np.clip((.46-r)/.55,0,1),axis=1)
  linea=np.linspace(.05,.95,13)
  pendiente=vn.elev(ps[:,None]*(1-linea[:,None])+pt*linea[:,None])-((g[:,None]+1.55)*(1-linea)+(sl['cota']+.65)*linea)
  risk+=c*np.maximum(0,(np.max(pendiente,1)+.14)*3)
 pedido=PATIO.get(nombre(ref,i)[1])
 if pedido:
  posicion,toma=pedido
  coste=norma(l-posicion)*1.6
  risk*=.5
 j=np.argmin(coste+risk)
 meta=origen+target[j]@rot
 altura=g[j]+1.55+focal[j]*np.tan((py0[j]+py1[j])*.5)
 if ref in ('NI01','KR01'):altura-=.52
 if ref=='GR01':altura=sl['cota']+.24
 if pedido:
  meta=origen+np.array(toma)[::2]@rot
  altura=sl['cota']+toma[1]
  assert coste[j]<7.6,(ref,i,l[j],coste[j])
 pies=np.array([ps[j,0],g[j],ps[j,1]])
 objetivo=np.array([meta[0],altura,meta[1]])
 return objeto(ref,i,pies,objetivo,g[j],f[j],w[j],dt[j],risk[j],abertura=np.round(np.rad2deg([xangle[j],yangle[j]])*2,2))
def exteriores():
 h=mundo().h;vn.utilizar(h)
 d=read(ANT/'registro_nucleos.json')
 assert sha(ANT/'registro_nucleos.json')==M['indices']['registro_nucleos.json']
 fotos={}
 for ref in REFS:
  z=obstaculos(ref,d)
  fotos[ref]=[a_fachada(ref,i,z)for i in [0,1]]
 guardar(T/'visuales01/desde-calle02.json',dict(antes=WP,terreno=A['alturas'],fotos=fotos))
def primer_impacto(eye,point,ts):
 vec=point-eye;dist=norma(vec);vec=vec/dist
 a=ts[:,1]-ts[:,0];b0=ts[:,2]-ts[:,0]
 p=np.cross(vec,b0);det=(a*p).sum(1)
 mask=abs(det)>1.e-9
 v=(eye-ts[mask,0])/det[mask,None]
 u=(v*p[mask]).sum(1);q0=np.cross(v,a[mask]);w=q0@vec
 hit=(q0*b0[mask]).sum(1)
 impactos=hit[(u>=-1.e-5)&(w>=-1.e-5)&(u+w<1.00001)&(hit>.010)]
 return min(dist,impactos.min(initial=dist))
def oficios(ref,coords,h,d):
 t,_,ve=obstaculos(ref,d)
 sl=ficha(ref);f=forma(ref);m=np.array(dato(ref)['pose']);rot=mat(sl['giro'])
 tris={k:triangulos(f,k,rot,m,sl)for k in f.f if k in ('G','V','W')}
 resultados=[]
 for i,(vista,punto)in enumerate(coords,2):
  meta=np.array(punto)
  eye=np.array(vista,dtype=float);xy=eye[::2];absxz=xy@rot[::2,::2]+sl['p']
  g=cot(absxz[None],h)[0]
  inside=sh.Polygon(sl['huella']).buffer(-.001).covers(sh.Point(absxz))
  hi=lo=g-sl['cota']
  if 'W'in tris:
   y1,y2=campo(tris['W'],xy[None],True)
   if np.isfinite(y1[0]):hi,lo=y1[0],y2[0]
   elif inside and ref not in EX:raise AssertionError((ref,'cámara fuera del suelo',vista))
  assert hi-lo<.005 and abs((hi+1.55)-eye[1])<.064,(ref,vista,hi,lo)
  y=max(g-sl['cota'],float(hi));eye[1]=y+1.55
  geo=banda(tris['G'],y+.085,y+1.85)
  free=geo.distance(sh.Point(xy))
  j=sh.Point(absxz)
  a=min(free,t.geometries[t.nearest(j)].distance(j))
  dist=norma(meta-eye)
  linea=primer_impacto(eye,meta,tris['V'])
  if linea<dist*.55:print('Atención a la vista',ref,i,round(linea,2),'de',round(dist,2),flush=True)
  clearance=(norma(ve[:,:2]-absxz)-ve[:,2]).min(initial=50.)
  feet=(eye-np.array([0,1.55,0]))@rot+sl['origen'];goal=meta@rot+sl['origen']
  assert linea>.44 and a>.32,(ref,i,linea,a)
  resultados.append(objeto(ref,i,feet,goal,g,a,clearance,0.,0.,impacto=linea,objetivo=dist,interior=bool(inside)))
 return resultados
def montar(refs,caso=None):
 aux=read(T/'visuales01/desde-calle02.json')
 assert aux['antes']==WP and aux['terreno']==A['alturas']
 coords=read(F/'interiores.json')
 assert set(refs)<=set(coords)
 if caso:
  from fusion_o import area,final
  sect=area(caso);w=final(caso)
  assert refs==REFS and set(coords)==set(REFS)
  assert [d['ref']for d in read(sect/'once.json')['nuevos']]==refs
 else:w=mundo()
 vn.utilizar(w.h)
 d=read(ANT/'registro_nucleos.json')
 filas=[];datos=[];fallos=[]
 for ref in refs:
  assert len(coords[ref])==2
  try:tomas=aux['fotos'][ref]+oficios(ref,coords[ref],w.h,d)
  except AssertionError as e:
   print('Ajustar',ref,str(e),flush=True);fallos.append(ref);continue
  for fila,m in tomas:filas.append(fila);datos.append(m)
 assert not fallos,fallos
 if caso:
  assert [f[0]for f in filas]==['V%02d'%j for j in range(1,45)]==[a['id']for a in datos]
  guardar(sect/'camaras.json',dict(mundo=code(w.buf),fuente=sha(F/'vistas_o.py'),detalles=sha(F/'interiores.json'),filas=filas,datos=datos))
if __name__=='__main__':
 if sys.argv[1:]==['calle']:exteriores()
 elif sys.argv[1].startswith('zona'):montar(REFS,sys.argv[1])
 else:montar(sys.argv[1:])
