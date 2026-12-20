"""Lectura de los registros colocados, caras de tránsito y volúmenes del PBO. No simula la IA."""
from arbolado import *
from sector_hitos import ens
from paso import nivel
# Caminos a comprobar en X Z locales. El suelo y las cotas se deducen del ODOL.
EJES={
 'B01':{'escala':[(-4.9,-18.96),(-4.9,-11.11)],'este':[(15.66,-7.2),(15.66,-3.93),(13.8,-3.93)],'rampa':[(-15.53,-14.),(-10.2,-14.),(-6.19,-14.),(-4.9,-14.),(-4.9,-11.65)]},
 'U01':{'mar':[(-6.4375,-11.36),(-6.4375,-3),(-7,-1.89),(-7,0),(3.125,0),(3.125,-3.09)],'torre':[(9.66,-11.36),(9.66,-5.7)],'patio':[(6.08,11.36),(6.08,5.75)],'lateral':[(-25.45,0),(-23.66,0)]},
 'U02':{'sur':[(-17.47,0),(-12.32,0)],'norte':[(17.47,0),(12.47,0)],'trasera':[(1.5,8.73),(1.5,5.26)]}}
NEG={'B01':[(.13,-14.),(.13,-11.89)],'U01':[(-23.82,0),(-22.07,0)],'U02':[(0,-9.6),(0,-5.8)]}
def piso(m):
 l=nearlod(m,3e15)
 q=pts(l);tri=q[np.array(list(caras(l)),int)]
 # Sólo arranques y planta baja. Evitar el puenteo por el tejado o los pisos altos.
 return tri[(tri[:,:,2].max(1)<1.02)&(tri[:,:,2].min(1)>-.1)]
def bloques(m):
 l=nearlod(m,1e13);p=pts(l);arr=[]
 for j,s in enumerate(l.named_selections):
  assert s.name.startswith('component') and int(s.name[9:])==j+1
  v=p[list(s.selected_vertices)]
  arr.append((sh.MultiPoint(v[:,:2]).convex_hull,v[:,2].min(),v[:,2].max(),v))
 return arr
def sondear(p,tri,comp,ma,ter):
 q=linea(sh.LineString(p),.036)
 suelo0=coords(ter,proyectar(q,ma))-ma[10]
 nivel0=nivel(q,tri)
 camino=np.maximum(suelo0,nivel0)
 alturas=camino[:,None]
 bodies=[u[0]for u in comp if u[2]>.07 and u[1]<2.7]
 coords0=np.array([[a,b]for _,a,b,_ in comp if b>.07 and a<2.7])
 d=sh.distance(sh.points(q)[:,None],np.array(bodies)[None,:])
 # Las rampas y los peldaños por debajo del pie no son tabiques. Los obstáculos ocupan la altura de paso.
 ok=(coords0[None,:,0]<(alturas+1.86))&(coords0[None,:,1]>alturas+.193)
 dist=np.where(ok,d,1e6)
 # Recorte vertical de cada sólido convexo. Las intersecciones de sus pares de vértices
 # incluyen todas las aristas de la envolvente. Solo se proyecta la parte a la altura del cuerpo.
 vs=[u[-1]for u in comp if u[2]>.07 and u[1]<2.7]
 for jj in np.flatnonzero((dist<.75).any(0)):
  v=vs[jj]
  a,b=np.triu_indices(len(v),1);dz=v[b,2]-v[a,2]
  for ii in np.flatnonzero(dist[:,jj]<.75):
   bajo=camino[ii]+.193;alto=camino[ii]+1.86
   if coords0[jj,0]>=bajo and coords0[jj,1]<=alto:continue
   trozo=[v[(v[:,2]>=bajo)&(v[:,2]<=alto),:2]]
   for z in [bajo,alto]:
    y=(v[a,2]-z)*(v[b,2]-z)<0
    if y.any():trozo.append(v[a[y],:2]+((z-v[a[y],2])/dz[y])[:,None]*(v[b[y],:2]-v[a[y],:2]))
   dist[ii,jj]=sh.MultiPoint(np.vstack(trozo)).convex_hull.distance(sh.Point(q[ii]))
 h=dist.min(1);j=int(h.argmin());brinco=abs(np.diff(camino))
 return dict(muestras=len(q),luz=h[j],peor=q[j],salto_36mm=brinco.max(),desde=camino[0],hasta=camino[-1],suelo_disponible=bool(nivel0[-1]>-.03))
