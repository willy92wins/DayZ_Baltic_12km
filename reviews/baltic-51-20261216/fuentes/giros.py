from campo import *
from scipy.ndimage import gaussian_filter as ga,distance_transform_edt as edt
def lens(v):return np.linalg.norm(v,axis=-1)
def contours(d,wet,side=2.7):
 Z,X=np.nonzero(wet[:,:-1]!=wet[:,1:])
 q=np.c_[Z,X+.5]
 A=q[:,None,:]+np.array([[-.5,0],[.5,0]])
 Z,X=np.nonzero(wet[:-1,:]!=wet[1:,:]);q=np.c_[Z+.5,X]
 B=q[:,None,:]+np.array([[0,-.5],[0,.5]])
 lines=sh.get_parts(sh.line_merge(sh.multilinestrings(sh.linestrings(np.vstack([A,B])[:,:,::-1]))))
 out=[];step=d['step'];x0=d['x'][0,0];z0=d['z'][0,0]
 for l in lines:
  dist=l.length*step
  if dist<side*2.35:continue
  xy=sh.get_coordinates(l)*[step,-step]+[x0,z0]
  s=np.linspace(0,dist,int(dist/.10));c=np.r_[0,np.cumsum(lens(np.diff(xy,axis=0)))]
  closed=np.max(abs(xy[-1]-xy[0]))<1e-6
  v=np.stack([np.interp(s,c,r)for r in xy.T],axis=1)
  s0=s[1]-s[0]
  v=ndi.gaussian_filter1d(v,.275/s0,axis=0,mode='wrap'if closed else 'nearest')
  c=np.r_[0,np.cumsum(lens(np.diff(v,axis=0)))]
  a=np.linspace(0,c[-1],1+int(c[-1]/.18))
  if not closed:a=a[(a>side)&(a<c[-1]-side)]
  def evalat(u):return np.stack([np.interp(u%c[-1],c,r)for r in v.T],axis=1)
  p=evalat(a);u=p-evalat(a-side);v=evalat(a+side)-p
  turn=np.rad2deg(np.abs(np.arctan2(u[:,0]*v[:,1]-u[:,1]*v[:,0],np.sum(u*v,axis=1))))
  out.append(np.c_[p,turn])
 return np.vstack(out)if len(out)else np.empty((0,3))
def peaks(d,wet,centre=None,rad=999.,side=2.7):
 p=contours(d,wet,side)
 if centre is not None:p=p[lens(p[:,:2]-centre)<rad]
 angles=p[:,2]
 out=[]
 while len(p)>0:
  q=p[np.argmax(p[:,2])];out.append(q.round(2).tolist())
  p=p[lens(p[:,:2]-q[:2])>3.9]
  if len(out)==5:break
 return out,angles
def inspect(k,x,z,width):
 p,q=coordenadas(pending[k]);d=scene(x,z,width,410)
 f=peaks(d,d['w']>d['h']+.008,q[::2],19)
 spots,a=f
 return dict(picos=spots,angulo=round(float(np.max(a,initial=0)),1),g45=int(sum(a>45)),g65=int(sum(a>65)),n=len(a))
if __name__=='__main__':
 report={}
 for k,x,z,width in windows():
  v=inspect(k,x,z,width);report[k]=v
  if v['angulo']>51:print(k,v['g45'],v['picos'][:3],flush=True)
 save(D/'quiebros.json',report)
