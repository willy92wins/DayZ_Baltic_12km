from lectura_king import *
from catalogo import caras,nearlod,vertices
import odol_reader as od
from shapely import affinity
@lru_cache(None)
def crudo(n):
 if n.startswith('dz/'):return (Path('P:/')/n).read_bytes()
 if n.startswith(WORLD+'/'):pb,key=PRIV/PBO,n[len(WORLD)+1:]
 else:
  p,key=n.split('/',1);pb=PRIV/(p+'.pbo')
 assert pb.name in ANT['archivos']
 ta=ind(pb)
 with pb.open('rb') as f:return get(f,ta[key])
@lru_cache(8)
def ind(p):return table(p)[1]
def leer(n):
 b=crudo(n);return od.ODOL.from_bytes(b,strict=True),code(b)
def huellas(o):
 n=o['nombre'];m=o['m']
 obj,h=leer(n)
 vl=obj.lods[0]
 res=dict(sha=h,id=o['id'],path=n,matriz=m)
 vs={}
 for k,l in [('vis',vl),('geo',nearlod(obj,1e13)),('paso',nearlod(obj,3e15))]:
  if l is None or not l.faces:continue
  p=vertices(l,np.zeros(3))@m[:9].reshape(3,3)+m[9:]
  q=p[:,[0,2,1]][np.array(list(caras(l)),int)]
  tri=sh.polygons(q[:,:,:2])
  g=sh.union_all(tri[sh.area(tri)>.0000001],grid_size=.0001)
  vs[k]=q
  res[k]=dict(xz=g.wkb_hex,extremos=np.stack([q.min((0,1)),q.max((0,1))]),sup=g.area,caras=len(q))
 return res,vs
def perfiles():
 datos=[];superficies={}
 for q in recorte():
  if q['flora']or min(np.linalg.norm(q['raiz']-p)for p in [(3655.,6870.),(3950.,6859.)])>170:continue
  if not ('/pavement/'in q['nombre']or '/rail/'in q['nombre']):continue
  t,b=huellas(q)
  if '/rail/'in q['nombre']:
   for a,g in b.items():superficies[str(q['id'])+'_'+a]=g.astype(float)
  v=t['vis']
  if np.linalg.norm(q['raiz']-[3950.,6859.])<75 or np.linalg.norm(q['raiz']-[3656.,6871.])<30:print(t['path'].split('/')[-1],t['id'],v['extremos'].round(2).tolist(),{k:len(u)for k,u in b.items()})
  datos.append(t)
 print(len(datos),'modelos de superficie',flush=True)
 save(DAT/'superficies.json',datos)
 with io.BytesIO()as f:
  np.savez(f,**superficies)
  grabar(DAT/'rail.npz',f.getvalue())
@lru_cache(None)
def huella(tipo='rail',capa='vis'):
 return sh.union_all([sh.from_wkb(o[capa]['xz'])for o in read(DAT/'superficies.json') if '/'+tipo+'/'in o['path']and capa in o],grid_size=.0004)
def rot(a):
 s,c=np.sin(np.deg2rad(a)),np.cos(np.deg2rad(a))
 return np.array([[c,s],[-s,c]])
def eje(p,a,pt):return np.array(pt)@rot(a)+p
def local(p,a,pt):return (np.array(pt)-p)@rot(a).T
def polig(p,a,x,X,y,Y):return sh.Polygon(eje(p,a,[(x,y),(X,y),(X,Y),(x,Y)]))
def rectas():
 for p,a,T,n in [([3655.5,6871.],226.7,'pavement','pistas'),([3950.,6859.],84.9,'rail','caminos')]:
  g=huella(T)
  print('Escenario',p,a,g.area)
  for i0 in range(-24,25,4):
   l=sh.LineString(eje(p,a,[(i0,-17),(i0,17)]));v=sh.get_coordinates(g.intersection(l))
   pt=eje(p,a,[(i0,t)for t in range(-10,14,2)]);e=local(p,a,v)[:,1]
   print(i0,('%.2f %.2f'%(min(e),max(e)))if len(e)else '---',' '.join('%.2f'%v for v in cota(pt)))
if __name__=='__main__':perfiles();rectas()
