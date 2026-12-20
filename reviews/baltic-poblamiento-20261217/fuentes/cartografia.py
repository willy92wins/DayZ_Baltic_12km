"""Cartografía de los tres núcleos. Cada par es X este, Z norte del mundo del juego."""
from identidad import *
from calzada import CURSOS,alineacion
from ramas import bandas,original
from html import escape
from pathlib import Path
import base64
EXT={
 'M':(8604,9901,8852,10185),'B':(5529,7989,5856,8182),
 'U':(2921,8497,3152,8650),'P':(3108,8711,3260,8861)}
# Ventanas del plano constructivo. Incluyen el camino, el emplazamiento y la aproximación principal.
VENTANA={'M01':(8776.6,10120.6,90.),'B01':(5716.,8125.5,65.),'U01':(3027.,8601.75,62.),'U02':(3166.,8804.,86.)}
LOCAL={'M':'Moskovski','B':'Begunitsy','U':'Ust-Luga','P':'Ust-Luga'}
NOMBRE={'M':'La cabecera','B':'La curva y los huertos','U':'El barrio de pesca','P':'El cargadero'}
LETRAS={'M':'M01','B':'B01','U':'U01','P':'U02'}
PALETA={'fondo':'#F3EFDF','campo':'#E6E7D5','agua':'#A6CED2','mar':'#43848E','rellano':'#DBD5C2','nivel':'#C9CABC','vegetal':'#C3CFAD','tronco':'#89997A','nuevo':'#91AD83',
       'borde':'#634F45','vivienda':'#AF694D','anexo':'#B09A80','servicio':'#4B7D79','negocio':'#B68D41','taller':'#67787C','carga':'#A08968',
       'barca':'#407F8A','detalle':'#766D60','calle':'#FFFCED','cerca':'#8F8676','paseo':'#F5F1E4','via':'#4D5550','firme':'#D1CEC0',
       'linde':'#BB4C28','lote':'#F9E2B6','propuesto':'#EBAD72','detalle_obra':'#D47549','acceso':'#105C62','camion':'#88B9B0','pilar':'#66391F',
       'papel':'#FCFAF3','ink':'#19362F','soft':'#52665F','acento':'#A24422','secundario':'#E7E1CC'}
def traza(xs,n=3):return np.round(xs,n).tolist()
def lineas(geom):
 if geom.is_empty:return
 if geom.geom_type in ('LineString','LinearRing'):yield sh.get_coordinates(geom)
 elif geom.geom_type=='Polygon':yield from lineas(geom.exterior)
 elif hasattr(geom,'geoms'):
  for part in geom.geoms:yield from lineas(part)
def poligonos(g):
 if g.is_empty:return
 if g.geom_type=='Polygon':yield g
 elif hasattr(g,'geoms'):
  for w in g.geoms:yield from poligonos(w)
def recortar(v,y,c):
 # Interpolación de las aristas de cada triángulo. Mantiene el mismo corte diagonal que el WRP.
 a=[];cortes=[]
 for k in range(3):
  j=(k+1)%3
  if y[k]<c:a.append(v[k])
  if (y[k]<c)!=(y[j]<c):
   p=v[k]+(v[j]-v[k])*((c-y[k])/(y[j]-y[k]))
   a.append(p);cortes.append(p)
 return a,cortes
def relieve(h,box):
 arr=defaultdict(list);wet=[]
 x,z,X,Z=box.bounds
 for i in np.arange(6*math.floor(x/6.),X,6):
  for j in np.arange(6*math.floor(z/6.),Z,6):
   pts=matriz([[i,j+6.],[i+6.,j+6.],[i+6.,j],[i,j]])
   y=coords(h,pts)
   for tri in [[0,1,2],[0,2,3]]:
    v=pts[tri];t=y[tri]
    for c in range(math.ceil(t.min()),math.ceil(t.max())):
     a,par=recortar(v,t,c)
     if len(par)==2 and norm(par[0]-par[1])>.0001:arr[c].append(np.round(par,5))
    if t.min()<.75:
     a,_=recortar(v,t,.75)
     if len(a)>2:wet.append(sh.Polygon(np.round(a,5)))
 niveles=[]
 for c,ls in arr.items():
  g=sh.line_merge(sh.multilinestrings(np.array(ls))).intersection(box)
  for l in lineas(g.simplify(.14)):niveles.append([c,traza(l)])
 agua=sh.union_all(wet).intersection(box)
 return niveles,[traza(sh.get_coordinates(p.exterior))for p in poligonos(agua.simplify(.12))]
