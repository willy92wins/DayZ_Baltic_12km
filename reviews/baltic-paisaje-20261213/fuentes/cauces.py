from soporte import *
def ejes():
 water=read(DES/'water_v3.geojson')['features']
 streams=read(DES/'streams_candidates.geojson')['features']
 feats={q['properties']['id']:q for q in water if q['properties'].get('class')=='river' and q['properties'].get('id')}
 feats.update({q['properties']['id']:q for q in streams if q['properties']['tier_m']>=2500})
 profiles=np.load(DES/'profiles.npz');data=[];rows=[]
 for key in profiles:
  if key not in feats: continue
  feat=feats[key];a=profiles[key];pr=feat['properties']
  distances=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(a[:,1:3],axis=0),axis=1))]
  s=np.arange(0.,distances[-1],1.)
  q=np.column_stack([np.interp(s,distances,a[:,k])for k in [1,2,4,5]])
  tang=np.gradient(nd.gaussian_filter1d(q[:,:2],sigma=6,axis=0,mode='nearest'),axis=0)
  norm=tang[:,::-1]*[-1,1]/np.maximum(.00001,np.linalg.norm(tang,axis=1)[:,None])
  geom=sh.geometry.shape(feat['geometry']).intersection(sh.box(60,60,12222,12222))
  valid=sh.intersects_xy(geom,q[:,0],q[:,1])
  q,norm,s=q[valid],norm[valid],s[valid]
  rows.append(np.column_stack([q,norm,s,np.full(len(s),len(data))]))
  data.append(dict(key=key,nombre=pr.get('name'),ancho=pr.get('width_median_m',pr.get('width_m')),largo=len(s)))
 points=np.vstack(rows)
 assert len(points)==101602 and len(data)==77,(len(points),len(data))
 save('perfiles.json',data);np.save('ejes.npy',points)
 r,c=np.indices(h.shape,dtype='f4')
 tree=cKDTree(points[:,:2]);dist,ix=tree.query(np.dstack((c*6,12282-6*r)),distance_upper_bound=76,workers=4)
 np.savez('influencia.npz',dist=dist.astype('f4'),ix=np.minimum(ix,len(points)-1).astype('i4'))
 print('tramos',len(rows),'desarrollo',len(points))
def plantas():
 d,m,_,_,_=escena()
 wood=np.array([n.startswith('dz/plants') and 'phragmites' not in n and 'typha' not in n for n in d['names']])
 a=m[wood[m['model']]]['matrix'][:,[9,11]].astype(float)
 x,z=a.T
 i=np.clip(np.floor((12282-z)/6).astype(int),0,2046);j=np.clip(np.floor(x/6).astype(int),0,2046)
 high=np.load('techo.npy');near=high[i,j]>0
 print('raíces en envolvente de láminas',near.sum())
 p=a[near];del a
 t=np.load('laminas.npy',mmap_mode='r')
 w=np.full(len(p),-80.)
 tree=sh.STRtree(sh.points(p))
 for start in range(0,len(t),50000):
  b=t[start:start+50000];idx,pk=tree.query(sh.polygons(b[:,:,::2]),predicate='intersects')
  A=b[idx,0];u=b[idx,1]-A;v=b[idx,2]-A
  det=u[:,0]*v[:,2]-v[:,0]*u[:,2]
  det=np.where(abs(det)<1.e-10,np.nan,det)
  dx,dz=(p[pk]-A[:,::2]).T
  val=A[:,1]+(dx*v[:,2]-dz*v[:,0])/det*u[:,1]+(dz*u[:,0]-dx*u[:,2])/det*v[:,1]
  good=np.isfinite(val)
  np.maximum.at(w,pk[good],val[good])
 sel=w>0
 np.save('raices.npy',np.column_stack([p[sel,0],w[sel],p[sel,1]]))
 print('raíces sobre la huella',sel.sum())
if __name__=='__main__':ejes();plantas()
