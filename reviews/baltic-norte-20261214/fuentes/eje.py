from bordes import *
import clarabel as cl
import scipy.sparse as sparse
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.spatial import cKDTree
# X, Z, half widths looking north (left, right), target depth. Cross sections follow the thalweg.
anchors=np.array([
 [1431,1158.6,2.4,2.2,.56],[1435,1158.1,2.65,2.6,.65],[1439.4,1160.2,2.69,2.45,.62],
 [1445.9,1166.3,3.54,3.12,.93],[1450.7,1171.8,3.64,3.91,.89],[1452.24,1178.8,3.14,3.56,.84],
 [1456.7,1186.3,4.32,4.02,1.08],[1458.87,1194.6,3.18,3.59,.66],[1462.2,1202.6,3.3,3.05,.44],
 [1464.35,1212.2,4.54,4.08,.87],[1464.18,1220.28,3.52,4.09,1.21],[1465.5,1226.79,3.72,3.56,.92],
 [1470.2,1232.5,3.36,3.54,.8],[1472.16,1240.62,3.94,3.72,1.08],[1480.82,1250.4,4.62,4.15,1.12],
 [1487.56,1261.9,3.47,3.92,.94],[1488.1,1274.42,3.04,3.23,.99],[1491.7,1284.5,3.68,3.13,.77],
 [1494.32,1294.82,3.54,3.29,1.13],[1493.92,1303.19,3.91,3.59,1.22],[1494.25,1312.36,3.14,3.53,.91],
 [1491.5,1319.27,3.17,3.81,.53],[1488.13,1328,2.93,2.78,.53],[1487.97,1339,3.05,3.36,.51],
 [1488.69,1349.1,3.98,3.26,.78],[1493.23,1356.8,4.08,4.31,1.08],[1501.28,1364.05,3.31,3.34,.83],
 [1507.99,1372.33,3.85,4.28,.94],[1516.44,1379.57,4.76,4.62,1.08],[1523.21,1387.46,3.72,3.52,1.02],
 [1524.13,1395.0,3.22,3.24,.88],[1520.22,1402.3,5.63,5.93,1.28],[1514.0,1410.0,11.,9.,1.4]])
ss=np.r_[0,np.cumsum(np.linalg.norm(np.diff(anchors[:,:2],axis=0),axis=1))]
curve=CubicSpline(ss,anchors[:,:2],bc_type='natural')
radii=PchipInterpolator(ss,anchors[:,2:],axis=0)
def contour(u):
 raw=radii(u)
 # Subtle variation in the banks. Narrow beside the existing trees and let the channel fan out into the lake.
 for j,knots in enumerate([[ (4.,.71,2.5),(7,.53,1.8),(87.95,.81,2.7),(197.2,.53,2.75),(221.35,.2,2.) ],[(4.,.60,2.2),(12.,.35,1.6),(114.,.39,3.8),(218.,.32,2.3),(236.,.2,2.7)]]):
  raw[:,j]-=sum(v*np.exp(-((u-a)/r)**2) for a,v,r in knots)
  raw[:,j]+=(.119*np.sin(u*.641+j*3+.4*np.sin(u*.27))+.142*np.sin(u*.372+j*4.6)+.046*np.sin(u*1.63+j))*(1.-fade((u-270)/8))*fade((u-6)/8)
 return raw
def shapeat(s):
 c=curve(s);n=curve(s,1)[:,[1,0]]*[1,-1]
 return c,n/np.linalg.norm(n,axis=1)[:,None],contour(s)
s=np.arange(0.,ss[-1],.25)
c,n,width=shapeat(s)
lineZ=sh.LineString(c)
domain=(1482,1278,141)
waterids=[16817669,16817686,16817687,16817688,16817690,16817692,16817718,16817720,16817721,16817722,16817723,16817724,16817725]
def planes(key):return raw[key][np.isin(raw[key+'id'],waterids)]
vis,con=planes('vista'),planes('agua')
# The northeast elbow touches a corner of two groups of tiles.
def padcell(x,z):
 q=2.6500000953674316
 return np.array([[x,q,z],[x,q,z+6],[x+6,q,z+6],[x+6,q,z]])[[[0,2,1],[0,3,2]]]
