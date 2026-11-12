"""Conservative integer-metre query boxes; geometry itself is never rounded."""
import numpy as np
Q=1<<24

def need(ok,why):
    if not ok:raise ValueError(why)

def enclosing(points):
    p=np.asarray(points,dtype=np.float64)
    need(p.ndim==2 and p.shape[1]==3 and len(p)>0 and np.isfinite(p).all(),'POINTS')
    need(np.max(np.abs(p))<=100000,'COORD_CAP')
    return np.stack([np.floor(p.min(0)),np.ceil(p.max(0))]).astype(np.int64)

def quantize(matrix):
    m=np.asarray(matrix,dtype=np.float64)
    need(m.shape[-1]==12 and np.isfinite(m).all(),'MATRIX')
    need(np.max(np.abs(m[...,:9]),initial=0)<=16 and np.max(np.abs(m[...,9:]),initial=0)<=1e6,'MATRIX_CAP')
    # A power-of-two scaling is exact for these bounded binary floats. Integer
    # endpoints enclose sub-Q coefficients, including tiny negative rotations.
    return np.floor(m*Q).astype(np.int64),np.ceil(m*Q).astype(np.int64)

def affine(box,matrix,transpose=False):
    box=np.asarray(box,dtype=np.int64)
    need(box.shape[-2:]==(2,3) and np.all(box[...,0,:]<=box[...,1,:]) and np.max(np.abs(box),initial=0)<=100000,'BOX_CAP')
    lo,hi=quantize(matrix);a=lo[...,:9].reshape(lo.shape[:-1]+(3,3));b=hi[...,:9].reshape(hi.shape[:-1]+(3,3))
    if transpose:a=a.swapaxes(-1,-2);b=b.swapaxes(-1,-2)
    lower=lo[...,9:].copy();upper=hi[...,9:].copy()
    for i in range(3):
        x=box[...,0,i,None];y=box[...,1,i,None]
        products=np.stack([x*a[...,i,:],x*b[...,i,:],y*a[...,i,:],y*b[...,i,:]])
        lower+=products.min(0);upper+=products.max(0)
    # Caps imply |sum|<1e14, far below int64 overflow. Signed // is floor.
    return np.stack([lower//Q,-((-upper)//Q)],axis=-2)

def hypotheses(box,center,matrix):
    b=np.asarray(box,dtype=np.int64);c=np.asarray(center,dtype=np.float64)
    need(c.shape[-1]==3 and np.isfinite(c).all() and np.max(np.abs(c),initial=0)<=100000,'CENTER_CAP')
    shifted=b+np.stack([np.floor(c),np.ceil(c)],axis=-2).astype(np.int64)
    cases=[affine(value,matrix,t) for value in (b,shifted) for t in (False,True)]
    return np.stack([np.minimum.reduce([v[...,0,:] for v in cases]),np.maximum.reduce([v[...,1,:] for v in cases])],axis=-2)

def consumer_affine(box,matrix,transpose=False):
    """Independent interval endpoint arithmetic (no four-product expansion)."""
    b=np.asarray(box,dtype=np.int64);m=np.asarray(matrix,dtype=np.float64)
    need(np.isfinite(m).all() and np.max(np.abs(m[...,:9]),initial=0)<=16 and np.max(np.abs(m[...,9:]),initial=0)<=1e6,'MATRIX_CAP')
    need(np.max(np.abs(b),initial=0)<=100000 and np.all(b[...,0,:]<=b[...,1,:]),'BOX_CAP')
    lows=np.floor(m*16777216).astype(np.int64);highs=np.ceil(m*16777216).astype(np.int64)
    result=[]
    for col in range(3):
        lower=lows[...,9+col].copy();upper=highs[...,9+col].copy()
        for row in range(3):
            k=col*3+row if transpose else row*3+col
            a=lows[...,k];z=highs[...,k];x=b[...,0,row];y=b[...,1,row]
            lower+=np.minimum(np.where(a>=0,a*x,a*y),np.where(z>=0,z*x,z*y))
            upper+=np.maximum(np.where(a>=0,a*y,a*x),np.where(z>=0,z*y,z*x))
        result.append((np.floor_divide(lower,16777216),-np.floor_divide(-upper,16777216)))
    return np.stack([np.stack([v[0] for v in result],axis=-1),np.stack([v[1] for v in result],axis=-1)],axis=-2)

def consumer_hypotheses(box,center,matrix):
    b=np.asarray(box,dtype=np.int64);c=np.asarray(center,dtype=np.float64)
    need(np.isfinite(c).all() and np.max(np.abs(c),initial=0)<=100000,'CENTER_CAP')
    candidates=[]
    for shifted in (False,True):
        q=b.copy()
        if shifted:q[...,0,:]+=np.floor(c).astype(np.int64);q[...,1,:]+=np.ceil(c).astype(np.int64)
        for transposed in (False,True):candidates.append(consumer_affine(q,matrix,transposed))
    return np.stack([np.min([v[...,0,:] for v in candidates],axis=0),np.max([v[...,1,:] for v in candidates],axis=0)],axis=-2)

def candidates(boxes,region):
    r=np.asarray(region,dtype=float);need(r.shape==(2,3) and np.isfinite(r).all() and np.all(r[0]<=r[1]),'QUERY')
    return np.flatnonzero(np.all(boxes[:,1,:]>=np.floor(r[0]),axis=1)&np.all(boxes[:,0,:]<=np.ceil(r[1]),axis=1))
