from superficie import *
import pickle
from scipy.spatial import cKDTree
R=P/'viales';RS=w/'reviews/baltic-road-20261213'
inv=read(RS/'mundo04/modelos.json')
sales=read(O/'Baltic-Carreteras.json')['viales']['pasos_a_nivel']
def lens(v):return np.linalg.norm(v,axis=-1)
def unit(v):return v/np.maximum(lens(v)[...,None],1e-8)
@lru_cache(None)
def lines():
 with (R/'perfil.pickle').open('rb') as f:ls=pickle.load(f)
 for v in ls.values():v['xfall']=np.clip(v['xfall'],-.02955,.02955)
 return ls
def roadsource(i):
 if i in hcat:return source(i)
 meta=next(r for r in inv if r['id']==i)
 f=R/'lot03'/'project'/model(i)
 assert sha(f)==meta['sha'] and code(data(model(i)))==meta['odol']
 assert np.array_equal(pose(i)[:3],np.eye(3)) and np.allclose(pose(i)[3],meta['origin'],rtol=0,atol=.0002)
 return f
def align(k,s):
 v=lines()[k]
 def interp(c):return np.stack([np.interp(s,v['s'],t)for t in v[c].T],axis=-1)
 return interp('p'),unit(interp('n'))
def grid(k,s,u):
 X,N=align(k,s);return X[:,None,:]+N[:,None,:]*u[None,:,None]
@lru_cache(None)
def via():
 r=tab[np.array([n.startswith((world+'/via/',world+'/rail/'))for n in names])[tab['model']]]
 return r
def near(x,radius=75):
 v=via();d=lens(v['matrix'][:,9::2]-x)
 return list(map(int,v[d<radius]['ids']))
@lru_cache(120)
def layers(i,root=None):
 if root is None or not (root/Path(model(i)).name).exists():m=odol(i)
 else:
  m=od.ODOL.from_bytes((root/Path(model(i)).name).read_bytes(),strict=True)
 assert not m.lod_errors and m.version==56
 return [triangles(i,next(r for r in m.lods if abs(r.resolution-y)<1e9),lambda t:True)for y in [3e15,1e13,0]]
def calc(T,Q):
 # evaluate only points inside each projected triangle, topmost face wins
 q=Q.reshape(-1,2);z=np.full(len(q),-999.)
 lo=T[:,:,::2].min(axis=1);hi=T[:,:,::2].max(axis=1)
 mask=np.all(lo<=(q.max(0)+1e-5),axis=1)&np.all(hi>=(q.min(0)-1e-5),axis=1)
 T=T[mask];lo=lo[mask];hi=hi[mask]
 a,b,c=T[:,0],T[:,1]-T[:,0],T[:,2]-T[:,0]
 det=b[:,0]*c[:,2]-b[:,2]*c[:,0]
 part=(np.abs(det)>1e-7)
 cent=(lo+hi)/2
 tree=cKDTree(q)
 for j in np.flatnonzero(part):
  ids0=tree.query_ball_point(cent[j],(hi[j]-lo[j]).max()*.5+.0001,p=np.inf,return_sorted=False)
  if not ids0:continue
  idx=np.asarray(ids0)
  u=q[idx,0]-a[j,0];v=q[idx,1]-a[j,2]
  f=(u*c[j,2]-v*c[j,0])/det[j];g=(v*b[j,0]-u*b[j,2])/det[j]
  valid=(f>=-2e-6)&(g>=-2e-6)&(f+g<=1.000002)
  iz=idx[valid]
  z[iz]=np.maximum(z[iz],a[j,1]+b[j,1]*f[valid]+c[j,1]*g[valid])
 return z.reshape(Q.shape[:-1])
def surfaces(Q,root=None):
 t=[[],[]]
 ids=near(Q.mean(axis=(0,1)),np.max(lens(Q-Q.mean(axis=(0,1))))+65)
 for i in ids:
  rail='/rail/'in model(i)
  t[int(rail)].append(layers(i,root))
 parts=[[np.vstack(x)for x in zip(*p)] for p in t]
 return parts,ids
def brief():
 print('world',len(via()),len(lines()),'origin',str(inv[0])[:347])
 k='O-H';v=lines()[k]
 print('profile',v.keys(),str(v['crossings'])[:431])
 for r in inv:
  if r['key']==k and r['b']>=77 and r['a']<=170:
   i=r['id'];print(r['a'],r['b'],i,roadsource(i).name,pose(i)[3],xyz(odol(i).model_info.bounding_center))
 print('road at train: distance / height / slope % / xfall %')
 s=v['s'];g=np.diff(v['y'])/np.diff(s)
 for j in np.flatnonzero((s>=190)&(s<=316))[::2]:
  print('%.1f %.4f %+.3f %+.3f'%(s[j],v['y'][j],g[j]*100,v['xfall'][j]*100))
if __name__=='__main__':brief()
