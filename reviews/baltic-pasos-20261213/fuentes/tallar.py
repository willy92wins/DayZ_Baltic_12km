from extensiones import *
from scipy.optimize import minimize
from scipy import sparse
import warnings
roots=np.load(Path(os.environ['PAS_HOME'])/'origen/plantas.npy')['matrix'][:,9:]
# Main line of travel through each of the two residual angular reaches.
bends={1:[(2031,5221),(2032,5229),(2039,5241),(2042,5253),(2046,5264),(2046,5278),(2042,5288),(2038,5296),(2040,5306),(2042,5319),(2047,5329),(2052,5335)],
 2:[(8102,11231),(8111,11242),(8125,11255),(8137,11268),(8147,11280),(8153,11291),(8159,11300),(8162,11309),(8171,11319),(8180,11331),(8188,11341),(8199,11352),(8214,11362)]}
locations.update({1:(2040,5275,85),2:(8155,11295,104)})
def bend(i):
 q=np.array(bends[i]);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
 return PchipInterpolator(t,q)(np.arange(0,t[-1],.45))
def locpath(i):
 if i==27:return np.array([(9150.,6396.),(9152.,6398.),(9154,6400),(9156.,6402.)])
 if i in bends:return bend(i)
 return axis(i,.38)
def stencil(p):
 x,y=p.T
 v=np.clip(2047-y/6,0,2046.9999999);u=np.clip(x/6,0,2046.9999999)
 i,j=v.astype(int),u.astype(int);v=v-i;u=u-j
 idx=(2048*i+j)[:,None]+[0,1,2048,2049]
 w=np.column_stack([1-np.maximum(u,v),np.maximum(u-v,0),np.maximum(v-u,0),np.minimum(u,v)])
 return idx,w
def samples(l,step=.16):
 if l.is_empty:return np.empty((0,2))
 # All extrema of terrain on each boundary segment, including cuts by the NW-SE diagonal.
 xy=sh.get_coordinates(sh.segmentize(l,step));pts=[xy]
 for seg in sh.get_parts(l):
  a=sh.get_coordinates(seg);b=a[1:];a=a[:-1]
  for e in [[1,0],[0,1],[1,1]]:
   v=a@e/6;u=b@e/6
   low=np.floor(np.minimum(u,v)).astype(int)+1;high=np.ceil(np.maximum(u,v)).astype(int)-1
   m=np.maximum(0,high-low+1);k=np.repeat(np.arange(len(m)),m)
   if len(k):
    s=np.arange(len(k))-np.repeat(np.cumsum(m)-m,m)
    t=(low[k]+s-v[k])/(u[k]-v[k]);pts.append(a[k]+(b[k]-a[k])*t[:,None])
 return np.vstack(pts)
def heights(t,p):
 if not len(p):return np.array([])
 if not len(t):return np.full(len(p),-80.)
 q=lamina(t,p)
 # account for sub-micrometre precision of the polygon union at a P3D edge
 ok=q<0
 if ok.any():
  for a in [[.00002,0],[-.00002,0],[0,.00002],[0,-.00002]]:
   q[ok]=np.maximum(q[ok],lamina(t,p[ok]+a))
 return q
def minimums(c,v,b,x,z,r):
 # Keep a lip on each exposed border. Respect existing buried margins at the ends of the gravel.
 rr=near(roots,x,z,r)[:,::2]
 o=[]
 def add(p,high,marg,kind):
  yes=high>0
  if not yes.any():return
  h0=suelo(g0,*p[yes].T)
  o.append((p[yes],np.maximum(0,h0-high[yes]-marg),kind))
 add(rr,np.maximum(lamina(c,rr),lamina(v,rr)),.079,'raiz')
 box=sh.box(x-r+4,z-r+4,x+r-4,z+r-4)
 for t in (c,v):
  parts=components(area(flat(t)))
  shells=[q for poly in parts for q in [poly.exterior]+[inner for inner in poly.interiors if Polygon(inner).area>1e-8]]
  outer=sh.MultiLineString(shells).intersection(box)
  q=samples(outer)
  y=heights(t,q)
  gravel=heights(b,q)
  add(q,np.where(gravel<y-.002,y,-80),.067,'borde')
 if len(b):
  edge=join(sh.polygons(flat(b)[:,:,::2])).boundary.intersection(box)
  q=samples(edge,.08);toe=heights(b,q)
  if len(q):
   h0=suelo(g0,*q.T)
   # Existing edges below ground stay supported. Raised faces already crossing the active channel retain their original soil if they are at the foot.
   lip=(h0>=toe-.001)
   # Vanilla caps consist of an inner lip at water level and an outer skirt tapering into the soil.
   # The base is the low end of the skirt. A wet inner lip is part of the stream, not a foundation.
   if x in (10108,10026,11262,11304,3092):
    flows=heights(c,q)
    nearend=(np.linalg.norm(q-[x,z],axis=1)<17) if x not in (11304,3092)else np.ones(len(q),bool)
    low=(toe < (6.48 if x==3092 else 1.14))
    lip&=~nearend|low|(flows<.1)
   add(q,np.where(lip,toe,-80),.03 if x==5895 else .04,'pie')
 return o
