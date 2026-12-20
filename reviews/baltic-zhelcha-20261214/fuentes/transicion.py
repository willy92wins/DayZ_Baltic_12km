from pieza import *
from scipy.interpolate import PchipInterpolator
from shapely.geometry import LineString
zid='baltic_water_v30/p31_zhelcha_boca_16817669.p3d'
level=float(pose(tile)[3,1])
original=model(tile)
assert original=='baltic_water_v30/p31_0c988c7d15a71c93.p3d' and zid not in names
assert hashlib.sha256(data(original)).hexdigest()=='fece6e485aff20b4d6370d30798642a27d91723881591d364f43cb3c3abd9327'
assert (fijos['model']==pool[tile]['model']).sum()==4
assert np.array_equal(pose(tile)[:3],np.eye(3))
def verts(key):
 v=raw[key][raw[key+'id']==oid].reshape(-1,3)
 return np.unique(v[yz(v[:,::2])[:,1]>-.002],axis=0)
vhi=verts('vista');chi=verts('agua')
def diag(x):return (edge-x*nx[0])/nx[1]
def ramp(vis):
 key='vista'if vis else 'agua'
 # Only the two cells meeting the tributary get a new triangulation.
 old=raw[key][raw[key+'id']==tile]
 ix=(old[:,:,0].mean(1)<1434)&(old[:,:,2].mean(1)<1158)
 assert ix.sum()==4 and len(old)==12
 xs=np.array([1422,1423.34,1423.70,*np.arange(1423.94,1432.41,.231),1432.57,1434.])
 xs=np.unique(np.r_[xs,vhi[2:-1,0]if vis else chi[:,0],1428.])
 near=np.flatnonzero(np.diff(xs)<.052)
 mask=np.ones(len(xs),bool)
 for i in near:
  mask[i+int(xs[i]in vhi[:,0]or xs[i]in chi[:,0]or xs[i]==1428.)]=False
 x=xs[mask]
 if vis:
  top=np.interp(x,np.r_[1422,1423.34,1423.70,vhi[2:-1,0],1432.57,1434],np.r_[level,level,3.073,vhi[2:-1,1],level,level])
 else:
  top=np.interp(x,[1422.,1424.10,chi[0,0],chi[-1,0],1430.69,1434.],[level,level,chi[0,1],chi[1,1],level,level])
 d=diag(x)
 # Weight the two shoulders differently. Keep the low join below the gravel in Z.
 span=PchipInterpolator([1422,1424,1424.89,1425.48,1426.35,1427.29,1428.15,1429.25,1430.25,1431.3,1432.53,1434],[.63,.88,1.05,1.38,1.66,1.76,1.674,1.402,1.08,.90,.71,.65])(x)
 assert (span+d).max()<1155.20
 n=len(x)
 def build(rows):
  a=np.array([np.stack([x,y,z],axis=1) for z,y in rows])
  p=a.reshape(-1,3)
  m=np.arange(len(p)).reshape(len(a),n)[:-1,:-1].ravel()
  tri=np.vstack([m[:,None]+[0,1,n],m[:,None]+[1,n+1,n]])
  return p[tri]
 # The planar part under the previous reach ends just inside its footprint.
 low=np.full(n,level);lip=.012
 up=build([(np.full(n,1152.),low),(d-lip,low)])
 rows=[(d-lip,top-.004*(top-level)/.587)]
 # Rounded shoulders, with a slightly faster initial fall at the edges.
 w=1.-fade((x-1424.4)/1.94)*fade((1431.28-x)/2.22)
 for q in np.linspace(0,1,14):
  blend=q*q*(3.-2*q)+w*.84*(q*(1-q))**2
  rows.append((d+span*q,level+(top-level)*(1.-blend)))
 rows.append((np.full(n,1158.),low))
 out=np.vstack([old[~ix],up,build(rows)])
 # Use the same triangle winding as pond_author_v31.
 orient=np.cross(out[:,1]-out[:,0],out[:,2]-out[:,0])[:,1]
 assert abs(orient).min()>1.e-7
 out[orient>0]=out[orient>0,::-1]
 return out
def replace(j,patch):
 a=raw.copy()
 for key in ('agua','vista'):
  k=key+'id';ok=a[k]!=tile;extra=patch[key]
  a[key]=np.vstack([a[key][ok],extra]);a[k]=np.r_[a[k][ok],np.full(len(extra),tile)]
 return DB(a,j)
def run():
 p={key:ramp(j)for j,key in enumerate(('agua','vista'))}
 for j,key in enumerate(('agua','vista')):
  db=replace(j,p);w0=initial('Z1',j);w=river(db,'Z1')
  gain=w.difference(w0.buffer(.00015));lost=w0.difference(w.buffer(.00015))
  print(key,'area',len(p[key]),gain.area,lost.area,'partes',len(components(w0)),len(components(w)),'isla',gain.distance(land),'humedal',gain.intersection(blocked(win['Z1'],fixed['humedal'])).area)
  for s in components(gain):print(round(s.area,5),np.round(s.bounds,3),'cota',s.distance(land))
  for db1,s in [(dbs[j],'antes'),(db,'ahora')]:
   show('Z1',grid,1427.9,1153.75,5.9,410,db1,False).save(P/(s+str(j)+'.png'))
  print('contorno',components(w)[0].exterior.intersection(sh.box(1423,1152,1433,1155.4)).simplify(.026).wkt[:670])
if __name__=='__main__':run()
