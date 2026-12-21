"""Esquinas, paseos y solares. Giro horario visto desde arriba, +Z es norte."""
from area_n import *
from scipy.interpolate import CubicSpline
from shapely.ops import nearest_points,substring
from functools import lru_cache
from conservar_b import rutas
from lectura_n import unir
from barrios_n import VIAS,SOL,PLAZAS
from salidas_z import escalon,gira,limpio
from shapely.ops import linemerge
PUBLICAS=('pistas','caminos','carreteras','principales')
@lru_cache(1)
def antes():
 return [g for clase,ref,g in rutas()]+[sh.LineString(d['acceso'])for d in CARGA if 'tipo'in d]
def cerca(k,g):return g.distance(sh.Point(O[k]))<RADIO+5
@lru_cache(None)
def calles_previas(k):
 return [g for g in antes() if cerca(k,g)]
def norm(p):return np.linalg.norm(p,axis=-1)
def un(p):return np.asarray(p)/np.maximum(norm(p)[...,None],1.e-9)
def rect(p,a,w,l):
 return sh.Polygon(np.asarray(p)+np.array([[-1,-1],[1,-1],[1,1],[-1,1]])@np.diag([w*.5,l*.5])@giro(a))
def malla(w,l,step=1.):
 return np.stack(np.meshgrid(*[np.linspace(-v/2,v/2,1+math.ceil(v/step))for v in [w,l]]),-1).reshape(-1,2)
def tomar(g,ds=.55):
 return sh.get_coordinates(sh.line_interpolate_point(g,np.linspace(0,g.length,1+math.ceil(g.length/ds))))
def suave(p):
 p=np.asarray(p);d=np.r_[0,norm(np.diff(p,axis=0)).cumsum()]
 t=np.linspace(0,d[-1],1+math.ceil(d[-1]/.88))
 return sh.LineString(CubicSpline(d,p,bc_type='natural')(np.unique(np.r_[d,t])))
def previos(k):
 return calles_previas(k)
def raices(s,uso):
 for i in np.flatnonzero(calidad(s.xz)):
  x,y,z=s.rad[i]
  r={'edificio':max(x,y,z)+.48,'detalle':max(x,.79*y)+.44,'puerta':max(x,.83*y)+.62}[uso]
  yield sh.Point(s.xz[i]).buffer(r,quad_segs=8)
def obstaculos(s,ed=True):
 b=[]
 for i,(tag,g)in s.fijos.items():
  n=N[s.row(i)['model']]
  w={'ribera':4.8,'calzada':1.68,'ferro':7.,'fijo':2.35,'verde':1.4}[tag] if ed else {'ribera':2.4,'calzada':.36,'ferro':5.3,'fijo':.48,'verde':.65}[tag]
  if 'blt_vida'in n or '/hitos20/'in n:w=max(w,4. if ed else 1.65)
  if 'bridge'in n:w=10.
  b.append(g.buffer(w,quad_segs=5))
 for tipo,g in s.vias:b.append(g.buffer(RETIRO[tipo]+(1.48 if ed else .16),quad_segs=5))
 b.extend(g.buffer(2.4 if ed else 1.16)for g in previos(s.k))
 b.extend(celdas(s))
 if s.k in ('PE','PL','SL'):b.extend(raices(s,'edificio' if ed else 'detalle'))
 return b
class Reserva:
 def __init__(self,k,x,z,a,w,l,libre=1.3,frente=0,trasera=0):
  self.k=k;self.ref,self.titulo=SOL[k][:2]
  self.p=O[k]+[x,z];self.a=a;self.w=w;self.l=l;self.b=libre
  self.r=giro(a);self.fr=-self.r[1]
  self.g=rect(self.p,a,w,l);self.guarda=rect(self.p,a,w+libre*2,l+libre*2)
  self.accesos=[np.stack([self.rel(x,j*(l*.5+q))for q in (0.,libre+4.4)])for x,j in [(frente,-1),(trasera,1)]]
  self.giros=[sh.LineString(t).buffer(1.8)for m,t in enumerate(self.accesos)]
  self.y=elev(self.p+malla(w,l,.32)@self.r)
  self.cota=math.ceil((self.y.max()+.035)*100)/100
 def rel(self,x,z):return self.p+np.array([x,z])@self.r
 def ficha(self):
  return dict(k=self.k,ref=self.ref,nombre=self.titulo,p=self.p,cota=self.cota,ancho=self.w,fondo=self.l,giro=self.a,
   retiro=self.b,frente=self.fr,solar=sh.get_coordinates(self.guarda)[:-1],huella=sh.get_coordinates(self.g)[:-1],
   min=float(self.y.min()),max=float(self.y.max()),accesos=[np.column_stack([p[:,0],elev(p),p[:,1]])for p in self.accesos])
def encargo(k):
 if k in SOL:return Reserva(k,*SOL[k][2:])
def unido(graf,ini,ancho=.18):
 r=sh.STRtree(graf);cola=list(ini);usados=set(ini)
 while cola:
  h=cola.pop()
  for j in r.query(graf[h],predicate='dwithin',distance=ancho):
   if j not in usados:usados.add(j);cola.append(j)
 return usados