def contactos(k,o,ma,ter):
 tri=piso(o);comp=bloques(o)
 z0=np.unique(tri[abs(tri[:,:,2])<.001][:,:2],axis=0)
 umbrales={}
 for s,pt in bordes(k,ma).items():
  v=np.asarray(ENTRADAS[k][s]).reshape(2,2)
  assert np.max(cKDTree(z0).query(v)[0])<.0011,(k,s)
  a=coords(ter,pt)-ma[10]
  umbrales[s]=[a.min(),a.max()]
 vec={s:sondear(q,tri,comp,ma,ter)for s,q in EJES[k].items()}
 negativo=sondear(NEG[k],tri,comp,ma,ter)
 for s,q in vec.items():print(k,s,round(q['luz'],3),q['peor'].round(2),round(q['salto_36mm'],3),round(q['hasta'],3),q['suelo_disponible'])
 print('control ciego',k,negativo['luz'])
 return dict(triangulos=len(tri),componentes=len(comp),arranques=umbrales,accesos=vec,negativo=negativo)
def cargar(sector):
 wr=read(sector/'wrp.json')
 vv.LARGE_MODEL_INVENTORIES.setdefault(wr['catalogo'],wr['inventario'])
 w=ens.Mundo(sector/'final'/WRP)
 assert code(w.buf)==wr['wrp']and code(w.h.tobytes())==wr['alturas']
 return w
def actual(k,w,items):
 v=calles(k).copy()
 for q in items:
  s=q['ref']
  if s in v:
   assert np.array_equal(v[s]['m'],q['antes'])
   v[s]=origin(v[s],q['matrix'])
 u,=w.obj[w.obj['ids']==NEW[k]]
 m=u['matrix'];p=w.n[u['model']]
 assert np.max(abs(m-ubicar(k)))<.00005 and p==MODELOS[k]
 v[k]=casa(k,m)
 return v
def repasar(k,w,items):
 v=actual(k,w,items);o=v[k];m=o['m']
 via=chequeo(k,v,w.h,False)
 ob={s:q for s,q in v.items()if s!=k and q['tipo'] not in TIPOS}
 dmin=min((u['vis'].distance(o['vis']),s)for s,u in ob.items())
 copa=min((u['vis'].distance(o['vis']),s)for s,u in v.items()if u['tipo']in TIPOS)
 reu={a['ref']:a for a in items if a['sector']==k}
 print('Gálibo',k,dmin,copa)
 assert dmin[0]>1 and copa[0]>.25
 for s,a in reu.items():
  g=v[s];antes=calles(k)[s]
  if g['tipo']in TIPOS:
   p=pie(g);an=pie(antes)
   delta=(p[2]-coords(w.h,p[:2]))-(an[2]-rasante(an[:2]))
   assert abs(delta)<.0008 and terreno(p[:2])==terreno(an[:2]) and np.array_equal(g['m'][:9],antes['m'][:9])
  if s in dest(k):
   for j,r in ob.items():
    if s==j or ('cer' in j and j[:-1]==s[:-1]):continue
    assert g['vis'].distance(r['vis'])>.32,(s,j,g['vis'].distance(r['vis']))
 assert all(r['libre'] is None or r['libre']>=r['radio'] for r in via.values()),[(s,r)for s,r in via.items()if r['libre']is not None and r['libre']<r['radio']]
 informe=contactos(k,native(prototipo(k).read_bytes()),m,w.h)
 for s,b in informe['accesos'].items():
  assert b['luz']>.305 and b['salto_36mm']<.06 and b['suelo_disponible'],(s,b)
 assert informe['negativo']['luz']<.025
 assert np.max(np.abs(list(informe['arranques'].values())))<.016
 info=dict(itinerarios=via,externo=dmin,verde=copa,suelo=informe)
 if k=='U02':
  u=patio()
  assert u.is_valid
  paso=sh.union_all([u,senda().buffer(1.25)])
  alter=np.where(w.h!=suelo())
  assert not np.any(sh.intersects(sh.polygons(np.c_[alter[1]*6,(2047-alter[0])*6][:,None,:]+HEXAGON),paso))
  a=min((q['geo'].distance(u),s)for s,q in v.items()if q['tipo']!='calle')
  b=min((q['vis'].distance(u),s)for s,q in v.items()if q['tipo']!='calle')
  print('giro',a,b)
  assert b[0]>.4 and a[0]>.4 and o['vis'].distance(u)>1.35
  info['maniobra']=dict(edificio=o['vis'].distance(u),carga=a,entorno=b,terreno_inalterado=True)
 return info
def auditar(sector):
 w=cargar(sector)
 items=read(sector/'seleccion.json')['cambios']
 ids=np.array([q['id'] for q in items])
 a={int(r['ids']):r for r in w.obj[np.isin(w.obj['ids'],ids)]}
 for q in items:assert w.n[a[q['id']]['model']]==q['path']and np.array_equal(a[q['id']]['matrix'],q['matrix'])
 info={k:repasar(k,w,items)for k in IDS}
 save(sector/'pasos.json',dict(entrada=code(w.buf),delta=len(a),revision=info))
if __name__=='__main__':auditar(Z/sys.argv[1])
