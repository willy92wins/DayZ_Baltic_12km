"""Asiento del arbolado real y protección de la pista a ambos lados de los dos cortes."""
from parques_n import *
import humedad_b
from cauce_n import ZONAS,FRENTE,EXT,E0,NIVEL,muestras,obtn,anadir,cota,nuevo,huella
from functools import lru_cache
def terreno_sv():
 h,nodos=nuevo(sum(ZONAS.values(),[]))
 assert len(nodos)==60 and len(ZONAS['huerta'])==2
 return h,nodos
def dominio():
 # Soporte completo de cada vértice, incluidas las diagonales largas.
 d=np.array([[6,0],[0,6],[-6,6],[-6,0],[0,-6],[6,-6]])
 a=np.array(sum(ZONAS.values(),[]))[:,:2]
 anillo=np.unique(np.vstack([a,(a[:,None]+d[None]).reshape(-1,2),anadir()[:,:,::2].reshape(-1,2)]),axis=0)
 return sh.union_all(sh.polygons(a[:,None]+d[None])),anillo
def defensas(s,c,h):
 zona,pp=dominio()
 assert not np.any(calidad(pp)&6)
 assert np.all(norm(pp-s.p)<180.)
 with np.load(humedad_b.T/'datos/protecciones.npz',allow_pickle=False)as masks:
  i=np.rint(pp/6).astype(int);n={k:int(masks[k][2047-i[:,1],i[:,0]].sum())for k in ('hum','situacion_reserva','situacion_apoyos','zonasv_orillas')}
  assert not any(n.values())
 vias=[]
 for tipo,r,g in [(t,RETIRO[t],g)for t,g in s.vias]+list(c.ejes):
  d=zona.distance(g)
  if d>100.:continue
  assert d>r,(tipo,r,d)
  v=sh.get_coordinates(sh.segmentize(g.buffer(r),.15))
  assert np.array_equal(cota(h,v),cota(H,v))
  vias.append(dict(tipo=tipo,semiancho=r,distancia=d,variacion=0.))
 for j,(tipo,f) in s.fijos.items():
  if tipo!='ribera':assert not zona.intersects(f),(int(j),tipo)
 edificios=[casco(d)for d in read(T/'verde03/SV.json')['altas']if 'raiz'not in d]
 assert all(zona.disjoint(d)for d in edificios)
 # Contraste de las pendientes por cara del terreno que recibe el cambio.
 g=np.argwhere(h!=H)
 ij=np.unique((g[:,None]+np.array([[0,0],[-1,0],[0,-1],[-1,-1]])[None]).reshape(-1,2),axis=0)
 y,x=ij.T
 def inclinacion(h):
  a,b,d,e=[h[y+v,x+u].astype(float) for u,v in [(0,0),(1,0),(0,1),(1,1)]]
  return np.degrees(np.arctan(np.hypot(np.r_[a-b,d-e],np.r_[b-e,a-d])/6.))
 old=inclinacion(H);now=inclinacion(h)
 assert np.all((now<=35.)|(now<=old))
 return dict(huella=float(zona.area),anillo=len(pp),mascaras=n,calles=vias,caras_controladas=len(old),max_antes=old.max(),max_ahora=now.max())
@lru_cache(maxsize=1)
def aguas():
 box=sh.box(7800,6660,8020,6870);a=[]
 for m in muestras():
  t=m.t[np.unique(m.tree.query(box))]
  a.append(obtn(t))
 b=[obtn(np.concatenate([a[0].t,anadir()])),*a[1:]]
 return a,b
def orilla(q,m,h):
 assert q.ndim==2
 y=cota(h,q);g=m[2].top(q,-100.);z=np.maximum(m[0].top(q,.75),m[1].top(q,-100.))
 return y,g,z
def franja(md,radio,rot):
 d=np.asarray(ca.GR[md]['minP']);u=np.asarray(ca.GR[md]['maxP'])
 if ca.GR[md]['tipo']=='tronco':
  v=np.zeros((21,3));v[:,0]=np.linspace(d[0],u[0],21)
  return (v@rot)[:,::2]
 ang=np.arange(12)*np.pi/6.
 rad=min(1.38,float(radio[0])+.14)
 return np.vstack([[0.,0.],rad*np.stack([np.cos(ang),np.sin(ang)],1)])
def firme(q,md,radio,rot,h):
 # Los árboles se apoyan por el fuste. Para la madera tendida se muestrea toda la longitud.
 p=franja(md,radio,rot)
 a=q[:,None,:]+p[None]
 y,g,z=orilla(a.reshape(-1,2),aguas()[1],h)
 y,g,z=[w.reshape(a.shape[:2])for w in (y,g,z)]
 y0=cota(h,q)
 apto=(y-g).min(1)>-.017
 apto&=(y-z).min(1)>.021
 apto&=y0>NIVEL+.085
 if ca.GR[md]['tipo']=='tronco':
  apto&=np.abs(y-y0[:,None]).max(1)<.114
 return apto
def misma(q,p,h):
 assert np.linalg.norm(q-p)<28
 v=np.linspace(p,q,max(2,1+math.ceil(norm(q-p)/.055)))
 if np.any(calidad(v)&6):return False
 y,g,z=orilla(v,aguas()[0],H)
 if (np.maximum(y,g)<z-.002).any():return False
 y,g,z=orilla(v,aguas()[1],h)
 # Si la extensión inundaría la raíz, el traslado sale del agua una vez. No se puede entrar desde tierra.
 mojada=np.maximum(y,g)<z-.002
 return not np.any(mojada[1:]&~mojada[:-1]) and not mojada[-1]
