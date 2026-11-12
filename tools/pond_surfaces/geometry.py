"""Producer maps translated source triangles to the authorial grid."""
import numpy as np
try:from .common import N,TOP,TOL,need
except ImportError:from common import N,TOP,TOL,need

def locate(points,n=N,top=TOP):
    p=np.asarray(points,float);need(p.ndim==3 and p.shape[1:]==(3,3) and np.isfinite(p).all() and np.max(abs(p),initial=0)<=1e7,'TRIANGLES')
    # Grid vertex coordinates are computed first; no floor of a noisy cell origin.
    grid=np.stack((p[:,:,0]/6,(top-p[:,:,2])/6),axis=-1);rounded=np.rint(grid)
    err=np.max(np.abs(grid-rounded),axis=(1,2))*6
    integer=rounded.astype(np.int64);origin=integer.min(axis=1);offset=integer-origin[:,None,:]
    code=offset[:,:,0]+2*offset[:,:,1]
    sorted_code=np.sort(code,axis=1);first=np.all(sorted_code==[0,1,3],axis=1);second=np.all(sorted_code==[0,2,3],axis=1)
    grid_ok=err<=TOL;shape_ok=np.all((offset>=0)&(offset<=1),axis=(1,2))&(first|second)
    domain=(origin[:,0]>=0)&(origin[:,0]<n)&(origin[:,1]>=0)&(origin[:,1]<n)
    valid=grid_ok&shape_ok&domain;keys=(origin[:,1]*n+origin[:,0])*2+second
    return valid,keys,code,{'off_grid':int((~grid_ok).sum()),'invalid_triangle':int((~shape_ok).sum()),'outside_grid':int((~domain).sum()),'max_grid_error_m':float(err.max(initial=0))}

def level_errors(points,keys,corners,plane,field,layer):
    n=len(plane);cell=keys//2;r=cell//n;c=cell%n
    if layer==0:want=field[r[:,None],c[:,None],corners]
    else:want=np.broadcast_to(plane[r,c,None],(len(keys),3))
    return np.max(np.abs(points[:,:,1]-want),axis=1)

def oracle_vertices(keys,corners,plane,field,layer):
    n=len(plane);r=(keys//2)//n;c=(keys//2)%n
    out=np.empty((len(keys),3,3),float);out[:,:,0]=6*(c[:,None]+corners%2);out[:,:,2]=6*(n-r[:,None]-corners//2)
    out[:,:,1]=field[r[:,None],c[:,None],corners] if layer==0 else plane[r,c,None]
    return out
