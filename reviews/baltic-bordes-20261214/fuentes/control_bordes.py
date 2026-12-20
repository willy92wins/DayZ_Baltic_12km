from arcos import *
from control_local import gaps
from revisar import delta,dbcompiled
from copy import deepcopy
from scipy.spatial import cKDTree
root=P/'bordes'
def control_modelos(dbs2,pins):
 ctl={}
 for row in read(root/'models.json'):
  i=row['oid'];k=row['medidas']['zona'];t=np.load(root/(str(i)+'.npy'))
  assert row['original']==hashlib.sha256(data(model(i))).hexdigest()==registry[i][0]['compiled']
  assert (fijos['model']==pool[i]['model']).sum()==1
  o=obj(i);new=od.ODOL.from_bytes((root/'native/output'/Path(row['name']).name).read_bytes(),strict=True)
  c=ctl[k]={}
  assert not new.lod_errors and len(new.lods)==len(o.lods)==4
  c['geometria']={}
  for field in ('bounding_center','geometry_center','bounding_sphere','geometry_sphere'):
   a,b=[getattr(m.model_info,field)for m in [o,new]]
   if 'center'in field:a,b=xyz(a),xyz(b)
   c['geometria'][field]=[a,b]
   print(k,field,a,b)
   assert np.allclose(a,b,rtol=0.,atol=.00001)
  aux={}
  for j,(lo,ln)in enumerate(zip(o.lods,new.lods)):
   assert lo.resolution==ln.resolution
   def limits(lod):
    pts=np.array([xyz(q)for q in lod.vertices])
    return np.vstack([pts.min(0),pts.max(0)])
   lim=np.abs(limits(lo)-limits(ln)).max()
   if lo.faces:
    old,now=tri(lo,pose(i)),tri(ln,pose(i))
    da=delta(old,now);da2=delta(t,now)
    print(k,j,da,da2,'envolvente',lim)
    aux[j]={'cambio_limites_m':lim,'anteriores':da,'nuevas':da2}
    assert da[0]<.000011 and da2[0]<.000011 and da2[1]==da2[2]==len(t) and lim<.000011
   else:assert not ln.faces and lim<.000011
  c['capas']=aux
  c['componentes']=row['medidas']['piezas']
  for name in ('agua','vista'):
   a=raw[name][raw[name+'id']==i]
   b=dbs2[0].db[name][dbs2[0].db[name+'id']==i]
   d=delta(a,b);c[name]=d
   assert d[0]<.000011 and d[2]==d[3]>0
  for s in ('gravaV','grava','col'):
   d=pins[str(i)+s]
   assert d[0]<.000011 and d[1]==d[2]==len(t)
  # Limits of individual solids are exactly their planar footprints. Verify the outside lip against every crossed terrain diagonal.
  polys=sh.polygons(t[:,:,::2])
  cover=sh.union_all(polys)
  assert cover.is_valid and cover.geom_type=='Polygon' and abs(cover.area-sh.area(polys).sum())<1.e-7
  a,b=cover.bounds[:2];u,v=cover.bounds[2:]
  rr=near(wood,(a+u)/2,(b+v)/2,14)
  dmin=min((sh.Point(q[::2]).distance(cover)for q in rr),default=None)
  assert dmin is None or dmin>.4
  xx=terrain(grid,.5*(u+a),.5*(v+b),12.)
  lip=sh.get_coordinates(sh.intersection(sh.polygons(xx[:,:,::2]),cover.boundary))
  q=sh.get_coordinates(cover.boundary);lip=np.vstack([q,lip])
  # Numerical points at triangle boundaries can fall on either side. Use the exact perimeter segments to interpolate their heights.
  pt,ix=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
  ix=ix.reshape(-1,3)
  e,cnt=np.unique(np.sort(np.vstack([ix[:,[0,1]],ix[:,[1,2]],ix[:,[2,0]]]),axis=1),axis=0,return_counts=True)
  assert cnt.max()==2
  p0,p1=pt[e[cnt==1]].transpose(1,0,2)
  aa=p0[:,::2];d=p1[:,::2]-aa
  lam=((lip[:,None,:]-aa)*d).sum(2)/(d*d).sum(1)
  dist=np.linalg.norm(lip[:,None,:]-aa-lam.clip(0,1)[:,:,None]*d,axis=2)
  ids=np.argmin(dist,1)
  assert dist.min(1).max()<.000001
  ys=p0[ids,1]+lam[np.arange(len(ids)),ids]*(p1[ids,1]-p0[ids,1])
  cover_min=float(np.min(suelo(grid,*lip.T)-ys))
  print('apoyo',k,cover_min,'pendiente',np.max(np.degrees(np.arctan(np.linalg.norm(eq(t)[:,:2],axis=1)))))
  assert cover_min>.002
  assert np.max(np.degrees(np.arctan(np.linalg.norm(eq(t)[:,:2],axis=1))))<35
  margins={'canal':cover.distance(p9),'eje':cover.distance(fair),'isla':cover.distance(land),'humedal':cover.distance(blocked(win[k],fixed['humedal'])),'otras':cover.distance(guard(k))}
  assert margins['eje']>12 and min(margins.values())>.02
  c.update(superficie_m2=cover.area,huella=cover.bounds,distancias_m=margins,apoyo_min_m=cover_min,distancia_planta=dmin,caras=len(t))
  c['pendiente_max_grados']=float(np.max(np.degrees(np.arctan(np.linalg.norm(eq(t)[:,:2],axis=1)))))
 assert not b'PerfWarning'in(root/'native.log').read_bytes()
 return ctl
