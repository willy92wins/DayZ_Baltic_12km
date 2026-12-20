"""Control temprano en coordenadas de fabricación. Separado de la relectura de binarios."""
from mobiliario import *
from replanteo_local import lamina
def resumen(m):
 k=m.k
 rig=defaultdict(list);piezas=defaultdict(list)
 print(k,'tris',m.info()['tris'],'volúmenes',len(m.solids),'sombras',len(m.shadows),flush=True)
 for g,t,p,fac in m.solids:
  rig[g].append(sh.MultiPoint(p[:,:2]).convex_hull)
 for g,t,p,u in m.faces:
  a=u[1]-u[0];b=u[2]-u[0]
  assert abs(a[0]*b[1]-b[0]*a[1])>1.e-11,(g,t,p,u)
  assert len(set(map(tuple,p.round(5))))==len(p)
  if g in m.sitios and t!='brotes':piezas[g].append(p)
 pl={g:sh.union_all(s)for g,s in rig.items()}
 exteriores={g:sh.MultiPoint(np.vstack(s)[:,:2]).convex_hull for g,s in piezas.items()}
 dist=[]
 for g,o in pl.items():
  safe=[]
  for t,r in rutas(k).items():
   rad=datos(k)['rutas'][t]['r']
   safe.append((o.distance(r)-rad,t))
  s,t=min(safe)
  d,t0=min((o.distance(z['paso']),t) for t,z in vecinos(k).items()if z['tipo']not in ('agua','calle'))
  vecino=min((o.distance(p),j)for j,p in pl.items()if j!=g)
  v=exteriores[g]
  cam=min((o.distance(sh.Point(q['p'])),u)for u,q in datos(k)['cam'].items())
  ref=min((v.distance(z['paso']),t) for t,z in vecinos(k).items()if z['tipo']not in ('agua','calle'))
  truck=min(convertir(k,patio()).distance(v),convertir(k,patio()).distance(o)) if k=='U02'else 99
  print(g,'paso',round(s,2),t,'vecino',round(d,2),t0,'envolvente',round(ref[0],2),ref[1],'otro',round(vecino[0],2),'cam',round(cam[0],2),cam[1],'giro',round(truck,2))
  dist.append(min(s,d,vecino[0],cam[0]-.32,truck-.39))
 print('Mínima holgura',min(dist))
 lamina(k,Z/'lugar'/(k+'b.png'),firme(k),list(enumerate(pl.values())))
if __name__=='__main__':
 for k in sys.argv[1:]:
  if k=='B01':from cultural import sala as montar
  elif k=='U01':from capitania import rada as montar
  elif k=='U02':from terminal import patio_carga as montar
  else:raise KeyError(k)
  m=Barrio(1,k)
  colocar_suelo(m);montar(m);resumen(m)
