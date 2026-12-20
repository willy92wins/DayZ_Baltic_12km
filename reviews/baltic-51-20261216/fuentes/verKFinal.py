from krR5 import *
def evalFinal(parts,verbose=True):
 c,L,p,q,y,r=trazado()
 def current(i):return parts[i]if i in parts else originalN(i)
 s=np.linspace(-.75,L+.64,561);n=cv(un(c(s,1)))
 samples=c(s)[:,None,:]+n[:,None,:]*np.linspace(-2.87,2.87,289)[None,:,None]
 T=alturas(samples[:,:,0],samples[:,:,1])
 d=scene(5877.15,1236.2,24.5,750,current,[*newIds,id_prev])
 rows={}
 for nombre,kw,kg,idx in [('vista','w','h',0),('contacto','u','j',2)]:
  wet=d[kw]>d[kg]+.008
  wc=ndi.label(wet)[1]
  tags=peaks(d,wet,[5877.35,1236.2],10.,1.08)[0][:3]
  slopes=np.hypot(*np.gradient(d[kg],d['step']))
  dist=ndi.distance_transform_edt(~wet)*d['step']
  close=(dist>0)&(dist<2.37)
  slope=np.percentile(slopes[close],[50,95,99,100])
  slip=np.unravel_index((slopes*close).argmax(),wet.shape)
  t,water=[np.vstack([current(i)[j]for i in [*newIds,id_prev,id_next]])for j in [idx,idx+1]]
  g=np.maximum(calc(t,samples),T)
  dep=calc(water,samples)-g;wid=(dep>.008).sum(1)*5.74/288.
  center=dep[:,144]
  salto=abs(np.diff(g[:,144]))
  total=sh.union_all([sh.union_all(sh.polygons(current(i)[idx+1][:,:,::2]))for i in [*newIds,id_prev,id_next]])
  bruto=sh.union_all(sh.polygons(water[:,:,::2]))
  delta=total.symmetric_difference(bruto).area
  assert total.is_valid and not total.interiors and total.geom_type=='Polygon' and delta<1e-10
  print(nombre,'diferencia por agregación',delta,'interiores planos',len(bruto.interiors))
  pts=sh.get_coordinates(sh.segmentize(total.boundary,.035))
  u,v=station(c,L,pts)
  pts=pts[(u>-.27)&(u<L+.18)]
  h=np.maximum(calc(t,pts),alturas(*pts.T));drop=calc(water,pts)-h
  row=dict(ancho_m=np.percentile(wid,[0,50,100]).tolist(),prof_min_m=float(center.min())if center.min()>-3 else None,cambio_eje_m=float(salto.max()),segmentos=int(wc),picos=tags,talud=slope.tolist(),max_expuesto_m=float(drop.max()),puntos=len(pts))
  row.update(diferencia_union_m2=delta,interiores_agregados=len(total.interiors))
  rows[nombre]=row
  if verbose:
   print(nombre,'grupo',wc,'picos',tags[:2],'pend',slope.round(3),np.round([d[k][slip]for k in ('x','z')],2))
   print('ancho',np.round(row['ancho_m'],2),'prof',round(center.min(),3),s[center.argmin()].round(2),'salto',round(row['cambio_eje_m'],3),round(s[salto.argmax()],2),'borde',len(pts),round(row['max_expuesto_m'],4),pts[drop.argmax()].round(2))
 return rows