def control_raiz(d,m,h):
 assert d['k']=='SV' and d['motivo']=='ribera'
 md=N.index(d['path']);rot=np.array(m[:9]).reshape(3,3)
 q=(m[9:]-np.asarray(ca.GR[md]['centro'])@rot)[::2]
 p=np.asarray(d['raiz_anterior'])[::2]
 return (norm(q-p)<=26.05 and misma(q,p,h) and (calidad(q)==0 or norm(q-p)<.001)
   and bool(firme(q[None],md,tipo_veg(md)*norm(rot[0]),rot,h)[0]))
def arbolado(verde):
 par=Parque('SV','patios04');s=par.s
 h,nodos=terreno_sv()
 res=defensas(s,par.c,h)
 print('Márgenes',res,flush=True)
 reg=read(T/verde/'SV.json');fijas=set(int(o['id'])for o in reg['cambios'])
 nuevos=[o for o in reg['altas']+reg['cambios']if 'raiz'in o]
 for o in nuevos:
  q=np.asarray(o['raiz'])[::2]
  assert cota(H,q)==cota(h,q)
  par.ins(q,tipo_veg(N.index(o['path']))*norm(np.asarray(o['matrix'])[:3]),o['especie'])
 raices=np.flatnonzero(abs(cota(h,s.xz)-cota(H,s.xz))>1.e-6)
 # Revisar también el pie oculto por el borde de grava junto a la huerta, aunque se recupere la cota anterior.
 a=np.flatnonzero(norm(s.xz-[7851.,6705.])<12.)
 y,g,z=orilla(s.xz[a],aguas()[1],h)
 cubiertos=a[g-cota(H,s.xz[a])>.18]
 afectados=len(raices)
 raices=np.union1d(raices,cubiertos)
 print('Relieve y apoyos bajo grava',afectados,len(raices),flush=True)
 assert not set(int(s.verde[i]['ids']) for i in raices)&fijas
 def poner(i):
  ob=s.verde[i];q=s.xz[i];r=s.rad[i];tip=s.tip[i]
  uid=int(ob['ids']);md=int(ob['model'])
  mi=ob['matrix'].copy();rot=mi[:9].astype(float).reshape(3,3)
  def emitir(x):
   o=np.array([x[0],float(cota(h,x)),x[1]])
   mi[9:]=o+np.asarray(ca.GR[md]['centro'])@rot
   dic=dict(k=s.k,path=N[md],sha=ca.GR[md]['sha'],raiz=o,matrix=mi,especie=tip,ref='SV-T'+str(uid),uso='trasplante',id=uid,indice=int(s.ids[i]),antes=ob['matrix'],raiz_anterior=s.pts[i],distancia=norm(x-q),motivo='ribera')
   assert control_raiz(dic,mi.astype(float),h),(uid,x,q)
   return dic
  if firme(q[None],md,r,rot,h)[0]:return emitir(q)
  # Quitar su propio pie del índice antes de buscar un sitio. Permanecen todas las otras raíces.
  clave=par.clave(q)
  par.dic[clave]=[d for d in par.dic[clave]if norm(d[0]-q)>.0001]
  grupo=sh.STRtree([g.buffer(RETIRO[t]+.39)for t,g in s.vias]+[g.buffer(1.02)for j,(t,g)in s.fijos.items()if t!='ribera']+[g.buffer(1.52)for g in previos(s.k)])
  peligro=sh.STRtree([g.buffer(RETIRO[t])for t,g in s.vias]+[g.buffer(.05)for j,(t,g)in s.fijos.items()if t!='ribera'])
  gen=np.random.default_rng(uid*87+692)
  for lo,hi,n in [(.22,4.,486),(3.,8.,802),(7.,13.,1437),(12.,19.,1874),(18.,26.,2433)]:
   t=np.arange(n)*2.39996323+gen.uniform(-np.pi,np.pi)
   radios=np.sqrt(np.linspace(lo*lo,hi*hi,n))
   v=q+np.stack([np.cos(t),np.sin(t)],1)*radios[:,None]
   v=v[calidad(v)==0]
   if len(v):v=v[par.analiza(v,np.repeat(r[None],len(v),0)).min(1)>.25]
   if len(v):
    ok=np.ones(len(v),bool)
    hit=grupo.query(sh.points(v),predicate='dwithin',distance=max(.5,r[0],.85*r[1])+.18)
    ok[hit[0]]=False;v=v[ok]
   if len(v):v=v[firme(v,md,r,rot,h)]
   if len(v):
    score=norm(v-q)+np.abs(cota(h,v)-s.pts[i,1])*2.4
    for j in np.argsort(score):
     x=v[j]
     if par.invade(x,r,tip,False)or peligro.query(sh.LineString([q,x]),predicate='intersects').size:continue
     if not misma(x,q,h):continue
     par.ins(x,r,tip)
     print('Ribera',uid,tip,'desde',q.round(2),'a',x.round(2),'m',round(norm(x-q),3),flush=True)
     return emitir(x)
  raise ValueError((uid,tip,q))
 mov=[poner(i)for i in sorted(raices,key=lambda j:(s.tip[j]!='tronco',-s.rad[j,2],int(s.verde[j]['ids'])))]
 reg['cambios']+=mov
 res.update(nodos=nodos,alturas=code(h.tobytes()),origen=A['alturas'],afectados=len(mov),terreno=afectados,bajo_grava=len(raices)-afectados,recolocados=sum(d['distancia']>.001 for d in mov),max_distancia=max(o['distancia']for o in mov),arboles=[d['id'] for d in mov])
 print('Alturas',res['alturas'],'Raíces',len(mov),res['recolocados'],res['max_distancia'])
 return reg,res
if __name__=='__main__':arbolado('verde03')
