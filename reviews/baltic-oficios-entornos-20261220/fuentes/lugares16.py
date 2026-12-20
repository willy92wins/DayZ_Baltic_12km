"""Plano real de accesos. Las medidas se toman sobre triángulos del P3D empaquetado y la cuadrícula del WRP."""
from terreno16 import *
H=np.load(DAT/'alturas.npy')
assert code(H.tobytes())==A['alturas']
N=read(DAT/'nombres.json')
def poligonos(v,caras,tol=.01):
 if len(caras)==0:return sh.Polygon()
 pts=v[caras][:,:,[0,2]]
 r=sh.polygons(pts)
 sol=sh.union_all(r[sh.area(r)>1e-8],grid_size=.001)
 return sol.simplify(tol)
class Paraje:
 def __init__(self,i):
  self.i=i;d=self.d=M['oficios'][i-1];assert d['numero']==i
  self.ids=d['objetos'];self.xyz=np.array(d['centro']);self.o=self.xyz[::2];self.g=giro(d['rumbo'])
  self.area=np.load(DAT/f'area{i:02d}.npy',allow_pickle=False)
  self.key=f'E{i:02d}';ca.CENT[self.key]=self.o.tolist()
  self.arch=DAT/(self.key+'.json')
 def w(self,p):return np.asarray(p)@self.g+self.o
 def l(self,p):return (np.asarray(p)-self.o)@self.g.T
 def h(self,p):return cot(self.w(p),H)-self.xyz[1]
 def globales(self,g):return sh.transform(g,self.w)
 def locales(self,g):return sh.transform(g,self.l)
 def vegetacion(self):
  for row in self.area:
   k=row['model']
   if k not in ca.GR:continue
   name=N[k];gr=ca.GR[k];u=ca.raiz(row)
   a=self.l(u[::2]);esc=np.linalg.norm(row['matrix'][:3])
   yield int(row['ids']),a,gr,esc
 def estructura(self,row):
  n=N[row['model']];f=forma(n);mi=row['matrix']
  def vertices(t):
   p=f.mundo(mi,t);p[:,::2]=self.l(p[:,::2]);p[:,1]-=self.xyz[1];return p
  v=vertices('V')
  w=sh.Polygon();g=sh.Polygon();s=sh.Polygon()
  if 'W' in f.v:
   u=vertices('W')
   w=poligonos(u,f.f['W'][u[f.f['W'],1].min(1)<1.02])
  if 'G'in f.v:
   p=vertices('G');q=f.f['G'];b=p[q,1];y=self.h(p[q][:,:,[0,2]])
   g=poligonos(p,q[((b-y).max(1)>.215)&((b-y).min(1)<2.06)])
   s=poligonos(p,q[((b-y).max(1)>.04)&((b-y).min(1)<.215)])
  return n,v,g,w,s
 def calcular(self):
  if self.arch.exists():return
  t={k:self.locales(g)for k,g in ca.trozos(self.key,62).items()if not g.is_empty}
  if self.i<=6:
   import sembrar20 as sm
   l,x,z,a=sm.PLAN6[self.i-1]
   t.update({'acceso'+str(j):self.locales(sh.LineString(l.w(c))) for j,c in enumerate(sm.EJES6[self.i-1])})
  cuerpo=[]
  for row in self.area:
   if row['model']in ca.GR:continue
   n=N[row['model']]
   d=np.linalg.norm(row['matrix'][9::2]-self.o)
   if d>19 and (n.startswith('dz/')or d>51):continue
   if 'water'in n or '/agua'in n:continue
   try:n,v,g,w,s=self.estructura(row)
   except Exception as e:
    print('fallo',self.i,n,type(e).__name__,e,flush=True)
    raise
   if sh.box(*np.r_[v[:,::2].min(0),v[:,::2].max(0)]).distance(sh.Point(0,0))>18:continue
   cuerpo.append([int(row['ids']),n,np.stack([v.min(0),v.max(0)]).round(4),*[sh.to_wkb(b,hex=True)for b in (g,w,s)]])
  save(self.arch,dict(mapa=MP,indice=self.i,red={k:sh.to_wkb(g,hex=True)for k,g in t.items()},formas=cuerpo))
 def crecer(self):
  self.calcular()
  r=read(self.arch);assert r['mapa']==MP
  self.red={k:sh.from_wkb(v)for k,v in r['red'].items()}
  self.fijas={uid:(n,np.asarray(v),*[sh.from_wkb(b)for b in (g,w,s)])for uid,n,v,g,w,s in r['formas']}
  return self
@lru_cache(None)
def lugar(i):return Paraje(i).crecer()
if __name__=='__main__':
 for i in range(1,17):
  l=lugar(i)
  a=np.array([v[1]for k,v in l.fijas.items()if k in l.ids]);assert len(a)==len(l.ids)
  print(i,len(l.fijas),a[:,0,:].min(0).round(2),a[:,1,:].max(0).round(2),[f'{k} {g.distance(sh.Point(0,0)):.1f}'for k,g in l.red.items()if g.distance(sh.Point(0,0))<21],flush=True)