def fuera(s):return [g for t,g in s.vias if t in PUBLICAS or (s.k=='P01' and t=='playa')]
def extremos(s,ff):return [j for j,g in enumerate(ff)if (s.k=='P01' and g.length>39) or norm(sh.get_coordinates(g)-s.p).max()>RADIO-12]
class Ciudad:
 def __init__(self,k):
  self.k=k;s=self.s=Solar(k);self.o=s.p
  self.r=r=encargo(k)
  self.solar=r.guarda if r else sh.Polygon()
  self.ejes=[]
  # El enlace pertenece al camino medido o a un tramo ya trazado. Se conserva la tangencia del último control.
  for tag,w,ini,fin,pp in VIAS.get(k,[]):
   p=np.asarray(pp,float)+s.p
   for i,cl in ((0,ini),(-1,fin)):
    if cl:
     a=sh.Point(p[i]);v=min(([g for t,g in s.vias if t==cl]if cl in PUBLICAS else[g for nombre,w0,g in self.ejes if nombre==cl]),key=a.distance)
     assert v.distance(a)<14,(k,tag,i,v.distance(a))
     p[i]=v.interpolate(v.project(a)).coords[0]
   self.ejes.append((tag,w,suave(p)))
  self.plazas=[sh.Polygon(s.p+pp).buffer(-1.3).buffer(1.3)for pp in PLAZAS.get(k,[])]
  self.bocas=[]
  self.caminos=fuera(s)
  self.graf=self.caminos+[g for t,w,g in self.ejes]
  self.con=unido(self.graf,extremos(s,self.caminos),1.05)
  self.validas=[g for j,g in enumerate(self.graf) if j in self.con]
  if r:
   for j,(a,b)in enumerate(r.accesos):
    opt=[];p=sh.Point(b)
    for v in self.validas:
     proj=v.project(p)
     for dif in (0,-2.,2.,-4.,4.,8.,-8.,12.,-12.,18.,-18.,24.,-24.):
      q=proj+dif
      if not 0<=q<=v.length:continue
      c=np.array(v.interpolate(q).coords[0])
      if norm(b-c)>35. or np.dot(c-b,un(b-a))<-1.8:continue
      pts=gira([a,b,c]) if norm(c-b)>.05 else [a,c]
      g=sh.LineString(pts);w=1.38 if j==0 else 1.24
      if g.buffer(w).intersection(r.guarda).area>2*w*(w+r.b)+.15:continue
      if any(g.distance(z)<w+.48 for t,z in s.fijos.values()if t!='calzada'):continue
      if any(g.distance(z)<w+RETIRO[t]for t,z in s.vias if t=='tren'):continue
      opt.append((g.length+norm(b-c)-float(np.dot(c-b,un(b-a)))*.32+18*escalon(g),w,g))
    if opt:self.bocas.append(min(opt,key=lambda q:q[0])[1:])
  self.franjas=[g.buffer(w,quad_segs=5)for t,w,g in self.ejes]+[g.buffer(w)for w,g in self.bocas]
 def critica(self):
  s=self.s;k=self.k;msg=[]
  for t,w,g in self.ejes:
   if not g.is_simple:msg.append((t,'vuelta'))
   if escalon(g)>.115:msg.append((t,'pendiente',round(escalon(g),3)))
   if self.r and g.distance(self.solar)<w+.28:msg.append((t,'solar',round(g.distance(self.solar)-w,2)))
   if g not in self.validas:msg.append((t,'sin enlace'))
  if self.r:
   if len(self.bocas)!=2:msg.append(('bocas',len(self.bocas)))
   if np.ptp(self.r.y)>.58:msg.append(('desnivel',round(np.ptp(self.r.y),3)))
   if sh.STRtree(obstaculos(s)).query(self.solar,predicate='intersects').size:msg.append('solar ocupado')
   if any(self.solar.intersects(g)for g in self.plazas):msg.append('plaza sobre solar')
  celd=sh.STRtree(list(celdas(s)))
  for nom,z in [*[(tag,g.buffer(w))for tag,w,g in self.ejes],*[('entrada',g.buffer(w))for w,g in self.bocas],*[('plaza',g)for g in self.plazas]]:
   if celd.query(z,predicate='intersects').size:msg.append((nom,'protegida'))
   for j,(tipo,geom)in s.fijos.items():
    if tipo=='calzada':continue
    q=geom.distance(z)
    if q<(.53 if tipo not in ('ferro','ribera') else 2.5):
     m=N[s.row(j)['model']].split('/')[-1]
     msg.append((nom,m,round(q,2),np.rint(np.array(geom.centroid.coords[0])-s.p).astype(int).tolist()))
   for t,g in s.vias:
    if t=='tren' and z.distance(g)<RETIRO[t]:msg.append((nom,'tren',round(z.distance(g),2)))
  return msg
GRUPO=[3,4,2,4,4,4,3,2,4,4,4,2]
def zona(i):
 j=int(i)-1
 return list(K)[sum(GRUPO[:j]):sum(GRUPO[:j+1])]
def bloques(aa):
 return [k for n in aa for k in (zona(n) if str(n).isdigit() else (n,))] if aa else list(K)
if __name__=='__main__':
 for a in sys.argv[1:]:
  def cada(k):
   c=Ciudad(k);print(k,c.critica(),np.round(np.ptp(c.r.y),3)if c.r else '',flush=True)
   return dict(c=c)
  unir(bloques([a]),'ejes'+a,obj=cada)