def profile(i,path):
 l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
 r=np.linspace(0,l[-1],int(l[-1]/.36)+2)
 q=np.column_stack([np.interp(r,l,path[:,k])for k in range(2)])
 d=np.gradient(q,axis=0);n=d[:,::-1]*[1,-1]/np.linalg.norm(d,axis=1)[:,None]
 n=nd.gaussian_filter1d(n,4.,axis=0,mode='nearest')
 return q,n,r
def excavate(g,ids,db,vis,report=True):
 k=site(ids[0]);x,z,r=locations[k];r+=19
 c=db.local('laminas',x,z,r);v=vis.local('laminas',x,z,r);b=db.local('lechos',x,z,r)
 y1,x1=np.mgrid[round(2047-z/6)-r//6:round(2047-z/6)+r//6+1,round(x/6)-r//6:round(x/6)+r//6+1]
 xy=np.column_stack([x1.ravel()*6,12282-6*y1.ravel()]);gids=y1.ravel()*2048+x1.ravel()
 first=g0.ravel()[gids].astype(float)
 masks=fixed['ambiental']|fixed['firme']|fixed['tren']|fixed['apoyos']
 free=(~masks.ravel()[gids])&(first>1.035)
 depth=np.zeros(len(xy)); aimed=np.zeros(len(xy));weight=np.zeros(len(xy))
 requests=[]
 for i in ids:
  q,n,t=profile(i,locpath(i));dist,hit=cKDTree(q).query(xy)
  alpha=t/t[-1]
  wl=heights(c,q)
  if i in bends:wl[:]=[None,2.45,1.65][i]
  if i==27:wl[:]=np.interp(alpha,[0.,.5,1.],[2.5,2.4,2.23])
  wl=np.where(wl>0,wl,np.interp(alpha,[0.,1.],links[i][-1] if i in links else [1.,1.]))
  # Broad shelf and progressive dry shoulder, variable normal width along each bend.
  wide={1:5.92,2:5.38,27:4.0,17:3.85,20:4.6,24:4.4,53:3.5,5:4.25,43:4.1,44:3.1,101:2.9,102:3.35,103:4.0,81:3.,82:3.,84:3.}[i]
  width=wide+.49*np.sin(t/12+i)+.22*np.sin(t/5.6+i)
  deep=.54 if i in bends else .46 if i in [17,20,24,27,53,5]else .31
  hand=dist-width[hit]
  goal=wl[hit]-deep+deep*np.clip((dist-1.10)/(width[hit]-1.10),0,1)**1.68+.21*np.maximum(0,hand)+.008*np.maximum(0,hand)**2
  ramp=mezcl((16.5-dist)/8)*mezcl((r-5-np.max(abs(xy-[x,z]),axis=1))/6)
  if i in bends:ramp*=mezcl((t[hit]+2)/15)*mezcl((t[-1]-t[hit]+2)/15)
  if i not in bends:ramp*=np.where(fixed['grava'].ravel()[gids],.45,1.)
  goal=np.minimum(3.84,np.minimum(np.maximum(first-1.043,0.),np.maximum(first-goal,0.)))
  aimed=np.maximum(aimed,goal*ramp)
  weight=np.maximum(weight,ramp)
  depth=np.maximum(depth,(dist<16)*ramp)
  for offset,amt,wt in [(0.,deep,2.),(-.27,deep*.75,1.),(.27,deep*.75,1.),(-1.,0.,6.5),(1.,0.,6.5),(-1.36,-.25,2.7),(1.36,-.25,2.7)]:
   u=q+(offset*width)[:,None]*n
   vv=heights(c,u)
   choose=(vv>0)&(abs(vv-wl)<.38)
   if i in bends:choose&=(t>7)&(t<t[-1]-7)
   requests.append((u[choose],vv[choose]-amt,np.full(choose.sum(),wt if i in bends else wt*.75)))
  if i not in bends:
   for off in [0,-.52,.52]:
    u=q+off*n;vv=heights(c,u)
    choose=vv>0
    requests.append((u[choose],vv[choose]-.145,np.full(choose.sum(),8.)))
 active=free&(depth>1e-4)
 loc=np.flatnonzero(active)
 indices=gids[loc]
 def mat(p):
  f,hg=stencil(p);ix=np.searchsorted(indices,f)
  ok=(ix<len(indices))&(indices[np.minimum(len(indices)-1,ix)]==f)&(hg>1.e-9)
  rows,col=np.nonzero(ok)
  return sparse.csr_matrix((hg[ok],(rows,ix[ok])),shape=(len(p),len(indices)))
 limits=minimums(c,v,b,x,z,r)
 m=mat(np.concatenate([q[0]for q in limits]));cap=np.concatenate([q[1]for q in limits]);sel=np.diff(m.indptr)>0
 m=m[sel];cap=cap[sel]
 p,cible,wi=(np.concatenate(s)for s in zip(*requests))
 target=suelo(g0,*p.T)-cible
 ab=mat(p)
 # Penalise a sawtooth along and across each edited contour.
 d1=[];v1=[]
 for shift in [[0,6],[6,0],[6,-6],[6,6]]:
  xy0=xy[loc]
  d1.append(mat(xy0+shift)+mat(xy0-shift)-2*mat(xy0))
  v1.append(suelo(g0,*(xy0+shift).T)+suelo(g0,*(xy0-shift).T)-2*first[loc])
 D=sparse.vstack(d1);s0=np.concatenate(v1)
 # Downward excavation only. Existing vertices at tidal elevations and on infrastructure do not participate.
 upper=np.minimum(first[loc]-1.035,3.98)
 upper=np.minimum(upper,weight[loc]*4.3)
 if k in [43,44,101,103,82]:
  limit=6.54 if k==82 else 1.088
  upper=np.where(fixed['grava'].ravel()[indices],np.minimum(upper,np.maximum(0,first[loc]-limit)),upper)
 val=aimed[loc].copy()
 for j in np.flatnonzero(cap<1e-8):upper[m.indices[m.indptr[j]:m.indptr[j+1]]]=0
 def fn(a):
  gap=(ab@a-target)
  err=gap*wi*(1.-.91*(gap>0) if k not in bends else 1.)
  bad=m@a-cap
  high=np.maximum(bad,0.)*2700
  smooth=(D@a-s0)*.39
  return ((gap@err)+(bad@high)+np.sum((a-val)**2)*1.8+np.dot(D@a-s0,smooth))*.5,ab.T@err+m.T@high+(a-val)*1.8+D.T@smooth
 res=minimize(fn,np.minimum(val,upper),jac=True,method='L-BFGS-B',bounds=list(zip(upper*0,upper)),options=dict(maxiter=120,ftol=1e-9))
 a=np.clip(res.x,0,upper)
 for _ in range(3):
  over=np.flatnonzero((m@a)>cap+1e-9)
  if not len(over):break
  for j in over:
   k0,k1=m.indptr[j:j+2];ix=m.indices[k0:k1];vv=m.data[k0:k1]
   a[ix]=np.maximum(0,a[ix]-vv*max(0.,vv@a[ix]-cap[j])/np.dot(vv,vv))
 remain=m@a
 for j in np.flatnonzero(remain>cap+1e-8):
  k0,k1=m.indptr[j:j+2]
  a[m.indices[k0:k1]]*=cap[j]/remain[j]
 a[a<.012]=0
 assert not ((m@a)>cap+1e-7).any()
 g.ravel()[indices]=np.minimum(g.ravel()[indices],first[loc]-a)
 if report:print(k,'nodos',np.count_nonzero(a),'cambio',round(float(np.max(a)),2),'esfuerzo',round(float(res.fun),1))
def carve(chosen):
 db=Visual('contacto');plan=Plan(db,chosen)
 a=plan.patched();b=plan.patched(True)
 g=g0.copy()
 for k in [1,2,27]+list(dict.fromkeys(site(n)for n in chosen)):
  sub=[n for n in chosen if site(n)==k]
  excavate(g,sub or [k],a,b)
 return g,plan,a,b
if __name__=='__main__':
 g,plan,a,b=carve(list(links))
 np.save(U/'g1.npy',g)