patches={16817688:padcell(1488,1248),16817721:np.vstack([padcell(x,z)for x,z in [(1494,1344),(1506,1356),(1524,1374)]])}
pad=np.concatenate(list(patches.values()))
assert shapearea(pad).intersection(shapearea(con)).area<1e-8
con=np.vstack([con,pad]);vis=np.vstack([vis,pad])
patch=shapearea(con).buffer(.0001).buffer(-.0001)
edges=samples(patch.boundary,.14)
islands=sh.union_all([shape(f['geometry'])for f in read(ev/'protected-islands-game.json')['features']])
lock=np.logical_or.reduce([fixed[k]for k in ['navegable','reserva','nucleo','isla','firme','tren','apoyos']])
def height(p):return suelo(grid,*p.T)
def top(p):return np.maximum(heights(vis,p),heights(con,p))
def low(p):return np.minimum(heights(vis,p),heights(con,p))
def nearline(p):return cKDTree(c).query(p)
def basis(pts,ids):
 a,h=nodes(*pts.T);q=np.searchsorted(ids,a)
 ok=(a==ids[np.minimum(q,len(ids)-1)])&(h>1.e-10)
 y,k=np.nonzero(ok)
 return sparse.csr_matrix((h[ok],(y,q[ok])),shape=(len(pts),len(ids)))
def ranges():
 i,j=np.mgrid[1807:1860,235:258].reshape(2,-1)
 pts=np.c_[j*6,12282-i*6];d,k=nearline(pts)
 allow=(d<13.7)&(pts[:,0]>=1440)&(pts[:,1]>=1152)&(pts[:,1]<=1404)&~lock[i,j]
 # A few inland shoulders feed a triangle whose opposite corner is in a protected island.
 ids=i[allow]*2048+j[allow];p=pts[allow]
 protect=np.zeros(len(ids),bool)
 a=terrain(grid,*domain)
 inter=sh.intersects(sh.polygons(a[:,:,::2]),islands)
 protect|=np.isin(ids,where(*a[inter].reshape(-1,3)[:,::2].T)[0]*2048+where(*a[inter].reshape(-1,3)[:,::2].T)[1])
 return ids[~protect],p[~protect]
