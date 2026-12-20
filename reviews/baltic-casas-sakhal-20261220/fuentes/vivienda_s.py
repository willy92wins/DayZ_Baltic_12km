"""Cortes geométricos de los ODOL de juego, el contenido de cada casa y el patio real."""
from casas_s import *
D=read(E/'partida.json')
H=np.load(T16/'datos/alturas.npy')
assert code(H.tobytes())==D['alturas']==A['alturas']
N=read(T/'datos/nombres.json')
assert ens.inventario(N)==A['inventario']
def crudo(n):
 b=(DZ/n).read_bytes()if n.startswith('dz/')else contenido(*fuente(n))
 return fm.od.ODOL.from_bytes(b,strict=True)
def capa(z,y):
 ll=[(i,u)for i,u in enumerate(z.lods)if abs(u.resolution/y-1)<.00001]
 assert len(ll)<=1
 return ll[0]if ll else (None,None)
def recorte(pts,lo,hi):
 if len(pts)<2 or np.max(pts[:,1])<lo or np.min(pts[:,1])>hi:return sh.Polygon()
 y=pts[:,1];p=pts[:,::2]
 q=[p[(y>=lo)&(y<=hi)]]
 for c in [lo,hi]:
  a,b=np.nonzero((y[:,None]<c)&(y[None,:]>c))
  if len(a):q.append(p[a]+(p[b]-p[a])*((c-y[a])/(y[b]-y[a]))[:,None])
 return sh.convex_hull(sh.multipoints(np.vstack(q)))
def unir(l):
 return sh.union_all([g for g in l if not g.is_empty],grid_size=.0005)
def piezas(l):
 return [s for s in l.named_selections if s.name.startswith('component') and s.selected_vertices]
def grupos(l,vertices):
 comp=piezas(l)
 if comp:
  for s in comp:yield s.name,vertices[s.selected_vertices]
 else:
  for i,t in enumerate(l.faces):yield 'cara'+str(i),vertices[t.vertex_indices]
def proy(l,v,lo,hi):return unir([recorte(p,lo,hi)for k,p in grupos(l,v)])
def tran(obj):
 t=obj.transformation
 return np.array([fm.xyz(v)for v in t.orientation.columns]),np.array(fm.xyz(t.position))
def formula(x):
 n=x.model.lower().replace(chr(92),'/').lstrip('/')
 if not n.endswith('.p3d'):n+='.p3d'
 assert n.startswith('dz/') and '..'not in n
 return n
def giro_y(a):
 return np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]])
class Puerta:
 def __init__(self,f,z,indice,n):
  l=z.lods[indice];anim=z.animations;a=anim.classes[n]
  assert a.anim_type==0 and abs(a.angle0)<1e-4 and abs(abs(a.angle1)-np.pi*.5)<.004
  self.i=n+1;self.nombre=a.anim_source
  self.ang=a.angle1
  assert self.nombre.lower()=='doors'+str(self.i)
  self.ns,=[s for s in l.named_selections if s.name==self.nombre]
  self.pts=f.v['G'][self.ns.selected_vertices]
  self.area=recorte(self.pts,-5,4)
  eje,direccion=anim.axis_data[indice][n]
  self.p=f.c+fm.xyz(eje)
  assert np.linalg.norm(np.array(fm.xyz(direccion))-[0,1,0])<.003
  self.pivote=self.p[::2]
  ii,mem=capa(z,1e15)
  xyz=np.array(list(map(fm.xyz,mem.vertices)))+f.c
  def sel(end):
   s,=[s for s in mem.named_selections if s.name==self.nombre+end]
   return xyz[s.selected_vertices]
  self.accion,=sel('_action')
  axis=sel('_axis')
  assert np.linalg.norm(axis[:,::2]-self.pivote,axis=1).max()<.004
  self.luz=float(np.ptp(self.pts[:,1]))
  self.humana=self.luz>1.75
 def en(self,k):
  return sh.transform(self.area,lambda p:(p-self.pivote)@giro_y(k*self.ang)+self.pivote)
 def giro(self):
  pasos=[self.en(k)for k in np.linspace(0,1,46)]
  return unir([a.union(b).convex_hull for a,b in zip(pasos,pasos[1:])])
