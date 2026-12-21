"""Accesos del ODOL instalado. Medir a ambos lados de cada umbral y buscar un paso con radio libre."""
from modelos_o import *
import shapely as sh
def banda(tris,base,techo):
 # Recorte a la franja de colisión, también para caras verticales cuya proyección es una línea.
 items=[]
 for tri in tris[(tris[:,:,1].min(1)<techo)&(tris[:,:,1].max(1)>base)]:
  points=tri.tolist()
  for c,dir in ((base,1),(techo,-1)):
   dst=[]
   for a,bp in zip(points,points[1:]+points[:1]):
    if (a[1]-c)*dir>=0:dst.append(a)
    if (a[1]-c)*(bp[1]-c)<0:
     dst.append((a+(np.array(bp)-a)*((c-a[1])/(bp[1]-a[1]))).tolist())
   points=dst
  if len(points)>1:items.append(sh.convex_hull(sh.multipoints(np.array(points)[:,::2])))
 if not items:return sh.GeometryCollection()
 return sh.union_all(items)
def triangulos(f,modo,rot,mx,sl):
 actual=f.mundo(mx,modo)
 v=(actual-np.array(sl['origen']))@rot.T
 assert abs(v-f.v[modo]).max()<.00075
 return v[f.f[modo]]
def campo(tri,xy,opcional=False):
 # Resolver todas las capas inferiores. Si hay escalera o puente alto, usa el plano más próximo al acceso.
 n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
 ok=abs(n[:,1])>1.e-9;tri=tri[ok];n=n[ok]
 polis=sh.polygons(tri[:,:,::2])
 arbol=sh.STRtree(polis)
 ix,it=arbol.query(sh.points(xy),predicate='intersects')
 y=tri[it,0,1]-((xy[ix]-tri[it,0,::2])*n[it,::2]).sum(1)/n[it,1]
 dentro=(y<.25)&(y>-.70)
 y=y[dentro];ix=ix[dentro];it=it[dentro]
 a=np.full(len(xy),np.inf);hi=np.full(len(xy),-np.inf)
 np.minimum.at(a,ix,y);np.maximum.at(hi,ix,y)
 if not opcional:
  assert np.isfinite(a).all(),('sin suelo',xy[~np.isfinite(a)][:4],sum(~np.isfinite(a)))
 return hi,a
def luz_lateral(geo,base,ad,der,largo,ancho):
 # En el rectángulo de la unión se mide el ancho perpendicular al paso. No incluir
 # el radio de las dos cabeceras, que alcanzaría tabiques ya fuera de la rampa.
 fin=base+ad*largo
 zona=sh.Polygon([base-der*ancho,base+der*ancho,fin+der*ancho,fin-der*ancho])
 borde=geo.intersection(zona)
 if borde.is_empty:return ancho
 return min(ancho,2*sh.LineString([base,fin]).distance(borde))