def solve2():
 ids,p=ranges();d,k=nearline(p)
 base=height(p);I=sparse.eye(len(p),format='csr')
 terms=[];protect=[]
 def obj(a,y,w):
  terms.append((a.multiply(np.broadcast_to(w,(a.shape[0],))[:,None]).tocsr(),y*w))
 def fit(q,goal,w):obj(basis(q,ids),goal-height(q),w)
 def guard(a,rhs):
  hit=(a.getnnz(axis=1)>0)
  protect.append((a[hit],np.broadcast_to(rhs,(len(hit),))[hit]))
 def above(q,h):guard(-basis(q,ids),np.maximum(0,height(q)-h))
 def below(q,h):guard(basis(q,ids),np.maximum(0,h-height(q)))
 # Fit measured sections on the actual triangular grid, rather than snapping the river to cell centres.
 level=top(c);assert level.min()>2.63
 dl=np.clip(.54+.68*width[:,2],.79,1.35)
 fit(c,level-dl,1.56)
 for j,sign in enumerate([-1.,1.]):
  w=width[:,j]
  for factor,offset,weight in [(.29,-.95*dl,1.16),(.60,-.70*dl,1.05),(.90,-.30*dl,1.22),(1.,-.22,1.40),(1.28,.053,.89),(1.8,.50,.75),(2.4,.88,.57)]:
   q=c+n*(factor*w*sign)[:,None];fit(q,level+offset,weight)
 obj(I,np.zeros(len(base)),.68+3.1*fade((d-6)/6.7))
 # Carry the wet floor through the narrow diagonals and close the ground behind the shoulders.
 for j,sign in enumerate([-1.,1.]):
  w=width[:,j]
  q=c+n*((w+2.38)*sign)[:,None]
  fit(q,level+.39,1.08)
  q=c+n*(1.12*sign)
  fit(q,level-1.07,1.13)
 # Suppress ridges or pits on the landward side.
 for step in [[0,6],[6,0],[6,-6]]:
  a,b=p+step,p-np.array(step)
  obj(basis(a,ids)+basis(b,ids)-2*I,2*base-height(a)-height(b),.29+.17*fade((d-4)/4))
 floor=top(p)
 limit=2.16-1.6*fade((d-7)/6)
 guard(I,np.minimum(limit,np.where(floor>=base,np.maximum(floor-base-.19,0),limit)))
 guard(-I,np.minimum(limit,np.maximum(base-1.0,0)))
 # Edges of water tiles must remain buried. Preserve dry tree roots and all fixed supports.
 ok=(nearline(edges)[0]<18.)&(edges[:,0]>1433)
 rim=edges[ok];above(rim,top(rim)+.068)
 roots=wood[:,::2];roots=roots[nearline(roots)[0]<14]
 above(roots,top(roots)+.102)
 # The same two ends must still communicate. Do not lose existing depth on the narrow approach.
 for a in [-1.4,0,1.4]:
  q=c+n*a;below(q,low(q)-(.39 if a else .57))
 # Limit additional cross-slope ripples with a water-side fit between diagonal grid nodes.
 for sign,j in [(-1.,0),(1.,1)]:
  q=c+n*(sign*width[:,j]*.85)[:,None]
  fit(q,level-.36,1.25)
 for step in (0.,-1.25,1.25):
  q=c+n*step
  M=basis(q,ids);ok=(s>6)&(s<280)
  protect.append((M[ok],np.maximum(0,(low(q)-height(q)-.42))[ok]))
 soft=[]
 def fitmax(p,field,weight,positive=True):
  mask=(s>6.05)&(s<278.7)
  A=basis(p,ids);ok=(A.getnnz(axis=1)>0)&mask
  sign=1 if positive else -1
  soft.append((A[ok]*sign,(field-height(p))[ok]*sign,np.broadcast_to(weight,(len(p),))[ok]))
 for step in (0.,-1.28,1.28):
  q=c+n*step
  fitmax(q,level-(.69 if not step else .53),11)
 for sign,j in [(-1.,0),(1.,1)]:
  q=c+n*(sign*width[:,j])[:,None]
  fitmax(q,level-.088,8)
  q=c+n*(sign*(width[:,j]+2.46))[:,None]
  fitmax(q,level+.114,4.55,False)
 M=sparse.vstack([a for a,y in terms]);y=np.concatenate([y for a,y in terms])
 A=sparse.vstack([a for a,b in protect]).tocsc();b=np.concatenate([b for a,b in protect])
 G=sparse.vstack([a for a,_,_ in soft]);B0=np.concatenate([b0 for a,b0,_ in soft]);K=np.concatenate([q for a,b0,q in soft])
 # Squared positive-part loss via a slack for each affected sample.
 H=sparse.block_diag((sparse.triu(M.T@M),sparse.diags(K*K))).tocsc()
 A=sparse.bmat([[A,None],[G,-sparse.eye(len(K))]],format='csc')
 b=np.r_[b,B0];settings=cl.DefaultSettings();settings.verbose=False
 result=cl.DefaultSolver(H,np.r_[-M.T@y,np.zeros(len(K))],A,b,[cl.NonnegativeConeT(len(b))],settings).solve()
 delta=np.asarray(result.x);print('solución',result.status,len(p),'desfase',max(A@delta-b),delta.min(),delta.max())
 assert max(A@delta-b)<.00001
 g=grid.copy();g.flat[ids]=base+delta[:len(base)]
 return g
def overview(g,db,tag):
 for suf,(x,z,r)in {'sur':(1456,1194,47),'alto':(1500,1362,47),'medio':(1476,1284,62)}.items():
  plan(db,g,x,z,r,720).save(P/(tag+suf+'.png'))
def simple(g,db):
 w=river(db,'Z1',g,domain);main=components(w)[0]
 print('area',main.area,'partes',len(components(w)),len(main.interiors))
 wet0=main.intersection(blocked(domain,fixed['humedal']))
 print('humedal',wet0.area,'isla',main.intersection(islands).area)
 q=edges[(nearline(edges)[0]<15)&(edges[:,0]>1436)]
 print('bajo orilla',min(suelo(g,*q.T)-top(q)))
 dep=low(c)-suelo(g,*c.T);print('fondo',np.percentile(dep,[0,10,50,100]),c[dep.argmin()])
 for d in [1.25,1.65,2.]:
  parts=components(main.buffer(-d))
  print(d,[(round(p.area),round(p.bounds[1]),round(p.bounds[3]))for p in parts if p.area>5][:12])
if __name__=='__main__':
 g=solve2();np.save(P/'suelo_norte.npy',g);print('centro',np.percentile(low(c)-suelo(g,*c.T),[0,1,25,50,100]))

