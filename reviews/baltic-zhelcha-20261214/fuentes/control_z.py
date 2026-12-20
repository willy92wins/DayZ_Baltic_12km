from transicion import *
from revisar import delta
from copy import deepcopy
maindir=P/'lamina'
def compiled():
 row,=read(maindir/'models.json')
 blob=(maindir/'native/output'/Path(zid).name).read_bytes()
 assert hashlib.sha256(blob).hexdigest()==row['compiled'] and row['name']==zid
 md=od.ODOL.from_bytes(blob,strict=True)
 assert not md.lod_errors and len(md.lods)==4
 assert md.lods[0].textures[0].lower()==p31.VIS_TEX.lower() and md.lods[0].materials[0].material_name.lower()==p31.VIS_MAT.lower()
 assert md.lods[3].textures[0].lower()==p31.ROAD_TEX.lower()
 assert not md.lods[1].faces and not md.lods[2].faces
 assert np.max(abs(xyz(md.model_info.bounding_center)))==0
 assert not b'PerfWarning'in(maindir/'native.log').read_bytes()
 patches=materialize(md,pose(tile),zid)
 return [replace(j,patches)for j in (0,1)],patches
def measure():
 ds,both=compiled()
 note={};waters=[];previous=[]
 support=blocked(win['Z1'],fixed['humedal'])
 bank=np.load(prevb/'evidencia/bordes/16817686.npy')
 guardbank=sh.union_all(sh.polygons(bank[:,:,::2]))
 # Independent model-frame calculation of the central level of the vanilla stream.
 prox,=obj(oid).lods[0].proxies
 child=od.ODOL.from_bytes(data(prox.model.replace(chr(92),'/').lower().strip('/')+'.p3d'),strict=True)
 localmax=max(xyz(q)[1] for q in child.lods[0].vertices)+xyz(child.model_info.bounding_center)[1]
 height=pose(oid)[3,1]+pose(oid)[1,1]*(xyz(prox.transformation.position)[1]+localmax)
 assert abs(localmax)<.00001 and abs(height-np.max(vhi[:,1]))<.00001 and abs(height-chi[0,1]-.225)<.00001
 joins=deepcopy(m0['uniones'])
 for j,key in enumerate(('agua','vista')):
  tag=['contacto','visible'][j]
  a=raw[key][raw[key+'id']==tile]
  up=raw[key][raw[key+'id']==oid]
  t=both[key];goal=np.load(maindir/'curvas.npz')[key]
  assert t.shape==goal.shape
  diff=delta(goal,t)
  print(tag,'triángulos',diff)
  assert diff[0]<.000011 and diff[1]==diff[2]
  polys=sh.polygons(t[:,:,::2]);area=sh.union_all(polys)
  before=sh.union_all(sh.polygons(a[:,:,::2]))
  err=area.symmetric_difference(before).area
  print('planta',err,area.area,'solape',sh.area(polys).sum()-area.area)
  assert err<1.e-7 and abs(sh.area(polys).sum()-area.area)<1.e-7
  active=t[t[:,:,1].max(1)>level+.000005]
  # Discard flat triangles with a high endpoint only beyond the rollout.
  activepoly=sh.union_all(sh.polygons(active[:,:,::2]))
  xx=activepoly.bounds
  print('superficie activa',xx,'isla',activepoly.distance(land),'grava',activepoly.distance(guardbank))
  assert activepoly.distance(land)>.1 and activepoly.distance(guardbank)>.02 and xx[3]<1155.22
  x=np.arange(1423.25,1432.81,.02)if j else np.arange(float(chi[0,0])+.001,float(chi[-1,0])-.001,.02)
  # Cross from the native stream into the authorship at 2 mm on either side, also along both banks.
  left=np.c_[x,diag(x)-.002];right=np.c_[x,diag(x)+.002]
  y0=heights(up,left);y1=heights(t,right)
  extra=field0('grava',-oid,*pin,5.)
  fg=np.maximum(suelo(grid,*left.T),heights(extra,left))
  wet0=y0>fg+.001
  lip=np.abs(y1-y0)[wet0]
  print('empalme',wet0.sum(),lip.max(),x[wet0][lip.argmax()])
  assert wet0.sum()>240 and lip.max()<.01
  axis=np.arange(1426.35,1428.67,.05)
  xz=np.stack(np.meshgrid(axis,np.linspace(-.036,2.1,269)),axis=-1)
  xz[:,:,1]+=diag(xz[:,:,0])
  q=xz.reshape(-1,2)
  def highest(db):
   v=db.local('laminas',1427.5,1154.22,1.8)
   return heights(v,q).reshape(xz.shape[:2])
  was=highest(dbs[j]);now=highest(ds[j])
  grad=np.diff(now,axis=0)
  print('salto',abs(np.diff(was,axis=0)).max(),abs(grad).max(),'subida',grad.max(),'fin',np.max(abs(now[-1]-level)))
  assert abs(grad).max()<.01 and grad.max()<.00002
  assert abs(now[-1]-level).max()<.00001 and abs(now[0]-was[0]).max()<.00001
  # The normal cut at the exact coordinates from the previous report.
  sample=np.array([[1427.,1153.38],[1427.,1153.34]])
  levels=[heights(b.local('laminas',*pin,1),sample)for b in (dbs[j],ds[j])]
  print('Z1153',levels)
  assert abs(np.diff(levels[0]).item())>.35 and abs(np.diff(levels[1]).item())<.01
  w=river(ds[j],'Z1');w0=initial('Z1',j);previous.append(w0);waters.append(w)
  got=w.difference(w0.buffer(.00015));lost=w0.difference(w.buffer(.00015))
  print('agua',got.area,lost.area,got.intersection(support).area,got.distance(land))
  assert lost.area<1.e-6 and got.area<(2.8 if j else 1.73)
  # Check the model itself independently of 10-micron slivers left by the two polygon unions.
  residual=got.difference(activepoly.buffer(.0002))
  assert residual.area<.000005 and residual.buffer(-.000011).is_empty
  direct=got.intersection(activepoly)
  assert direct.distance(land)>1.75 and direct.distance(guardbank)>.02
  # The island node raster covers the western corners of 6 m support squares. No grid vertex and no point of the actual island may move or gain water.
  core=blocked(win['Z1'],fixed['nucleo'])
  anchors=np.mgrid[1416:1441:6,1140:1165:6].reshape(2,-1).T
  assert not sh.intersects_xy(activepoly,*anchors.T).any()
  assert direct.intersection(land).is_empty and not activepoly.intersects(guardbank)
  assert (not j and direct.intersection(core).is_empty) or (j and direct.intersection(core).area<.20)
  assert abs(sh.area(polys).sum()-before.area)<.000001 and t[:,:,1].min()==level
  print('contorno exacto',direct.distance(guardbank),direct.intersection(core).area,residual.area)
  ends=endsets('Z1',j);p=components(w)
  assert len(p)==len(components(w0))
  assert not any(sh.Polygon(q).area>1.e-5 and sh.Polygon(q).intersection(activepoly).area>1.e-5 for q in p[0].interiors)
  idx=[max(range(len(p)),key=lambda a:p[a].intersection(b).area)for b in ends]
  assert idx[0]==idx[1]
  body=joins['Z1'][tag]
  body.update(unida=True,indices=idx,solape=[round(b.intersection(p[idx[0]]).area,3)for b in ends],distancias=[round(b.distance(p[idx[0]]),7)for b in ends],distancia_entre_partes=0.)
  note[tag]=dict(triangulos=diff,huella_m2=area.area,desajuste_huella_m2=err,huella_activa=xx,holgura_isla_m=activepoly.distance(land),holgura_grava_m=activepoly.distance(guardbank),ancho_muestreado_m=float(np.ptp(x[wet0])),perfiles=int(wet0.sum()),empalme_max_m=lip.max(),cotas_anteriores=levels[0],cotas_actuales=levels[1],salto_antes_m=abs(np.diff(levels[0]).item()),salto_ahora_m=abs(np.diff(levels[1]).item()),paso_m=2.136/268,cambio_por_paso_maximo_m=abs(grad).max(),perdida_m2=lost.area,ganancia_m2=direct.area,dentro_humedal_m2=direct.intersection(support).area,esquina_raster_isla_m2=direct.intersection(core).area,sobre_isla_m2=direct.intersection(land).area,nodos_modificados=0,residuo_m2=residual.area)
 start,stop=endsets('Z1',0)
 def check(ww,r):
  common=ww[0].intersection(ww[1])
  return any(q.intersection(start).area>1 and q.intersection(stop).area>1 for q in components(common.buffer(-r)))
 assert check(waters,1.25) and check(previous,1.25)
 note['paso']=dict(descuento_por_orilla_m=1.25,antes=True,ahora=True)
 save(P/'uniones.json',joins);save(P/'perfil_final.json',note)
 print('OK')
if __name__=='__main__':measure()
