from entornos import *
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.spatial import cKDTree
import scipy.ndimage as ndi,scipy.sparse as sparse,clarabel as cl
idxP=[19399095,19399096,19399097,19399098]
w0=1.44921875
area=(11367.,6736.,64.)
def oldtri(k):return raw[k][np.isin(raw[k+'id'],idxP)]
oldwat=oldtri('vista')
def at(g,p):return suelo(g,*np.asarray(p).T)
def H(q):return at(grid,q)
def fade0(u):
 t=np.clip(u,0.,1.);return t*t*(3.-2*t)
a=np.array([
 [11320.90,6696.44,2.1,1.94],[11325.3,6699.0,2.43,2.67],[11331.9,6703.26,2.15,2.05],
 [11337.87,6706.11,2.85,2.61],[11343.73,6710.21,2.21,2.06],[11348.42,6716.03,2.38,2.25],
 [11352.9,6719.63,.93,.58],[11356.7,6720.01,.62,.62],[11361.4,6720.,.62,.68],[11363.1,6720.17,.799,.94],
 [11367.,6722.2,2.48,2.37],[11372.50,6724.98,2.4,2.26],[11378.25,6728.09,2.56,2.71],
 [11384.16,6731.33,2.18,2.33],[11387.21,6735.72,2.13,2.27],[11388.,6742.41,2.39,2.11],
 [11387.67,6748.12,2.16,2.46],[11388.53,6753.79,2.84,2.47],[11392.49,6757.81,2.51,2.4],
 [11396.36,6761.63,2.66,2.27],[11400.95,6765.85,2.34,2.26],[11404.,6768.97,1.56,1.14],
 [11406.83,6769.66,1.58,1.5]])
st=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a[:,:2],axis=0),axis=1))]
curve=CubicSpline(st,a[:,:2],bc_type='natural');rads=PchipInterpolator(st,a[:,2:])
def detail(s):
 p=curve(s);n=curve(s,1)[:,[1,0]]*[1,-1];n/=np.linalg.norm(n,axis=1)[:,None]
 r=rads(s)
 for j in (0,1):
  r[:,j]+=(.071*np.sin(.77*s+.39*np.cos(.17*s)+2*j)+.102*np.sin(.44*s+3.1*j)+.032*np.cos(1.71*s+.8*j))*fade0((s-3.)/5.)*fade0((st[-1]-s-3.)/5.)*fade0((r[:,j]-1.)/1.)
 return p,n,r
s=np.arange(0.,st[-1],.175)
c,n,width=detail(s)
track=sh.LineString(c)
footprint=join(sh.polygons(oldwat[:,:,::2]))
def nearC(p):return cKDTree(c).query(p)
def makebasis(points,ids):
 a,h=nodes(*points.T);q=np.searchsorted(ids,a)
 ok=(a==ids[np.minimum(q,len(ids)-1)])&(h>1.e-10)
 y,k=np.nonzero(ok)
 return sparse.csr_matrix((h[ok],(y,q[ok])),shape=(len(points),len(ids)))
def feet():
 q=tri(obj(19399094).lods[1],pose(19399094)).reshape(-1,3)
 return np.unique(q[q[:,1]<7.8],axis=0)
foundation=sh.union_all([sh.MultiPoint(v[:,::2]).convex_hull.buffer(.015)for v in [feet()[feet()[:,1]==y]for y in np.unique(feet()[:,1])]])
def supports():
 # The elevated deck crosses several cells. Protect its actual footings AND the road approaches.
 q=raw['firme'];sel1=raw['firmeid']!=19399094;t=q[sel1]
 t=t[(abs(t[:,:,0].mean(1)-area[0])<88)&(abs(t[:,:,2].mean(1)-area[1])<88)]
 shore=join(sh.polygons(t[:,:,::2]))
 return sh.union_all([shore.buffer(.35),foundation])
blocked15=supports()
other=np.logical_or.reduce([fixed[k]for k in ['navegable','reserva','nucleo','isla','tren','apoyos','humedal']])
def candidates():
 i,j=np.mgrid[908:941,1882:1907].reshape(2,-1)
 pts=np.c_[j*6,12282-i*6];d,k=nearC(pts)
 allow=(d<13.8)&(pts[:,0]>=11328)&~other[i,j]&(pts[:,0]<=11400)&(pts[:,1]<=6768)
 # Keep the original bed and both crossing approaches physically fixed. Only dry shoulders under the span may be adjusted.
 allow&=(~fixed['firme'][i,j])|((pts[:,0]>11340)&(pts[:,0]<11376)&(pts[:,1]>=6708)&(pts[:,1]<=6726))
 ids=i[allow]*2048+j[allow];p=pts[allow]
 tr=terrain(grid,*area)
 inter=sh.intersects(sh.polygons(tr[:,:,::2]),blocked15)
 w=tr[inter].reshape(-1,3)[:,::2];a,b=where(*w.T)
 keep=~np.isin(ids,a*2048+b)
 return ids[keep],p[keep]
