"""Paso de las puertas al espacio público con los edificios futuros ya cerrados."""
from parcelas_z import *
import heapq
def dotline(s,r):
 return sh.LineString([s,r])
def limpio(g,test):return not test.query(g,predicate='intersects').size
def escalon(g):
 p=tomar(g,.29);d=norm(np.diff(p,axis=0));return float(np.max(np.abs(np.diff(elev(p)))/np.maximum(.001,d)))
def recortar(p):
 a=np.asarray(p);return a[np.r_[True,norm(np.diff(a,axis=0))>.01]]
def gira(p):
 # Cortar cada vértice para que el sendero rodee el jardín en lugar de doblar en seco.
 q=recortar(p)
 for i in range(3 if len(q)>2 else 0):
  a,b=q[:-1],q[1:];v=b-a
  v=v*np.minimum(.22,1.08/np.maximum(.01,norm(v)))[:,None]
  q=np.concatenate([q[:1],np.stack([a+v,b-v],axis=1).reshape(-1,2),q[-1:]])
 return recortar(q)
class Red:
 def __init__(self,c,li):
  self.c=c;self.li=li
  obj=[casco(d)for d in li]+[c.solar]
  obj.extend([g for j,(t,g)in c.s.fijos.items()if g.distance(sh.Point(c.o))<208 and t!='calzada'])
  obj.extend([g for g in celdas(c.s)if g.distance(sh.Point(c.o))<202])
  calles=[g for _,w,g in c.ejes]+[g for t,g in c.s.vias if t in ('caminos','pistas')and g.distance(sh.Point(c.o))<125]
  self.avenidas=calles
  self.test=sh.STRtree([g.buffer(.85,quad_segs=5)for g in obj])
  self.acera=sh.STRtree([g.buffer(.67,quad_segs=5)for g in obj])
  self.cantos=np.vstack([sh.get_coordinates(g.buffer(1.48,quad_segs=2).simplify(.34))[:-1]for g in obj if g.geom_type=='Polygon'and g.area>2.2])
  self.cantos=np.array([p for p in self.cantos if limpio(sh.Point(p),self.test)])
  self.ind=cKDTree(self.cantos)
  self.sombra=sh.union_all([g for g in c.plazas]+[g.buffer(w)for _,w,g in c.ejes])
 def opciones(self,x):
  lista=[]
  for i,g in enumerate(self.avenidas):
   v=g.project(sh.Point(x));e=v and v/g.length
   for u in (0,-3.3,3.3,-7.,7.):
    if v+u<0 or v+u>g.length:continue
    dest=np.array(g.interpolate(v+u).coords[0])
    if norm(dest-x)>48:continue
    lista.append((norm(dest-x)+.03*abs(u),i,dest))
  return sorted(lista,key=lambda q:q[0])
 def ruta(self,a,b):
  vec=un(b-a);pt=a+vec*.25
  x=a+vec*2.
  if not limpio(sh.Point(x),self.test):x=a+vec*1.68
  pts=[x]+list(self.cantos[self.ind.query_ball_point(x,36.)])
  seen=set();cost={0:0.};queue=[(0.,0,[x])];best=None
  arr=np.array(pts)
  while queue:
   d,j,prev=heapq.heappop(queue)
   if j in seen:continue
   if best is not None and d>best[0]:break
   seen.add(j);pos=arr[j]
   options=self.opciones(pos)
   for dl,i,y in options:
    if best is not None and d+dl>best[0]:break
    if dl<.012:continue
    li=dotline(pos,y)
    if not limpio(li,self.test):continue
    guion=np.vstack([pt,*prev,y]);real=gira(guion)
    if not limpio(sh.LineString(real[1:]).difference(sh.Point(a).buffer(1.53)),self.acera):real=recortar(guion)
    if len(real)<2:continue
    g=sh.LineString(real);grade=escalon(g)
    if grade>.21:continue
    score=d+dl+4.*grade+(.82 if i>=len(self.c.ejes)else 0)
    if best is None or score<best[0]:best=score,i,real,grade
    if len(prev)==1 and score<8:return best
   if best is not None and len(prev)==1 and best[0]<10:return best
   dist=norm(pos-arr)
   for h in np.flatnonzero((dist<17.)&(dist>.3)):
    if h in seen:continue
    dd=d+dist[h]+.46
    if dd>cost.get(h,58.)or (best is not None and dd>=best[0]):continue
    if not limpio(dotline(pos,arr[h]),self.test):continue
    cost[h]=dd;heapq.heappush(queue,(dd,int(h),prev+[arr[h]]))
  return best
 def casas(self):
  for d in self.li:
   vias=[]
   for j,(a,b)in enumerate(np.array(d['salidas'])):
    t=self.ruta(a,b)
    if t is None:print('SIN SALIDA',d['ref'],j);continue
    score,i,p,grade=t
    g=sh.LineString(p)
    vias.append(dict(orden=j,dist=round(g.length,3),via=int(i),grad=grade,p=np.round(p,4)))
   assert vias,d['ref']
   vias.sort(key=lambda t:(t['dist']-1.6*(t['orden']==0),t['orden']))
   d['accesos']=vias
   if vias[0]['dist']>14:print(d['ref'],'portal',vias[0]['dist'])
  return self.li
def asegurar(source,dest,ks):
 for k in ks:
  c=Ciudad(k);li=read(T/source/(k+'.json'));u=Red(c,li);r=u.casas()
  print(k,len(li),'portales',sum(len(d['salidas'])for d in li),'salidas',sum(len(d['accesos'])for d in r),
   'largo',max(d['accesos'][0]['dist']for d in r),'pendiente',round(max(d['accesos'][0]['grad']for d in r),3),flush=True)
  save(T/dest/(k+'.json'),r)
if __name__=='__main__':asegurar(*sys.argv[1:3],sys.argv[3]if len(sys.argv)>3 else K)