def medir(d,f,h,mx=None):
 k=d['ref'];sl=ficha(k);gt=cotas(k)
 if mx is None:mx=np.asarray(d['pose'])
 rot=mat(sl['giro'])
 def piso(p):
  return cot(p@rot[::2,::2]+sl['p'],h)-sl['cota']
 mats={n:triangulos(f,n,rot,mx,sl)for n in f.v if n in ('W','G','V')}
 g0=mats['G'];geo=banda(g0,.085,1.87 if k!='GR01'else 3.2)
 gr=k=='GR01';col=k=='AL01'
 ini=[];stats=[];rec=[]
 guia=np.array(gt['vertices'])[np.array(gt['caras'])]
 for q0 in gt['pasos']:
  base=np.array(q0['origen'])[::2];ad=np.array(q0['hacia']);der=np.array(q0['lateral'])
  largo=q0['largo'];ancho=q0['luz']
  # Muestra 4 mm hacia el interior desde cada jamba para evitar comparar puntos exteriores por redondeo del WRP.
  dist=np.linspace(.004,largo-.004,61)
  u=np.linspace(-ancho/2+.004,ancho/2-.004,49)
  pts=base+ad*dist[:,None,None]+der*u[None,:,None]
  ex=pts.reshape(-1,2)
  gui,_=campo(guia,ex)
  terreno=piso(ex)
  if col:hi=lo=terreno
  else:hi,lo=campo(mats['W'],ex)
  assert np.isfinite(hi).all()
  a=hi.reshape(pts.shape[:2]);t=terreno.reshape(a.shape)
  delta=np.max(abs(hi-gui));doble=np.max(abs(hi-lo));union=np.max(abs(t[0]-a[0]))
  pendiente=abs(np.diff(a,axis=0)).max()/(dist[1]-dist[0])
  paso=sh.Polygon(pts[[0,0,-1,-1],[0,-1,-1,0]])
  x=geo.intersection(paso)
  per=sh.LineString([base+ad*.015,base+ad*largo])
  puerta=luz_lateral(geo,base,ad,der,largo,ancho)
  stats.append(dict(nombre=q0['nombre'],luz=ancho,suelo_muestras=len(ex),coincidencia=delta,encuentro=union,hundido=max(0.,np.max(terreno-hi)),superposicion=doble,inclinacion=pendiente,libre=puerta,invasion=x.area,interseccion=x.length))
  ini.append(sh.Point(base+ad*(1.60 if gr else min(.60,largo*.8))))
  rec.append(per)
 if col:
  camino=sh.box(-.65,-sl['fondo']/2,.65,sl['fondo']/2)
  assert 'W'not in mats or not sh.intersects(sh.union_all(sh.polygons(mats['W'][:,:,::2])),camino)
 else:
  W=mats['W']
  p=W[(W[:,:,1].max(1)<.15)&(W[:,:,1].min(1)>-.65)]
  camino=sh.union_all(sh.polygons(p[:,:,::2])).buffer(.0015).buffer(-.0015)
 # Combinar componentes convexos con sus tapas, si existen, para obtener el espacio libre sobre el pavimento.
 def libre(radio):
  seguro=camino.buffer(-radio,quad_segs=8).difference(geo.buffer(radio,quad_segs=8))
  return any(all(c.covers(x)for x in ini)for c in sh.get_parts(seguro))
 ruta=next((v for v in ([1.5,1.30,1.,.80]if gr else [.50,.45,.4,.35,.30,.25])if libre(v)),0)
 r=dict(ref=k,modelo=d['modelo'],accesos=stats,radio_comprobado=ruta,matriz=mx,terreno=A['alturas'],base=WP)
 if gr:
  # Verificación independiente de 65 perfiles de rueda, con medio metro anterior y posterior.
  v=np.linspace(-1.596,1.596,65)
  xs=np.linspace(-5.5,5.5,1101)
  xy=np.stack(np.meshgrid(xs,v),-1)
  y=piso(xy.reshape(-1,2)).reshape(xy.shape[:2])
  suelo=y.copy();sel=abs(xs)<4.999
  hi,lo=campo(mats['W'],xy[:,sel].reshape(-1,2))
  y[:,sel]=hi.reshape(len(v),-1)
  slope=np.diff(y,axis=1)*100
  r['rodadura']=dict(secciones=len(v),intervalo=.01,maximo=float(abs(slope).max()),plano=float(abs(y[:,abs(xs)<=3.59]).max()),superposicion=float(abs(hi-lo).max()),total_muestras=y.size,curva_x=xs[::5],perfil=[dict(fila=v[i],suelo=suelo[i,::5],tablero=y[i,::5])for i in [0,15,32,49,64]])
 print(k,'paso libre probado',ruta*2,'umbrales',[[round(x[a],5)for a in ('libre','invasion','encuentro','coincidencia','superposicion','inclinacion')] for x in stats],flush=True)
 return r
def aceptar(r):
 k=r['ref'];assert r['radio_comprobado']>=(1.3 if k=='GR01'else .32),k
 for a in r['accesos']:
  assert a['encuentro']<.015 and a['hundido']<.01 and a['inclinacion']<.135 and a['superposicion']<.01,(k,a)
  assert a['libre']>a['luz']-.02 and a['invasion']<.001,(k,a)
 if k=='GR01':
  g=r['rodadura']
  assert g['plano']<.001 and g['superposicion']<.001 and g['maximo']<.06,g['maximo']
if __name__=='__main__':
 h=mundo().h;items=[]
 for k in sys.argv[1:]:
  r=medir(dato(k),forma(k),h)
  items.append(r)
 for r in items:
  aceptar(r)
  guardar(carpeta(r['ref'])/'encaje.json',r)
