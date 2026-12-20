from nativo import *
from copy import deepcopy
def contorno(db,h):
 x,z,r=2041,5273,53
 w=river(db,'P',h,(x,z,r+14))
 geom=components(w)[0]
 ring=geom.exterior
 def calc(step):
  # Normalize the first sample to the leftmost point of the northernmost edge.
  u=np.array(ring.coords)
  shift=ring.project(sh.Point(u[np.lexsort((u[:,0],-u[:,1]))[0]]))
  t=np.arange(0.,ring.length,step)+shift
  p0,p,p1=[sh.get_coordinates(sh.line_interpolate_point(ring,(t+a)%ring.length))for a in [-6,0,6]]
  ok=np.abs(p-[x,z]).max(axis=1)<=r
  def uni(q):return q/np.maximum(np.linalg.norm(q,axis=1)[:,None],1e-8)
  angle=np.degrees(np.arccos(np.clip(np.einsum('ij,ij->i',uni(p-p0),uni(p1-p)),-1.,1.)))[ok]
  return dict(n=len(angle),giros=int(sum(angle>60)),media=round(float(angle.mean()),3),p90=round(float(np.percentile(angle,90)),3),sobre60=round(100*float((angle>60).mean()),3))
 return dict(medio_metro=calc(.5),densificado=calc(.05),bolsas_m2=[round(p.area,3)for p in components(w)[1:] if p.intersects(sh.box(x-r,z-r,x+r,z+r))],area_principal_m2=round(geom.intersection(sh.box(x-r,z-r,x+r,z+r)).area,3))
def check(k,db,i,g):
 x,z,r=win[k]
 lock=blocked(win[k])
 box=sh.box(x-r+4,z-r+4,x+r-4,z+r-4)
 t=db.local('laminas',x,z,r);b=db.local('lechos',x,z,r)
 u=dbs[i].local('laminas',x,z,r);b0=dbs[i].local('lechos',x,z,r)
 w=wet(t,g,b,win[k]);old=wet(u,grid,b0,win[k])
 # No new wet land at the frozen boundary and no loss after rounding by ODOL.
 protected=w.symmetric_difference(old).intersection(lock)
 added=w.difference(old.buffer(.00015)).intersection(lock)
 lost=old.difference(w.buffer(.00015)).intersection(lock)
 rr=near(wood,x,z,r)[:,::2]
 h0=suelo(grid,*rr.T);h=suelo(g,*rr.T)
 y=heights(t,rr);y0=heights(u,rr)
 # Also detect roots under a newly added sheet, even if soil was not lowered.
 sunk=(y>h+.001)&(y0<=h0+.001)
 def exposed(t,b,g):
  edge=boundary(t).buffer(.00013).buffer(-.00013).boundary.intersection(box)
  q=samples(edge,.09)
  a=heights(t,q);foot=np.maximum(suelo(g,*q.T),heights(b,q))
  return q[(a>foot+.003)],a,foot,q
 # Check against baseline top at those coordinates. Ignore pre-existing submerged caps.
 q=exposed(t,b,g)[0]
 new_edge=0
 if len(q):
  prev=heights(u,q)-np.maximum(suelo(grid,*q.T),heights(b0,q))
  dep=heights(t,q)-np.maximum(suelo(g,*q.T),heights(b,q))
  new_edge=int(sum(dep>np.maximum(.003,prev+.003)))
  if new_edge:print('edge',k,i,new_edge,q[dep>np.maximum(.003,prev+.003)][::25][:4])
 toe=0
 if len(b):
  q=samples(boundary(b).boundary.intersection(box),.065)
  buried=suelo(grid,*q.T)-heights(b0,q);now=suelo(g,*q.T)-heights(b,q)
  toe=int(sum((buried>-.001)&(now<-.002)))
 print('  ',k,i,'fijo',round(protected.area,8),'fuera',round(added.area+lost.area,8),'raices',sum(sunk),'pie',toe,'fin',new_edge)
 record=dict(diferencia_bruta_m2=protected.area,adicion_m2=added.area,perdida_m2=lost.area,raices=len(rr),inmersiones=int(sum(sunk)),descalces=toe,bordes_nuevos=new_edge)
 return old,w,record
def select(w,ends):
 parts=components(w);idx=[max(range(len(parts)),key=lambda i:parts[i].intersection(p).area)for p in ends]
 return parts,idx
def run(g):
 new=[Colada(i) for i in [0,1]]
 details=deepcopy(refm['uniones']);controls={}
 for k in ['P','VR','LE','SU','Z1','SA']:
  ob={}
  bundle=[check(k,d,i,g)for i,d in enumerate(new)]
  ob['capas']=[r for a,b,r in bundle]
  if k in casos:
   ok=k in ['SA','LE','VR'];ends=sides(bundle[0][0],k)
   for sel,(old,w,record) in zip(['contacto','visible'],bundle):
    prev=sides(old,k);parts,idx=select(w,prev);a,b=[parts[i]for i in idx]
    body=dict(unida=idx[0]==idx[1],indices=idx,solape=[round(o.intersection(j).area,3) for o,j in zip(prev,[a,b])],distancias=[round(o.distance(j),6) for o,j in zip(prev,[a,b])],distancia_entre_partes=round(a.distance(b),4))
    details[k][sel]=body
    print(k,sel,body['unida'],round(a.distance(b),4))
    assert body['unida']==ok
   union=bundle[0][1].intersection(bundle[1][1])
   def passage(d):
    return any(all(p.intersection(end).area>.65 for end in ends)for p in components(union.buffer(-d) if d else union))
   ob['recorte_comun_m']={str(d):passage(d)for d in [0,.3,.5,.6,.7,.85,1.,1.25]}
   print('  compartida',ob['recorte_comun_m'])
   assert passage(0)==ok
  controls[k]=ob
  save(P/'comprobacion.json',controls)
 save(P/'uniones.json',details)
 stats=read(P/'zonas.json');aristas=dict(antes=contorno(dbs[1],grid),ahora=contorno(new[1],g))
 print('Pliussa',aristas);save(P/'aristas.json',aristas)
 changed=g!=grid
 inv={n:int(sum(fixed[n][changed]))for n in hard}
 static=[v for q in controls.values() for v in q['capas']]
 summary=dict(relieve_sha=hashlib.sha256(g.tobytes()).hexdigest(),zonas=stats,aristas=aristas,contacto=controls,protecciones=inv,nodos=int(changed.sum()),perfiles_base=116,cortes_base=19,reparados_antes=14,reparados=sum(t['contacto']['unida'] and t['visible']['unida'] for t in details.values()),revisados_ahora=5,margen_planimetrico_m=.00015)
 assert sum(inv.values())==0 and not ((pisos(g)>6*np.tan(np.deg2rad(35)))&(pisos(grid)<=6*np.tan(np.deg2rad(35)))).any()
 assert all(r['adicion_m2']+r['perdida_m2']<.00001 and not(r['inmersiones']+r['descalces']+r['bordes_nuevos'])for r in static)
 assert summary['reparados']==17
 save(P/'resumen.json',summary)
if __name__=='__main__':run(np.load(P/'alturas_finales.npy'))
