from modelar import *
from scipy.spatial import cKDTree
def delta(a,b):
 # Compare absolute corner positions as sets of triangles, ignoring cyclic ordering.
 def norm(t):
  return np.take_along_axis(t,np.lexsort((t[:,:,1].round(5),t[:,:,2].round(5),t[:,:,0].round(5)))[:,:,None],axis=1).reshape(len(t),9)
 d,j=cKDTree(norm(b)).query(norm(a))
 return float(d.max(initial=0)),len(set(j)),len(a),len(b)
def dbcompiled(root,files=None):
 a=raw.copy();addons={};log={}
 for note in read(root/'models.json'):
  i=note['oid'];n=note['name'];m=pose(i)
  blob=(root/'native/output'/Path(n).name).read_bytes() if files is None else files[n]
  assert hashlib.sha256(blob).hexdigest()==note['compiled']
  md=od.ODOL.from_bytes(blob,strict=True);assert not md.lod_errors
  for l in md.lods:
   if l.resolution<10:assert all(s.texture_index>=0 for s in l.sections)
  rows=materialize(md,m,n)
  geo=tri(md.lods[-3],m)
  if i==railID:
   deck=rows['rail'];gr=deck[np.max(deck[:,:,1],axis=1)<4.0];deck=deck[np.max(deck[:,:,1],axis=1)>=4.]
   vg=face(md.lods[0],m,'gravaV');vg=vg[np.max(vg[:,:,1],axis=1)<4.0]
   rows={'grava':gr,'gravaV':vg,'rail':deck}
   original=raw['rail'][raw['railid']==i]
   old=tri(obj(i).lods[0],m);new=tri(md.lods[0],m)
   diag=dict(rail=delta(original,deck),model=delta(old,new),col=delta(tri(obj(i).lods[3],m),geo))
   print('rail',diag)
   log.update(diag)
   additions={}
   for t,p in [(new,'visible'),(geo,'colision')]:additions[p]=t
   addons[i]=additions
  else:
   for layer in ('agua','vista'):
    old=raw[layer][raw[layer+'id']==i]
    print(i,layer,delta(old,rows[layer]))
  bank0=np.load(root/(str(i)+'.npy'))
  for tag,k in [('grava','grava'),('gravaV','gravaV'),('col','grava')]:
   r=delta(bank0,geo if tag=='col' else rows[k])
   log[str(i)+tag]=r
   print(i,tag,r)
  for tag,q in rows.items():
   t=tag+'id'; keep=a[t]!=i
   a[tag]=np.concatenate([a[tag][keep],q])
   a[t]=np.r_[a[t][keep],np.full(len(q),i)]
 return [DB(a,j)for j in range(2)],addons,log
def joinall(g,b):
 g=g.copy()
 for k in ['LE','SA']:
  h=np.load(P/(k+str(b)+'.npy'))
  assert not np.any((h!=grid)&(g!=grid))
  g[h!=grid]=h[h!=grid]
 return g
def both():
 g=suGeo()
 h=west()
 g[h!=grid]=h[h!=grid]
 return g
def fit(g,db,ad,root):
 # The ground-supported contact at both rail endpoints and all sections of the new span.
 t=ad[railID]['colision'];q=sectionry();cen=q.mean(1)
 toe=read(root/'models.json')[0]['medidas']['apoyos']
 rate=[]
 for foot in toe:
  m=np.array(foot);area=sh.MultiPoint(m[:,::2]).convex_hull
  dist=min(river(d,'SU',g).distance(area) for d in db)
  z=terrain(g,8430,7563,42)
  hit=sh.intersection(area,sh.polygons(z[:,:,::2]))
  xy=sh.get_coordinates(hit)
  bury=suelo(g,*xy.T)-m[0,1]
  rate.append([round(dist,4),round(float(bury.min()),4)])
 print('apoyos agua y enterrado',rate)
 print('rail seco',np.max(abs(raw['rail'][raw['railid']==railID].max((0,1))-db[1].db['rail'][db[1].db['railid']==railID].max((0,1)))))
 return rate
def gapsAll(k,g,db):
 log=[]
 ww=[]
 for d in db:
  chk=gaps(k,g,d)
  a=initial(k,d.visible);w=river(d,k,g)
  mask=fixed['humedal']|fixed['reserva']|fixed['navegable']|fixed['firme']
  if k not in ('SU','Z1'):mask=mask|freeze
  lock=blocked(win[k],mask)
  if k=='Z1':lock=lock.union(land)
  diff=w.symmetric_difference(a).intersection(lock)
  delta=w.difference(a.buffer(.00015)).intersection(lock).area+a.difference(w.buffer(.00015)).intersection(lock).area
  rr=near(wood,*win[k])[:,::2]
  roots=np.sum(sh.intersects_xy(w,*rr.T)&~sh.intersects_xy(a,*rr.T))
  chk.update(prot=diff.area,fuera=delta,raices=int(roots))
  print(k,chk)
  ww.append(w)
  log.append(chk)
 # Bound the topology error from snapping to a 10 micron lattice by the same 10 microns. Also check the raw path independently.
 both=ww[0].intersection(ww[1]);w0=both.buffer(.000012).buffer(-.000012)
 print(k,'unida',wetcheck(k,both,0),[wetcheck(k,w0,d)for d in (0,.15,.25,.6,.75)])
 return log,w0
def passable(db,g):
 k='SU'
 # Direct barycentric wet-depth test, independent of overlay topology. Remove even the projected rock silhouettes.
 x,z,r=8432,7563,25;n=1501;step=r*2/(n-1)
 xx,zz=np.meshgrid(x+np.linspace(-r,r,n),z-np.linspace(-r,r,n))
 base=suelo(g,xx,zz)
 fields=[]
 for d in db:
  w,b=d.local('laminas',x,z,r),d.local('lechos',x,z,r)
  stream=raster(w,x,z,step,n);sand=raster(b,x,z,step,n)
  fields.append(stream-np.maximum(base,sand))
 depth=np.minimum(*fields)
 stone=[]
 for i in [16832978,16832979]:
  tr=tri(obj(i).lods[5],pose(i))
  pos=raster(tr,x,z,step,n)
  stone.append(pos>-20.)
 view=[]
 for avoid in [False,True]:
  u=np.where(np.logical_or(*stone),-20,depth)if avoid else depth
  for v in (.01,.05,.10):
   labels=nd.label(u>v)[0]
   a,b=[set(labels[(xx<=8411.9) if j==0 else (xx>=8454.85)].ravel())-{0}for j in range(2)]
   common=a&b
   w=nd.distance_transform_edt(u>v)*step
   margin=0
   for m in [.045,.095,.135,.18,.23,.27,.32,.4]:
    ly=nd.label(w>m)[0]
    if not ((set(ly[:,5])&set(ly[:,-5]))-{0}):break
    margin=m
   view.append([avoid,v,len(common),margin])
  print('agua densa',view[-3:])
 return view
if __name__=='__main__':
 root=P/sys.argv[1]
 db,ad,report=dbcompiled(root)
 g=both()
 for k in ('SU','Z1'):gapsAll(k,g,db)
 fit(g,db,ad,root)
 passable(db,g)