class Casa:
 def __init__(self,uid,version='path',w=None):
  self.uid=uid;self.d=d=next(i for i in D['casas']if i['id']==uid)
  self.n=d[version];self.f=f=forma(self.n)
  assert f.sha==d['sha'if version=='path'else'anterior']
  self.m=d['matrix']
  self.o,self.r=marco(self.m,f);self.b=self.o[::2];self.rot=self.r[::2,::2]
  self.z=z=crudo(self.n)
  i,l=capa(z,1e13);self.geo=l
  self.doors=[Puerta(f,z,i,n)for n in range(len(z.animations.classes))]
  self.lo=.196;self.hi=1.89
  self.solid={};self.moviles=[]
  for s in piezas(l):
   pts=f.v['G'][s.selected_vertices];v=set(s.selected_vertices)
   p=next((x for x in self.doors if v==set(x.ns.selected_vertices)),None)
   if p is not None and p.humana:self.moviles.append(p.i);continue
   g=recorte(pts,self.lo,self.hi)
   if not g.is_empty:self.solid[s.name]=g
  self.muros=unir(self.solid.values())
  self.suelo=f.v['W'][f.f['W']]
  ts=self.suelo[self.suelo[:,:,1].max(axis=1)<.43]
  self.planta=unir(sh.polygons(ts[:,:,[0,2]]))
  self.proxies={};self.vacios=[];self.ref={}
  for k,o in enumerate(l.proxies):
   n=formula(o);pr=forma(n);tf,pos=tran(o)
   pos+=f.c;self.ref[k]=(n,pr,tf,pos)
   if 'G'not in pr.v:self.vacios.append(Path(n).stem);continue
   _,nivel=capa(crudo(n),1e13)
   self.proxies[str(k)+' '+Path(n).stem]=proy(nivel,pr.v['G']@tf+pos,self.lo,self.hi)
  self.muebles=unir(self.proxies.values())
  self.abiertas=unir([p.en(1)for p in self.doors if p.humana])
  self.cerradas=unir([p.area for p in self.doors if p.humana])
  self.vecinos={};self.plantas={};self.objetos={}
  if w is None:
   a=T/f'datos/{uid}.npy';assert sha(a)==d['vecinos']
   self.filas=np.load(a);self.nombres=N
  else:
   self.nombres=w.n
   j,=np.flatnonzero(w.obj['ids']==uid);row=w.obj[j]
   assert np.array_equal(self.m,row['matrix'])and self.nombres[row['model']]==self.n
   self.filas=w.obj[(w.obj['matrix'][:,9]-self.o[0])**2+(w.obj['matrix'][:,11]-self.o[2])**2<94**2]
 def local(self,p):return (np.array(p)-self.b)@self.rot.T
 def world(self,p):return np.array(p)@self.rot+self.b
 def h(self,p):return cot(self.world(p),H)-self.o[1]
 def a3(self,p):return np.asarray(p)@self.r+self.o
 def l3(self,p):return (np.asarray(p)-self.o)@self.r.T
 def patio(self,radio=27):
  for row in self.filas:
   k=int(row['model']);uid=int(row['ids']);m=row['matrix']
   if uid==self.uid:continue
   n=self.nombres[k];pos=self.local(m[9::2])
   if np.linalg.norm(pos)>radio+(4 if k in ca.GR else 13):continue
   if k in ca.GR:
    gr=ca.GR[k];b=self.local(ca.raiz(row)[::2]);r=gr['radio']*float(np.linalg.norm(m[:3]))
    self.plantas[uid]=(b,r,n);continue
   pr=forma(n);self.objetos[uid]=(n,pr,m)
   if 'G'not in pr.v:continue
   v=self.l3(pr.mundo(m,'G'))
   v[:,1]-=self.h(v[:,::2])
   mask=pr.f['G'];ts=v[mask]
   self.vecinos[uid]=unir([recorte(x,.162,1.851) for x in ts if x[:,1].min()<1.851 and x[:,1].max()>.162])
  return self
def estudio(c):
 print(c.d['clase'],'moviles',c.moviles,'no G',c.vacios,'componentes',len(piezas(c.geo)))
 print('patio',len(c.vecinos),len(c.plantas))
 for p in c.doors:
  a=p.giro()
  print(p.i,'giro',np.round(a.bounds,2),'solape muros abierto',round(p.en(1).intersection(c.muros).area,4),'giro con muebles',[(k,round(v.intersection(a).area,4))for k,v in c.proxies.items()if v.intersection(a).area>.002])
 print('intersectan',[(i,Path(c.objetos[i][0]).stem)for i,g in c.vecinos.items() if not g.is_empty and g.intersects(c.muros)])
 print('arbol',sorted((round(c.muros.distance(sh.Point(a))-r,3),i)for i,(a,r,n)in c.plantas.items())[:3])
if __name__=='__main__':
 for uid in OBJ:estudio(Casa(uid).patio())
