"""Esquinas, paseos y solares. Giro horario visto desde arriba, +Z es norte."""
from area_z import *
from scipy.interpolate import CubicSpline
from shapely.ops import nearest_points,substring
TIPOS={'G':('GA01','Casa de servicios del parque'), 'L':('LU01','Mercado cubierto de Luga'), 'N':('NO01','Lonja de los canteros')}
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
 return [sh.LineString(d['acceso'])for d in previas(k)]
def obstaculos(s,ed=True):
 b=[]
 for i,(tag,g)in s.fijos.items():
  n=N[s.row(i)['model']]
  w={'ribera':4.8,'calzada':1.68,'ferro':7.,'fijo':2.35}[tag] if ed else {'ribera':2.4,'calzada':.36,'ferro':5.3,'fijo':.48}[tag]
  if 'blt_vida'in n or '/hitos20/'in n:w=max(w,4. if ed else 1.65)
  if 'bridge'in n:w=10.
  b.append(g.buffer(w,quad_segs=5))
 for tipo,g in s.vias:b.append(g.buffer(RETIRO[tipo]+(1.48 if ed else .16),quad_segs=5))
 b.extend(g.buffer(2.4 if ed else 1.16)for g in previos(s.k))
 b.extend(celdas(s))
 return b
class Reserva:
 def __init__(self,k,x,z,a,w,l,libre=1.3,frente=0,trasera=0):
  self.k=k;self.ref,self.titulo=TIPOS[k]
  self.p=O[k]+[x,z];self.a=a;self.w=w;self.l=l;self.b=libre
  self.r=giro(a);self.fr=-self.r[1]
  self.g=rect(self.p,a,w,l);self.guarda=rect(self.p,a,w+libre*2,l+libre*2)
  self.accesos=[np.stack([self.rel(x,j*(l*.5+q))for q in (0.,libre+4.4)])for x,j in [(frente,-1),(trasera,1)]]
  self.giros=[sh.LineString(t).buffer(2.42 if m and k=='L'else 1.67)for m,t in enumerate(self.accesos)]
  self.y=elev(self.p+malla(w,l,.32)@self.r)
  self.cota=math.ceil((self.y.max()+.035)*100)/100
 def rel(self,x,z):return self.p+np.array([x,z])@self.r
 def ficha(self):
  return dict(k=self.k,ref=self.ref,nombre=self.titulo,p=self.p,cota=self.cota,ancho=self.w,fondo=self.l,giro=self.a,
   retiro=self.b,frente=self.fr,solar=sh.get_coordinates(self.guarda)[:-1],huella=sh.get_coordinates(self.g)[:-1],
   min=float(self.y.min()),max=float(self.y.max()),accesos=[np.column_stack([p[:,0],elev(p),p[:,1]])for p in self.accesos])
def estima():
 s=Solar('G')
 # Los retiros incluyen un metro adicional en las vías para el edificio. El buffer de solar ya lo aporta.
 b=sh.STRtree([g.buffer(RETIRO[t]+.13)for t,g in s.vias])
 res=[]
 for a in range(-19,12,2):
  for z in range(35,51):
   for x in np.arange(-12.,-4.,.5):
    gg=rect(s.p+[x,z],a,22.4,14.4)
    if len(b.query(gg,predicate='intersects')):continue
    pt=s.p+[x,z]+malla(20,12,1)@giro(a);y=elev(pt)
    y0=elev(s.p+[x,z]+np.array([[0,-6],[0,6]])@giro(a))
    res.append([np.ptp(y)*100.+.36*(z-35)+.12*abs(a+14)+.13*abs(x+9),x,z,a,y.min(),y.max(),y0[0],y0[1]])
 print('GA01',np.round(np.array(sorted(res)[:6]),3))
if __name__=='__main__':estima()
