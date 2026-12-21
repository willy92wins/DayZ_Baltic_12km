"""Architecture in Blender meters. Each convex solid carries its drawing and physical role."""
from pathlib import Path
import math,json
R=Path(__file__).resolve().parents[1]
parts=[]
CUBE=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def item(name,mat,v,f=CUBE,tier=3,solid=False,road=False):
    parts.append(dict(n=name,m=mat,v=v,f=f,l=tier,c=solid,r=road))
def prism(name,mat,x1,y1,x2,y2,bottom,top,tier=3,solid=False,road=False):
    xy=[(x1,y1),(x2,y1),(x2,y2),(x1,y2)]
    def value(z,i):return z[i] if isinstance(z,(tuple,list)) else z
    item(name,mat,[(x,y,value(z,i)) for z in (bottom,top) for i,(x,y) in enumerate(xy)],tier=tier,solid=solid,road=road)
def box(n,m,x,y,z,w,d,h,l=3,c=False,r=False):
    prism(n,m,x-w/2,y-d/2,x+w/2,y+d/2,z,z+h,l,c,r)
def stick(n,m,a,b,r=.04,k=8,tier=1):
    import numpy as np
    a,b=np.array(a),np.array(b);axis=b-a;axis=axis/np.linalg.norm(axis)
    s=np.cross(axis,[1,0,0] if abs(axis[0])<.8 else [0,1,0]);s/=np.linalg.norm(s);t=np.cross(axis,s)
    pts=[list(p+r*(s*math.cos(j*2*math.pi/k)+t*math.sin(j*2*math.pi/k))) for p in (a,b) for j in range(k)]
    fs=[(0,j+1,j) for j in range(1,k-1)]+[(k,k+j,k+j+1) for j in range(1,k-1)]+[(j,(j+1)%k,(j+1)%k+k,j+k) for j in range(k)]
    item(n,m,pts,fs,tier)
def wall(n,axis,fixed,start,end,z1,z2,gaps,material='stucco',depth=.27):
    def seg(a,b,z,h):
        if b-a<.0001 or h-z<.0001:return
        if axis=='x':box(n,material,(a+b)/2,fixed,z,b-a,depth,h-z,c=True)
        else:box(n,material,fixed,(a+b)/2,z,depth,b-a,h-z,c=True)
    cursor=start
    for a,b,lo,hi in sorted(gaps):
        seg(cursor,a,z1,z2);seg(a,b,z1,lo);seg(a,b,hi,z2);cursor=b
    seg(cursor,end,z1,z2)
def window(n,axis,fixed,a,b,lo,hi,blocks=False):
    def beam(m,t,z,w,h,depth,tier=2):
        if axis=='x':box(n,m,t,fixed,z,w,depth,h,tier)
        else:box(n,m,fixed,t,z,depth,w,h,tier)
    if blocks:beam('block',(a+b)/2,lo,b-a,hi-lo,.055,3)
    else:
        mid=(a+b)/2
        for i,(left,right) in enumerate([(a,mid),(mid,b)]):
            for j,(bot,top) in enumerate([(lo,lo+(hi-lo)*.62),(lo+(hi-lo)*.62,hi)]):
                if (int(abs(a)*10)+i*2+j)%13==0:continue
                beam('glass',(left+right)/2,bot,right-left,top-bot,.025,3)
    if blocks:
        beam('cement',(a+b)/2,lo-.075,b-a+.18,.075,.39)
        for t in (a,b):beam('sash',t,lo,.05,hi-lo,.12)
    else:
        for t in (a,(a+b)/2,b):beam('beam',t,lo,.066,hi-lo,.122)
        for h in (lo,lo+(hi-lo)*.62,hi-.07):
            for x1,x2 in [(a+.033,(a+b)/2-.033),((a+b)/2+.033,b-.033)]:beam('beam',(x1+x2)/2,h,x2-x1,.065,.123)
        beam('cement',(a+b)/2,lo-.08,b-a+.24,.08,.42)

