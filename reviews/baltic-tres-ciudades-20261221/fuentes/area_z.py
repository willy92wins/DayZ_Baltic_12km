"""Entorno medido en el WRP de partida. Coordenadas del juego y carreteras del plano."""
from base_z import *
from solar_b import categoria,figura,datos_plantas,lineas,RETIRO,poligonos,crudo
from humedad_b import calidad,terreno,PROT
RADIO=268.
ORIGEN=O
N=read(T/'datos/nombres.json')
assert ens.inventario(N)==A['inventario']
def celdas(s,r=47):
 x,z=np.rint(s.p/6).astype(int)
 a,b=np.nonzero(terreno()[2047-z-r:2047-z+r+1,x-r:x+r+1])
 i=(x+b-r)*6;j=(z+r-a)*6
 return sh.box(i-3,j-3,i+3,j+3)
def elev(p):return cot(p,H)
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
 if not claves:save(DATO/'inventario.json',resumen)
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

def previa(k):
 s=Solar(k)
 print(k,'Hitos',[(v['nombre'],np.rint(np.array(v['centro'][::2])-s.p))for v in M['oficios'] if v['ref']==K[k]])
 print('Viviendas',[(d['tipo'],np.round(d['matrix'][9::2]-s.p,1).tolist())for d in previas(k)])
 print('Estaciones',[(v['nombre'],np.round(np.array(v['p'])-s.p,1).tolist())for v in ca.RED['estaciones']if np.linalg.norm(np.array(v['p'])-s.p)<1100.])
 print('Elementos',collections.Counter(t for j,(t,g)in s.fijos.items()))
 print('Suelo',s.p,elev(s.p),len(celdas(s)))
 for t,g in s.vias:
  if g.length>12: print(t,round(g.length),np.rint(sh.get_coordinates(g.simplify(6))-s.p).astype(int).tolist()[:16])
if __name__=='__main__':
 preparar(sys.argv[1:])
 for k in K:previa(k)
