"""Huellas efectivas y corredores de cada localidad. WRP en ejes X Z y altura Y."""
from eje_hitos import *
from catalogo import vertices
from shapely.affinity import affine_transform,translate
REG=Path('E:/codex-tmp/baltic-poblamiento-1712/taller/obra02/registro.json')
TIPOS=('arbol','mata','leña')
def centro(k):return np.array(LOTES[k]['centro'])
@lru_cache(None)
def registro():
 b=REG.read_bytes()
 assert code(b)=='c3382b4e979dc31af803ceb0a69f73ef2e5b23484a43c720e77da5ac67aaef4b'
 return {int(v['id']):v for v in json.loads(b).values()}
def nombre(p):return Path(p).stem
def uso(n,i):
 if '/via/' in n or '/locales/'in n:return 'calle'
 if '/rail/'in n:return 'tren'
 if 'water' in n or '/streams/' in n:return 'agua'
 if '/plants' in n:
  if nombre(n).startswith('t_'):return 'arbol'
  if nombre(n).startswith('b_'):return 'mata'
  return 'leña'
 if 'lamp_'in n:return 'luz'
 if 'waterpump' in n:return 'bomba'
 if i in registro():return registro()[i]['uso']
 if n in MODELOS.values():return 'hito'
 return 'otra'
def pbo_read(p,f,tab):
 if p.startswith('dz/'):return (DZ.parent/p).read_bytes()
 if p in MODELOS.values():return (Z/'project'/p).read_bytes()
 if p.startswith(WORLD+'/'):return get(f,tab[p[len(WORLD)+1:]])
 pre,fil=p.split('/',1);ar=PRIV/(pre+'.pbo')
 assert ar.is_file()
 with ar.open('rb') as g:return get(g,table(ar)[1][fil])
def native(b):
 o=od.ODOL.from_bytes(b,strict=True);assert not o.lod_errors
 return o
def pts(l):
 if not l:return np.empty((0,3))
 return vertices(l,np.zeros(3))[:,[0,2,1]]
def hull(a):
 if len(a)<3:return sh.Polygon()
 return sh.convex_hull(sh.multipoints(a[:,:2])).simplify(.014)
def sombra(l,v=None,low=None,high=None):
 if not l:return sh.Polygon()
 if v is None:v=pts(l)
 tri=np.array(list(caras(l)),int)
 if not len(tri):return sh.Polygon()
 vv=v[tri]
 if high is not None:vv=vv[vv[:,:,2].min(axis=1)<=high]
 if low is not None:vv=vv[vv[:,:,2].max(axis=1)>=low]
 if not len(vv):return sh.Polygon()
 pg=sh.polygons(vv[:,:,:2]);a=sh.area(pg)
 return sh.union_all(pg[a>1e-8],grid_size=.0005).simplify(.002)
def transform(a,m):
 return affine_transform(a,[m[0],m[6],m[2],m[8],m[9],m[11]])
def resumen(n,typ,data):
 o=native(data)
 f=o.lods[0]
 if typ in TIPOS:f=next((l for l in o.lods if l.resolution<3.5 and len(l.vertices)>80),f)
 g,r=nearlod(o,1e13),nearlod(o,3e15);a=pts(f);b=pts(g)
 vis=hull(a);geo=hull(b)
 if typ in TIPOS:
  if len(b):
   aux=hull(b[b[:,2]<b[:,2].min()+3.8])
   if not aux.is_empty:geo=aux
  if geo.area<.01:
   geo=sh.Point(vis.centroid).buffer(.21 if typ=='arbol'else .34)
  paso=geo
 elif typ in ('calle','agua','tren'):
  vis=sombra(f);geo=sombra(g)
  paso=sombra(r) if r else vis
  if typ=='agua' and vis.area==0:vis=paso if paso.area>0 else hull(a)
 elif typ=='hito':
  paso=sombra(g,high=2.2);geo=sombra(g);vis=sombra(f)
 else:
  paso=sombra(g) if len(b)else vis
  geo=paso if paso.area>0.01 else geo
 if vis.area==0:vis=geo
 if geo.area==0:geo=vis
 if paso.area==0:paso=geo
 assert vis.area>0,n
 return dict(sha=code(data),tipo=typ,vis=vis.wkb_hex,geo=geo.wkb_hex,paso=paso.wkb_hex,abajo=float(a[:,2].min()),arriba=float(a[:,2].max()),base=mibase(o))
def mibase(o):
 a=pts(nearlod(o,1e13))
 if not len(a):a=pts(o.lods[0])
 return a[a[:,2].argmin()].tolist()
def precalcular():
 clases={MODELOS[k]:'hito'for k in IDS}
 for sid in IDS:
  for i,q in vecinos(sid).items():
   n,m=q['path'],q['m']
   if not n.startswith('dz/')or np.max(abs(m[[9,11]]-centro(sid)))<132:clases[n]=uso(n,i)
 print('Modelos',len(clases),flush=True)
 with (PRIV/PBO).open('rb')as f:
  ta=table(PRIV/PBO)[1]
  resumenes={}
  for n,t in clases.items():
   if n.startswith('dz/') and not (DZ.parent/n).is_file():raise FileNotFoundError(n)
   b=pbo_read(n,f,ta)
   try:c=resumen(n,t,b)
   except Exception:print('Falla',n,flush=True);raise
   resumenes[n]=c
   if len(resumenes)%50==0:print(len(resumenes),flush=True)
 save(DAT/'huellas.json',resumenes)
 for k in IDS:
  print(k,Counter(y['tipo']for y in calles(k).values()))
@lru_cache(None)
def catalogo():
 base=read(DAT/'huellas.json')
 for o in base.values():
  for f in ('geo','paso','vis'):o[f]=sh.from_wkb(o[f])
 return base
def instancia(n,t,i,m):
 reg=registro().get(i);r=catalogo()[n]
 ref=reg['ref'] if reg else str(i)
 if t=='hito':ref=next(k for k in IDS if NEW[k]==i)
 return dict(ref=ref,id=i,tipo=t,path=n,m=m,min=m[10]+m[4]*r['abajo'],max=m[10]+m[4]*r['arriba'],**{k:transform(r[k],m) for k in ('geo','paso','vis')})
@lru_cache(None)
def calles(k):
 r={}
 for i,q in vecinos(k).items():
  n,m=q['path'],q['m']
  if n.startswith('dz/')and np.max(abs(m[[9,11]]-centro(k)))>=132:continue
  if i in registro():
   g=registro()[i]
   assert g['path']==n and np.array_equal(np.float32(g['matrix']),m) and g['sha']==catalogo()[n]['sha'],g['ref']
  y=instancia(n,uso(n,i),i,m)
  if sh.distance(y['vis'],sh.Point(centro(k)))>142:continue
  r[y['ref']]=y
 return r
def casa(k,m):return instancia(MODELOS[k],'hito',NEW[k],np.asarray(m))
def patio():return sh.Polygon(LOTES['U02']['giro_camion']['contorno'])
if __name__=='__main__':precalcular()
