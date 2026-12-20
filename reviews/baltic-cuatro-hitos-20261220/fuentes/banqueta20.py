"""Cotas bajo los seis oficios. Triángulos leídos de la pieza real con su transformación WRP."""
from solares20 import *
from lotes20 import pieza
Q=Lugar('Q',8778.72,10125.44,-9.67,5.49118,54,'Q')
D=Lugar('D',5722.10009765625,8136.5,-3.8,8.350000381469727,48,'D')
U=Lugar('U',3030.679931640625,8598.5498046875,163.5,1.9529999494552612,49,'U')
B=Lugar('B',5340.35,7064.55,175.25,9.56,35,'B')
for q in (Q,D,U,B):CENT[q.n]=q.p.tolist()
ZONAS=dict(SIT,Q=Q,D=D,U=U,B=B)
SEIS=[B,Q,G,U,M,D]
@lru_cache(None)
def previo():
 doc=read(DAT/'sector07.json'if (DAT/'sector07.json').is_file()else Z/'terrenos07/seleccion.json')
 assert doc['origen']==ANT['mundo']and len(doc['nuevos'])==288
 h=H.copy()
 for i,j,b,v in doc['nodos']:
  assert h[i,j]==b and h[i,j]!=v
  h[i,j]=v
 assert code(h.tobytes())==doc['terreno']
 return doc,h
def nd(l,qq):return cot(l.w(qq),previo()[1])-l.y
def herencia(l):
 ids={'G':[19402763,19402785],'M':[19402762,19402781],'Q':[19402512,19402513,19402514],'D':[19402536,19402539],'U':[19402537,19402540]}
 for i in ids.get(l.n,[]):
  if i<19402633:
   ob,=[o for o in vecinos(l.n,80)if o['ids']==i]
   n=N[ob['model']];ma=ob['matrix']
  else:
   ob,=[o for o in previo()[0]['nuevos'] if o['id']==i]
   n=ob['path'];ma=ob['matrix']
  f=DAT/'apoyos'/n
  if not f.exists():
   from cuatro import BASE,WORLD,PBO,table,get
   p,k=(BASE/PBO,n[len(WORLD)+1:])if n.startswith(WORLD+'/')else(BASE/(n.split('/')[0]+'.pbo'),n.split('/',1)[1])
   ta=table(p)[1]
   with p.open('rb') as file:b=get(file,ta[k])
  else:b=f.read_bytes()
  s=Forma(n,b)
  if i>=19402633:assert s.sha==ob['sha']
  yield n,ma,s
def local(l,s,m,k):
 v=s.mundo(m,k);v[:,::2]=l.inv(v[:,::2]);v[:,1]-=l.y
 return v
@lru_cache(None)
def entorno(l):
 superficies=[];macizos=[];visibles=[]
 for n,m,s in herencia(l):
  for k,o in [('W',superficies),('G',macizos),('V',visibles)]:
   if k not in s.v:continue
   v=local(l,s,m,k);t=v[s.f[k]]
   if k=='G':
    # Zócalo de puertas, cubierta y plantas altas quedan fuera del plano de implantación.
    low=t[:,:,1].min(1);top=t[:,:,1].max(1)
    t=t[(top>.123)&(low<2.8)]
   if k=='W':t=t[(t[:,:,1].min(1)>-.46)&(t[:,:,1].max(1)<.45)]
   if k=='V':t=t[(t[:,:,1].max(1)>.179)&(t[:,:,1].min(1)<2.78)]
   if len(t):o.append(t)
 return tuple(np.vstack(o)if o else np.empty((0,3,3)) for o in [superficies,macizos,visibles])
def luz(l,q,vis=False):
 pol=sh.box(*q)if type(q)in (tuple,list)else q
 tr=entorno(l)[2 if vis else 1]
 if not len(tr):return 999.
 return float(sh.distance(sh.convex_hull(sh.multipoints(tr[:,:,::2])),pol).min())
def piso(l,pts,detalle=False):
 # Altura de cada cara de Roadway en su posición baricéntrica.
 pts=np.array(pts).reshape(-1,2);h=nd(l,pts);y=h.copy()
 tris=entorno(l)[0]
 if len(tris):
  a,b=pts.min(0),pts.max(0)
  t=tris[:,:,::2]
  tri=tris[((t.max(1)>=a)&(t.min(1)<=b)).all(1)]
  for f in tri:
   o=f[0,::2];mx=f[1:,::2]-o
   if abs(np.linalg.det(mx))<1e-10:continue
   uv=(pts-o)@np.linalg.inv(mx)
   hit=(uv.min(1)>=-1.e-6)&(uv.sum(1)<=1.000001)
   z=f[0,1]+uv[hit]@(f[1:,1]-f[0,1])
   y[hit]=np.maximum(y[hit],z)
 return (y,h)if detalle else y
def bloque(r):
 return sh.Polygon(np.asarray(r))
def marco(x,z,g,limits):
 a,b,c,d=limits
 return np.array([[a,b],[a,d],[c,d],[c,b]])@giro(g)+[x,z]
if __name__=='__main__':
 for l in SEIS:
  w,geo,vis=entorno(l)
  print(l.n,len(w),len(geo),len(vis),flush=True)
  for n,m,s in herencia(l):print(Path(n).stem, list(s.v),end=' ')
  print()
  for x,z,g in {Q:[(-34.21,-18.04,-56)],G:[(4.85,1.63,-90)],M:[(-5.,9.,180),(-12.99,-8.92,0.)],D:[(-14.,-16.05,-24.),(-12.96,-18.15,-29.),(4.75,-20.4,49.)],B:[(0,0,0)],U:[(8.43,-11.89,90),(3.36,-11.5,-90),(-2.7,-11.45,-90),(-10.22,-11.53,90)]}[l]:
   k=next(iter(read(pieza(SEIS.index(l)+1))['formas'].values()))
   t=np.asarray(k['cajas']['V'])
   q=marco(x,z,g,t[:,::2].ravel());pol=bloque(q)
   a,b=piso(l,q,True)
   print(x,z,g,'sep',np.round([luz(l,pol),luz(l,pol,True)],3),'pisada',a.round(3),'terreno',b.round(3),flush=True)