def checked():
 after,ad,r=dbcompiled(root)
 ctl=control_modelos(after,r)
 save(P/'fisica.json',ctl)
 joins=deepcopy(m0['uniones']);answers={}
 for k,i in ids0.items():
  box=sh.box(*zones2[k]);cover=sh.union_all(sh.polygons(np.load(root/(str(i)+'.npy'))[:,:,::2]))
  water=[];checks=answers[k]={}
  for j,tag in enumerate(['contacto','visible']):
   q=river(after[j],k,grid)
   o=initial(k,j);water.append(q)
   p=components(q);u=components(o)
   shift=o.symmetric_difference(q)
   # Transversal differences of the polygon overlay below 0.15 mm are ignored only in the outside test.
   real=o.difference(q.buffer(.00015)).union(q.difference(o.buffer(.00015)))
   diff=real.difference(cover.buffer(.0001))
   outer=diff.area
   if outer:
    # Preserve the measured residual. Reject any sliver thicker than a single overlay cell.
    assert outer<1.e-6 and diff.buffer(-.0000051).is_empty
    for polygon in sh.get_parts(diff):
     if polygon.area>0:assert 2*polygon.area/sh.length(polygon)<.00001
    print('residuo ráster',diff.wkt[:240])
   protected=real.intersection(guard(k).union(p9).union(land)).area
   holes=[sh.Polygon(h).area for part in p for h in part.interiors if sh.Polygon(h).area>.00005 and sh.Polygon(h).intersection(cover).area>.00005]
   print(k,tag,len(u),len(p),holes,shift.area,shift.difference(cover.buffer(.0001)).area)
   assert not holes and len(p)==len(u)
   assert protected==0,(outer,protected)
   assert q.difference(o).area<.0001
   # Directly require an identical set of triangles outdoors, excluding only the authored faces.
   lam_all,floor=crop(k,after[j]);lam0,base=crop(k,dbs[j])
   t=np.load(root/(str(i)+'.npy'))
   ix=cKDTree(t[:,:,::2].mean(1)).query(floor[:,:,::2].mean(1))[0]<.00001
   assert int(ix.sum())==len(t)
   for l0,l1 in [(lam0,lam_all),(base,floor[~ix])]:
    assert len(l0)==len(l1) and delta(l0,l1)[0]==0.
   assert sh.union_all(sh.polygons(floor[ix][:,:,::2])).disjoint(guard(k).union(p9).union(land))
   ends=endsets(k,j)
   idx=[max(range(len(p)),key=lambda l:p[l].intersection(e0).area)for e0 in ends]
   a,b=[p[id0]for id0 in idx]
   body=dict(unida=idx[0]==idx[1],indices=idx,solape=[round(old.intersection(s).area,3)for old,s in zip(ends,[a,b])],distancias=[round(old.distance(s),6)for old,s in zip(ends,[a,b])],distancia_entre_partes=round(a.distance(b),4),corte_anterior_m=round(ends[0].distance(ends[1]),4))
   assert body['unida'] and min(body['solape'])>1 and body['corte_anterior_m']>.1
   joins[k][tag]=body
   change={str(r):[angular(k,x,r) for x in (o,q)] for r in (.12,.5,1.)}
   print('giro',k,tag,[(t,v[0]['max'],v[1]['max'])for t,v in change.items()])
   assert all(v[0]['max']>v[1]['max'] for v in change.values()) and change['0.5'][1]['max']<35 and change['1.0'][1]['max']<60
   limits=gaps(k,grid,after[j])
   print('bordes',limits)
   assert all(m['n']==0 for m in limits.values())
   checks[tag]=dict(giros=change,area_m2=shift.area,residuo_exterior_m2=outer,protegido=protected,diferencia_bruta_fuera=shift.difference(cover.buffer(.0001)).area,bolsas=len(p)-len(u),islas_nuevas=holes,limites=limits)
  shared=water[0].intersection(water[1])
  start,end=endsets(k,0)
  minimum=.65 if k=='LE' else 1.
  def test(w,r):
   return any(p.intersection(start).area>minimum and p.intersection(end).area>minimum for p in components(w.buffer(-r)))
  radius=.8 if k=='LE' else 1.25
  w0=initial(k,0).intersection(initial(k,1))
  assert test(w0,radius) and test(shared,radius)
  checks['paso']=dict(descuento_por_orilla_m=radius,antes=True,ahora=True)
  print(k,checks['paso'])
 assert len(joins)==19 and all(r[t]['unida']for r in joins.values()for t in ('contacto','visible'))
 save(P/'uniones.json',joins);save(P/'mediciones.json',answers)
 print('OK')
if __name__=='__main__':checked()