def plantacion(loc,box):
 k=loc.replace('P','U')
 ob,pie,idx,es,sc,rad=finales(k)
 cerca=np.flatnonzero(sh.intersects(sh.points(xz(pie)),box.buffer(6.)))
 return [traza([*xz(pie[i]),np.clip(rad[i,0]*.78,.44,6.6)],2)for i in cerca if es[i]['tipo'] not in ('carrizo','tronco')]
def troncos(loc,box):
 ob,pie,idx,es,sc,rad=finales(loc.replace('P','U'))
 salida=[]
 for i in np.flatnonzero(sh.intersects(sh.points(xz(pie)),box.buffer(5.))):
  if es[i]['tipo']!='tronco':continue
  mat=matriz(ob[i]['matrix'])
  v,_=original(int(ob[i]['model']))
  p=xz(v@mat[:9].reshape(3,3)+mat[9:])
  g=sh.convex_hull(sh.multipoints(p)).simplify(.07)
  if g.area>.02:salida.append(traza(sh.get_coordinates(g),2))
 return salida
def artefactos(q,reg):
 o=reg[q.ref]if not q.futuro else None
 return dict(id=ref_publica(q),k=q.k,tipo=q.uso,p=traza(q.p),pl=traza(sh.get_coordinates(q.huella)[:-1])if q.uso!='verde'else [],
  radio=round(q.radio*.78,2)if q.uso=='verde'else 0,puertas=traza([p for p,n in q.puertas]),numero=o['id']if o else None)
def mapa(loc,li,h,reg):
 box=sh.box(*EXT[loc])
 niveles,agua=relieve(h,box)
 vias=[]
 for tipo,rutas in pasos(loc).items():
  if tipo not in ('tren','carreteras','llegadas','orilla','pistas','caminos'):continue
  for k,tr in rutas:
   for l in lineas(box.intersection(tr)):vias.append([tipo,traza(l)])
 visto={n:l for n,l,d in bandas(loc)}
 calles0=[[q.nom,q.firme,q.ancho,traza(sh.get_coordinates(visto.get(q.nom,q.linea)))]for q in calles_loc(loc)]
 li0=[artefactos(q,reg)for q in li if q.loc==loc]
 return dict(caja=list(box.bounds),id=loc,nombre=LOCAL[loc],titulo=NOMBRE[loc],hito=LETRAS[loc],
  lineas=niveles,agua=agua,arboles=plantacion(loc,box),madera=troncos(loc,box),vias=vias,viales=calles0,
  patios=[traza(sh.get_coordinates(g.exterior))for g,t in patios(loc)],objetos=li0)
def cartografia(root):
 li=traer()
 reg=read(root/'registro.json')
 fichas=read(root/'hitos.json')
 h,g=firme()
 assert code(h.tobytes())==read(root/'wrp.json')['alturas']
 for q in li:
  if q.futuro:continue
  assert q.q['path']==reg[q.ref]['path']
  mat=matriz(reg[q.ref]['matrix'])
  assert norm(q.p-(xz(mat[9:]+(q.c-q.q['centro'])@mat[:9].reshape(3,3))))<.0014
 return dict(mapa=fichas['mapa'],mundo=fichas['mundo'],uso=fichas['unidades'],fichas=fichas['lotes'],paleta=PALETA,
  credito=plano()[0]['osm']['credito'],sectores={k:mapa(k,li,h,reg)for k in 'MBUP'})
if __name__=='__main__':
 root=Path(sys.argv[1])
 doc=cartografia(root)
 put(root/'plano.json',enc(doc))
 print([(k,len(v['objetos']),len(v['arboles']))for k,v in doc['sectores'].items()])
