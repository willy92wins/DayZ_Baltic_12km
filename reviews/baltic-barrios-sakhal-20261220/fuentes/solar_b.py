"""Entorno real de cada población. Los apartaderos del ferrocarril no son calles."""
from vivienda_b import *
from lugares16 import poligonos
TODOS={v['id']:v for v in ca.URB['propuestas']if v['grupo']=='población'}
EXENTOS={'L0090':'Capital y metro pendientes de proyecto','L1219':'Piloto verificado','L0091':'Piloto verificado'}
POB={k:v for k,v in TODOS.items() if k not in EXENTOS}
HITOS={i['ref']:np.array(i['centro'][::2])for i in M['oficios']}
ORIGEN={k:np.array(v['p'],float)for k,v in POB.items()}
# Mgá tiene dos referencias. La de los ferroviarios es la parada construida, a 300 m del punto OSM.
ORIGEN['L2124']=HITOS['L2124']
# Entre el puesto fronterizo y la estación, fuera del talud ocupado por la aduana.
ORIGEN['L0000']=np.array([2136.,6857.])
def nombre(k):return k+'-poniente'if k=='L0000'else k
SEL=['carreteras','principales','pistas','caminos','tren','llegadas','playa']
RETIRO=dict(zip(SEL,[5.2,6.6,3.8,2.1,10.5,1.9,2.6]))
RADIO=145.
def red():
 for grupo in SEL:
  if grupo=='llegadas':li=[i['p']for i in ca.URB['llegadas'].values()if 'p'in i]
  elif grupo=='playa':li=[i['plano']for i in ca.RIB['puntos'].values()if 'plano'in i]
  else:li=ca.RED[grupo]
  yield grupo,sh.STRtree([sh.LineString(q)for q in li if len(q)>1])
@lru_cache(1)
def lineas():return dict(red())
def categoria(n):
 if 'baltic_water' in n or '/streams/' in n or '/water/'in n or 'baltic_stream'in n or '/pavement/'in n:return 'ribera'
 if '/via/'in n:return 'calzada'
 if '/rail/'in n:return 'ferro'
 if '/plants' in n:return 'verde'
 return 'fijo'
def figura(n,m):
 s=categoria(n)
 try:f=forma(n)
 except AssertionError:
  # Conectores sin caras físicas y piezas de río sin LOD visual. Envolvente conservadora.
  z=crudo(n)
  assert (not z.lods[0].faces and s=='ribera')or not any(l.faces for l in z.lods),n
  pts=np.array([fm.xyz(v) for l in z.lods for v in l.vertices])
  assert len(pts),n
  return ('ribera'if s=='ribera'else'fijo'),sh.convex_hull(sh.multipoints((pts@m[:9].reshape(3,3)+m[9:])[:,::2])).buffer(.5)
 if s in ('calzada','ribera','ferro'):
  z='V'
  g=poligonos(f.mundo(m,z),f.f[z],.055)
  if 'G'in f.v:g=g.union(poligonos(f.mundo(m,'G'),f.f['G'],.02))
  if not g.is_valid:g=sh.make_valid(g)
 else:g=sh.convex_hull(sh.multipoints(np.vstack([f.mundo(m,k)[:,::2]for k in ('V','G')if k in f.v]))).simplify(.015)
 return s,g
def datos_plantas(filas):
 j=filas['model'];m=filas['matrix'].astype(float);r=m[:,:9].reshape(-1,3,3)
 if not len(j):return np.empty((0,3)),np.empty(0),np.empty((0,3)),np.array([],str)
 p=m[:,9:]-np.einsum('bi,bij->bj',np.array([ca.GR[k]['centro']for k in j]),r)
 talla=np.linalg.norm(m[:,:3],axis=1)
 radio=np.array([[ca.GR[k][u]for u in ('radio','radioV','copa')]for k in j])*talla[:,None]
 tip=np.array([ca.GR[k]['tipo']for k in j])
 return p,talla,radio,tip
DATO=T/'solares'
def segmentos(k):
 o=ORIGEN[k];box=sh.Point(o).buffer(RADIO)
 for s,t in lineas().items():
  for j in sorted(t.query(box)):
   for g in sh.get_parts(t.geometries[j].intersection(box)):
    if g.geom_type=='LineString'and g.length>.02:yield s,g
def preparar(claves=()):
 d=mundo()
 o=d.obj
 xz=o['matrix'][:,9::2];ind=cKDTree(xz)
 DATO.mkdir(parents=True,exist_ok=True)
 resumen={}
 for k,p in ORIGEN.items():
  if claves and k not in claves:continue
  js=np.sort(ind.query_ball_point(p,RADIO+76))
  filas=o[js];ar=np.isin(filas['model'],list(ca.GR))
  f=DATO/(nombre(k)+'.npy');a=io.BytesIO();np.save(a,filas,allow_pickle=False);outdata(f,a.getvalue())
  lista=[]
  if (DATO/(nombre(k)+'.json')).exists():
   s=Solar(k);assert np.array_equal(s.indices,js);lista=read(DATO/(nombre(k)+'.json'))['fijos']
  for j in ([]if lista else np.flatnonzero(~ar)):
   m=filas[j]['matrix'];n=N[filas[j]['model']]
   try:s,g=figura(n,m)
   except Exception as e:raise ValueError((k,n))from e
   if g.distance(sh.Point(p))<RADIO or g.is_empty:
    assert not g.is_empty,(k,n)
    lista.append((int(js[j]),s,sh.to_wkb(g,hex=True)))
  save(DATO/(nombre(k)+'.json'),dict(origen=WP,centro=p,filas=sha(f),indices=js,fijos=lista))
  resumen[k]=dict(plantas=int(ar.sum()),objetos=len(lista),vias=sorted(set(s for s,g in segmentos(k))))
  print(k,len(lista),len(js),','.join(resumen[k]['vias']),flush=True)
 if not claves:save(DATO/'resumen-poniente.json',resumen)
class Solar:
 def __init__(self,k):
  self.k=k;self.p=ORIGEN[k];j=read(DATO/(nombre(k)+'.json'))
  assert j['origen']==WP and np.allclose(j['centro'],self.p)
  f=DATO/(nombre(k)+'.npy')
  assert sha(f)==j['filas']
  self.filas=np.load(f,allow_pickle=False);self.indices=np.array(j['indices'])
  self.fijos={i:(s,sh.from_wkb(w))for i,s,w in j['fijos']}
  self.ar=np.isin(self.filas['model'],list(ca.GR))
  self.verde=self.filas[self.ar];self.ids=self.indices[self.ar]
  self.pts,self.esc,self.rad,self.tip=datos_plantas(self.verde)
  self.xz=self.pts[:,::2];self.arb=cKDTree(self.xz)
  self.vias=list(segmentos(k))
 def row(self,j):
  ii=np.searchsorted(self.indices,j);assert self.indices[ii]==j
  return self.filas[ii]
if __name__=='__main__':preparar(sys.argv[1:])
