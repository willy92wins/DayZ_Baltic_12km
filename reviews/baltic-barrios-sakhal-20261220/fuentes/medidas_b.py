"""Medidas reutilizables de los modelos instalados. Las mallas de DayZ no se incorporan al paquete."""
from patio_b import *
def distancia(g):
 if not g.is_empty:return float(g.length)
 return 0.
def ficha(t):
 c=prototipo(t);c.o[:]=0;c.b=c.o[::2];c.h=lambda p:np.zeros(np.asarray(p).shape[:-1])
 r=np.array(ruta(t));pasos0=list(pasos(c,r))
 h=min(z['fijo']for z in pasos0);s=max(z['salto']for z in pasos0)
 pu=[p for p in c.doors if p.humana]
 assert sorted(p.i for p in pu)==sorted(c.moviles)==sorted(set(i for d in pasos0 for i in d['paso'])),t
 assert all(p.giro().distance(c.muebles)>.04 for p in pu),t
 ed=sh.convex_hull(sh.multipoints(np.vstack([c.f.v[z][:,::2] for z in ('V','G','W')]))).simplify(.015)
 su=c.planta
 soportes=c.f.v['G'];lf=soportes[soportes[:,1]<-.015]
 cruces=[]
 for a,b in zip(r,r[1:]):
  g=sh.LineString([a,b])
  if not g.length:continue
  p=np.linspace(a,b,math.ceil(g.length/.02)+1);en=sh.contains_xy(su,p[:,0],p[:,1])
  for i in np.flatnonzero(en[1:]!=en[:-1]):
   pt=p[i+int(en[i+1])];cruces.append([pt[0],pt[1],piso(c,pt).item()])
 # Cotas del piso principal y las dos caras de cada umbral. El punto exterior de cada escalera admite algo de tierra.
 ts=c.suelo
 um=[p for p in pu if p.area.distance(su.boundary)<.65]
 umbrales=np.array([p.area.centroid.coords[0]for p in um])
 piso0=ts[(ts[:,:,1].max(1)<c.nivel+.39)&(ts[:,:,1].min(1)>c.nivel-.2)]
 v=piso0.reshape(-1,3)
 piso1=np.array([*v,*piso0.mean(1)])
 data=dict(tipo=t,path=c.n,sha=c.f.sha,clase=c.d['clase'],centro=c.f.c,entrada=r[0],paso=r.tolist(),ofrece=FRENTE[t[1:]],area=np.array(ed.exterior.coords)[:-1],umbrales=umbrales,cota_puertas=[[x.i,x.pts[:,1].min()]for x in pu],peldaños=cruces,nivel=c.nivel,cotas=piso1,soporte=lf,planta=su.area,interior=pasos0,distancia=h,escalon=s,proxies=len(c.ref))
 print(t,'margen',round(h,3),'peldaño',round(s,3),'ext',np.round(cruces,2).tolist(),'nivel',round(c.nivel,3),'G',lf.shape[0],'min',np.round(c.f.aabb('G')[:,1],2),flush=True)
 return data
if __name__=='__main__':
 fichas=[ficha(t)for t in TIPOS]
 for d in fichas:
  assert d['distancia']>.40 and d['escalon']<.16,d['tipo']
 save(T/'datos/tipos.json',{x['tipo']:x for x in fichas})
