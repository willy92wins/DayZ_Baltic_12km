from reajuste import *
from contactos import desnivel
@lru_cache(None)
def triangulos(k):
 return np.array(list(indices_malla(geometria(k).lods[0])))
def cortar(p,dy,f,y,debajo=.26):
 # Recortar cada triángulo en altura. Evitar la sombra de las hojas altas al proyectar ramas bajas.
 v=(dy>=debajo)&(dy<=y)
 valores=dy[f]
 ff=f[(valores.max(1)>=debajo)&(valores.min(1)<=y)]
 if not len(ff):return sh.Point()
 bordes=[p[v]]
 for t in (debajo,y):
  local=ff[np.any((dy[ff]<t),axis=1)&np.any((dy[ff]>t),axis=1)]
  u=local.ravel()
  w=local[:,[1,2,0]].ravel()
  masked=(dy[u]-t)*(dy[w]-t)<0
  a,b=u[masked],w[masked]
  r=((t-dy[a])/(dy[b]-dy[a]))[:,None]
  bordes.append(p[a]+r*(p[b]-p[a]))
 return sh.convex_hull(sh.multipoints(np.vstack(bordes)))
def despeje(o,h,t,y=3.45):
 v,u,dy=desnivel(o,h,t)
 return cortar(xz(u),dy,triangulos(o.k),y)
def revision_plantas(li,h,reg,y=3.45):
 inc=[];hit=[];puertas=[]
 for loc in 'MBUP':
  via=list(bandas(loc));lot=[q for q in li if q.loc==loc and q.futuro][0]
  salida=[q for q in li if q.loc==loc and q.permanente and not q.futuro]
  for o in li:
   if o.loc!=loc or o.uso!='verde':continue
   t=reg[o.ref]
   geo=despeje(o,h,t,y)
   for n,l,r in via:
    a=geo.distance(l)
    if a<r-.03:inc.append((o.ref,n,o.k,round(a-r,2),round(a,2)))
   if not geo.disjoint(lot.huella):hit.append((o.ref,lot.ref))
   for q in salida:
    if norm(q.p-o.p)>28:continue
    for v in q.pasillos:
     if v.intersects(geo)and v.intersection(geo).area>.5:puertas.append((o.ref,q.ref,round(v.intersection(geo).area,1)))
 print('calzada',inc)
 print('lotes',hit)
 print('puertas',puertas)
 return inc,hit,puertas
if __name__=='__main__':revision_plantas(traer(),firme()[0],{t['ref']:t for t in read(D0/'implantar.json')})