def solve():
 ids,p=candidates();d,k=nearC(p);base=H(p);I=sparse.eye(len(p),format='csr')
 terms=[];protect=[];soft=[]
 def obj(a,y,w):terms.append((a.multiply(np.broadcast_to(w,(a.shape[0],))[:,None]).tocsr(),y*w))
 def fit(q,goal,w):obj(makebasis(q,ids),goal-H(q),w)
 def guard(a,rhs):
  hit=a.getnnz(axis=1)>0
  protect.append((a[hit],np.broadcast_to(rhs,(len(hit),))[hit]))
 def above(q,h):guard(-makebasis(q,ids),np.maximum(0,H(q)-h))
 def below(q,h):guard(makebasis(q,ids),np.maximum(0,h-H(q)))
 def bias(q,h,w,ceiling=True):
  B=makebasis(q,ids);ok=(B.getnnz(axis=1)>0)
  sign=1 if ceiling else -1
  soft.append((B[ok]*sign,(h-H(q))[ok]*sign,np.broadcast_to(w,(len(q),))[ok]))
 # Retain low ground completely wherever it already carries the sheet.
 low=(base<=w0+.01)&sh.intersects_xy(footprint,*p.T)
 lowbound=np.maximum(1.-base,-(2.84-2.29*fade0((d-6.)/7.)))
 guard(-I,-lowbound);guard(I,np.where(low,0.,1.1-.65*fade0((d-7)/6)))
 obj(I,np.zeros(len(base)),.72+3.1*fade0((d-5)/7))
 for step in [[0,6],[6,0],[6,-6]]:
  hi,lo=p+step,p-np.array(step)
  obj(makebasis(hi,ids)+makebasis(lo,ids)-2*I,2*base-H(hi)-H(lo),.45+.32*fade0((d-4)/5))
 for side,j in ((-1,0),(1,1)):
  r=width[:,j]
  def row(u):return c+n*(side*np.broadcast_to(u,s.shape))[:,None]
  for x,h,w in [(0.,1.,1.),(.6,1.015,2.),(.95,1.22,1.42),(1.,1.26,1.5),(1.4,1.57,1.15),(2.,2.11,1.02),(3.,3.12,.66)]:fit(row(r*x),h,w)
  bias(row(r),w0-.055,8.35)
  bias(row(r*.47),1.094,9)
  bias(row(np.minimum(.76,r*.78)),1.18,15)
  bias(row(r+2.67),w0+.21,6,False)
  bias(row(r+3.7),w0+.44,3.,False)
  below(row(np.minimum(.5,r*.71)),w0-.12)
 pts=wood[:,::2];pts=pts[nearC(pts)[0]<13]
 above(pts,w0+.12)
 q=samples(footprint.boundary,.12);q=q[(q[:,0]>11322.6)&(q[:,0]<11402.)&(q[:,1]<6767.)]
 # Ignore internal tile seams, protect only edges which can become exposed in new terrain.
 above(q,w0+.061)
 obj(makebasis(np.array([[11376.,6744.]]),ids),np.array([2.02-grid[where(11376,6744)]]),9.)
 M=sparse.vstack([a for a,y in terms]);y=np.concatenate([y for a,y in terms])
 A=sparse.vstack([a for a,b in protect]).tocsc();b=np.concatenate([b for a,b in protect])
 G=sparse.vstack([a for a,_,_ in soft]);B0=np.concatenate([b0 for a,b0,_ in soft]);K=np.concatenate([q for a,b0,q in soft])
 Hm=sparse.block_diag((sparse.triu(M.T@M),sparse.diags(K*K))).tocsc()
 A=sparse.bmat([[A,None],[G,-sparse.eye(len(K))]],format='csc')
 b=np.r_[b,B0];settings=cl.DefaultSettings();settings.verbose=False
 result=cl.DefaultSolver(Hm,np.r_[-M.T@y,np.zeros(len(K))],A,b,[cl.NonnegativeConeT(len(b))],settings).solve()
 delta=np.asarray(result.x);print('solución',result.status,len(p),'desfase',max(A@delta-b),delta.min(),delta.max())
 assert max(A@delta-b)<.00001
 g=grid.copy();g.flat[ids]=base+delta[:len(base)]
 print('eje',w0-at(g,c).max(),c[np.argmax(at(g,c))],'ancho con agua',np.round(np.percentile(w0-at(g,c),[0,5,50,100]),3))
 return g
if __name__=='__main__':
 g=solve();np.save(P/'terrenoT.npy',g)
 print('eje',np.round(st,1))
 print('límites',[(k,int(((g!=grid)&f).sum())) for k,f in fixed.items()])
 plan(dbs[1],g,*area,824).save(P/'planta2.png')
 for j in (0,1):
  q=c+n*((2*j-1)*width[:,j])[:,None]
  u=at(g,q)-w0
  print(j,u.max(),np.round(np.c_[s,q,u][u>.04][::11],2)[:10])
 print('émbolo',np.max(abs(at(g,feet()[:,::2])-H(feet()[:,::2]))))
