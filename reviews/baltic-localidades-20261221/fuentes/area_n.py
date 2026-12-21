"""Entorno medido en el WRP de partida. Coordenadas del juego y carreteras del plano."""
from base_n import *
from solar_b import categoria,figura,datos_plantas,lineas,RETIRO,poligonos,crudo
from humedad_b import calidad,terreno,PROT
RADIO=225.
ORIGEN=O
N=read(T/'datos/nombres.json')
assert ens.inventario(N)==A['inventario']
def celdas(s,r=47):
 x,z=np.rint(s.p/6).astype(int)
 a,b=np.nonzero(terreno()[2047-z-r:2047-z+r+1,x-r:x+r+1])
 i=(x+b-r)*6;j=(z+r-a)*6
 return sh.box(i-3,j-3,i+3,j+3)
ALTURA_SV='62fe882006b31caeab5462377039b99cd9b4d9f31f3047d6ba3be243440677ba'
def zona_alturas(info):
 if not info.get('nodos'):
  assert info['terreno']==A['alturas']
  return H
 h=H.copy()
 assert info['terreno']==ALTURA_SV and info['ribera']['nodos']==info['nodos']
 for i,j,base,y in info['nodos']:
  assert h[i,j]==base and y!=base
  h[i,j]=y
 assert np.sum(h!=H)==108 and code(h.tobytes())==ALTURA_SV
 return h
def utilizar(h):
 global superficie
 assert h.dtype==H.dtype and h.shape==H.shape and code(h.tobytes())in (A['alturas'],ALTURA_SV)
 superficie=h
superficie=H
def relieve():return superficie
def elev(p):return cot(p,superficie)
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
  f=DATO/(k+'.npy');a=io.BytesIO();np.save(a,filas,allow_pickle=False);outdata(f,a.getvalue())
  lista=[]
  if (DATO/(k+'.json')).exists():
   s=Solar(k);assert np.array_equal(s.indices,js);lista=read(DATO/(k+'.json'))['fijos']
  for j in ([]if lista else np.flatnonzero(~ar)):
   m=filas[j]['matrix'];n=N[filas[j]['model']]
   try:s,g=figura(n,m)
   except Exception as e:raise ValueError((k,n))from e
   if g.distance(sh.Point(p))<RADIO or g.is_empty:
    assert not g.is_empty,(k,n)
    lista.append((int(js[j]),s,sh.to_wkb(g,hex=True)))
  save(DATO/(k+'.json'),dict(origen=WP,centro=p,filas=sha(f),indices=js,fijos=lista))
  resumen[k]=dict(plantas=int(ar.sum()),objetos=len(lista),vias=sorted(set(s for s,g in segmentos(k))))
  print(k,len(lista),len(js),','.join(resumen[k]['vias']),flush=True)
 if not claves:save(DATO/'inventario.json',resumen)
class Solar:
 def __init__(self,k):
  self.k=k;self.p=ORIGEN[k];j=read(DATO/(k+'.json'))
  assert j['origen']==WP and np.allclose(j['centro'],self.p)
  f=DATO/(k+'.npy')
  assert sha(f)==j['filas']
  self.filas=np.load(f,allow_pickle=False);self.indices=np.array(j['indices'])
  self.fijos={i:('calzada' if s=='ribera' and '/pavement/' in N[self.row(i)['model']] else s,sh.from_wkb(w))for i,s,w in j['fijos']}
  self.ar=np.isin(self.filas['model'],list(ca.GR))
  self.verde=self.filas[self.ar];self.ids=self.indices[self.ar]
  self.pts,self.esc,self.rad,self.tip=datos_plantas(self.verde)
  self.xz=self.pts[:,::2];self.arb=cKDTree(self.xz)
  self.vias=list(segmentos(k))
 def row(self,j):
  ii=np.searchsorted(self.indices,j);assert self.indices[ii]==j
  return self.filas[ii]

def revisar(k):
 s=Solar(k)
 print(k,'fijos',collections.Counter(t for j,(t,g)in s.fijos.items()),'apoyos',len(celdas(s)),flush=True)
 for t,g in s.vias:
  if g.length>12 and g.distance(sh.Point(s.p))<110:print(t,round(g.length,1),np.rint(sh.get_coordinates(g.simplify(6))-s.p).astype(int).tolist()[:17])
if __name__=='__main__':
 if sys.argv[1:]and sys.argv[1]=='ver':
  for k in sys.argv[2:]:revisar(k)
 else:preparar(sys.argv[1:])
