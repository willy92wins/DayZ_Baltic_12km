"""Croquis local de los accesos del ODOL. La línea representa un paso geométrico, sin simular a la IA."""
from encaje_o import *
import heapq,math

def poligonos(g):
 if isinstance(g,sh.Polygon):
  if not g.is_empty and g.area>.00001:yield g
 elif hasattr(g,'geoms'):
  for part in g.geoms:yield from poligonos(part)
def bordes(g):
 for p in poligonos(g.simplify(.009)):
  for l in [p.exterior,*p.interiors]:
   a=np.array(l.coords).round(3)
   if len(a)>3:yield a.tolist()
def perfil(espacio,x,y):
 # A* sobre una retícula de 8 cm. El grafo sólo propone. Cada tramo del resultado se comprueba como segmento continuo.
 if espacio.covers(sh.LineString([x,y])):return [x,y]
 inferior=np.array(espacio.bounds[:2]);superior=np.array(espacio.bounds[2:])
 puntos=np.stack(np.meshgrid(*[np.arange(a,b,.08)for a,b in zip(inferior,superior)]),axis=-1)
 libres=sh.contains_xy(espacio,puntos[:,:,0],puntos[:,:,1])
 def elegir(p):
  ds=np.where(libres,((puntos-p)**2).sum(2),np.inf)
  q=np.unravel_index(ds.argmin(),ds.shape)
  assert ds[q]<.015 and espacio.covers(sh.LineString([p,puntos[q]]))
  return tuple(map(int,q))
 a=elegir(x);b=elegir(y)
 def coste(c):return math.hypot(c[0]-b[0],c[1]-b[1])
 bolsa=[(coste(a),0.,a)];mejor={a:0.};ant={};alto,ancho=libres.shape
 movimientos=[(i,j,math.hypot(i,j))for i in [-1,0,1]for j in [-1,0,1]if i or j]
 while bolsa:
  _,s,c=heapq.heappop(bolsa)
  if c==b:break
  if s>mejor[c]:continue
  for i,j,w in movimientos:
   u,v=d=(c[0]+i,c[1]+j)
   if 0<=u<alto and 0<=v<ancho and libres[u,v]and libres[c[0],v] and libres[u,c[1]]and s+w<mejor.get(d,math.inf):
    mejor[d]=s+w;ant[d]=c
    heapq.heappush(bolsa,(s+w+coste(d),s+w,d))
 assert b in mejor
 bruto=[y,puntos[b]]
 while b!=a:
  b=ant[b];bruto.append(puntos[b])
 simple=[x]
 while bruto:
  at=next(n for n,v in enumerate(bruto)if espacio.covers(sh.LineString([simple[-1],v])))
  simple.append(bruto[at]);bruto=bruto[:at]
 return simple
def plano(k):
 d=dato(k);f=forma(k);sl=ficha(k)
 t={n:f.v[n][f.f[n]]for n in f.f if n in ('W','G','V')}
 g=banda(t['G'],.085,3.2 if k=='GR01'else 1.87)
 a,b=sl['ancho']/2,sl['fondo']/2
 if k=='AL01':
  terreno=sh.box(-a,-b,a,b)
 else:
  w=t['W'];w=w[(w[:,:,1].max(1)<.15)&(w[:,:,1].min(1)>-.65)]
  terreno=sh.union_all(sh.polygons(w[:,:,::2])).buffer(.0015).buffer(-.0015)
 topo=sh.union_all(sh.polygons(t['V'][:,:,::2]),grid_size=.003)
 patas=[];bocas=[];tramo=[]
 for q0 in cotas(k)['pasos']:
  base=np.asarray(q0['origen'])[::2];ad=np.asarray(q0['hacia']);der=np.asarray(q0['lateral'])
  l=der*q0['luz']/2;j=base+ad*.02;h=base-ad*2.35
  patas.append(sh.Polygon([h-l,h+l,j+l,j-l]));tramo.append(base-ad*.52)
  bocas.append(dict(nombre=q0['nombre'],punto=base.round(3).tolist(),dir=ad.tolist(),luz=q0['luz']))
 paso=sh.union_all([terreno,*patas])
 rad=1.50 if k=='GR01'else .60 if k=='AL01'else .50
 interior=paso.buffer(-rad-.01,quad_segs=12).difference(g.buffer(rad+.01,quad_segs=12))
 pieza=next(p for p in poligonos(interior)if all(p.covers(sh.Point(x))for x in tramo))
 puntos=np.array(perfil(pieza,*tramo)).round(3)
 eje=sh.LineString(puntos)
 ancho=min(eje.distance(g),eje.distance(paso.boundary))*2
 assert ancho>=2*rad and paso.covers(eje)and eje.is_simple,(k,ancho)
 print(k,'eje',len(puntos),round(eje.length,2),'diámetro',round(ancho,3),flush=True)
 traza=dict(ref=k,modelo=d['modelo'],radio=rad,diametro_libre=ancho,recorrido=round(eje.length,2),
  contorno=list(bordes(topo)),suelo=list(bordes(terreno)),solidos=list(bordes(g.buffer(.035,quad_segs=2))),
  linea=puntos.tolist(),pasos=bocas)
 guardar(carpeta(k)/'paso.json',traza)
 return traza
if __name__=='__main__':
 for k in sys.argv[1:]or REFS:plano(k)
