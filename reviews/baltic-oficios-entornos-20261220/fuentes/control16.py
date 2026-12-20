from andenes16 import *
def montar(i,j,func):
 m=cp.ext.Villa(j,'K01');m.l=lugar(i);func(m)
 return m
def limites(m):
 l=m.l;w=libre(l.i);geos={};choques={}
 for key,t,p,fac in m.solids:
  rel=p[:,2]-l.h(p[:,:2])
  if rel.max()<.073 or rel.min()>2.01:continue
  g=sh.convex_hull(sh.multipoints(p[:,:2]))
  geos[key]=geos.get(key,sh.Polygon()).union(g)
 for nombre,g in geos.items():
  for uid,(n,b,k,*_)in l.fijas.items():
   if uid in l.ids:k=cine()[2]if l.i==6 else sh.box(*b[0,::2],*b[1,::2])
   if g.distance(k)<.061:choques[nombre,uid]=round(g.intersection(k).area,3)
  for uid,pos,gr,esc in l.vegetacion():
   if g.distance(sh.Point(pos))<gr['radio']*esc:choques[nombre,uid]=round(g.distance(sh.Point(pos))-float(gr['radio']*esc),3)
  if g.intersects(w):choques[nombre,'paso']=round(g.intersection(w).area,3)
 return choques
def validar(i,func):
 trs=[]
 for j in range(1,5):
  m=montar(i,j,func)
  if j==1:print(i,func.__name__,len(m.solids),limites(m),flush=True)
  cp.ext.interiores_ocultos(m)
  if j>=3:cp.ext.reducir(m)
  trs.append(m.counts()['tris'])
  for g,t,p,uv in m.faces:
   a,b=uv[1]-uv[0],uv[2]-uv[0]
   assert abs(a[0]*b[1]-b[0]*a[1])>1.e-12,(g,t,p,uv)
   assert len(set(map(tuple,p.round(5))))==len(p)
 print('  ',trs,all(a>b for a,b in pairwise(trs)),flush=True)
if __name__=='__main__':
 for i,fun in enumerate([vruda,prensa,gdov,boyas],1):validar(i,fun)
