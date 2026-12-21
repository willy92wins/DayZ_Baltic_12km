from pathlib import Path
import math
R=Path(__file__).resolve().parents[1]
NAME='blt_once_pu01'
SCALE=dict(porcelain=1,red=1,ceramic=2.1,base=2.7,stucco=3.3,lime=3.6,floor=2.4,metal=2.2,cement=2.6,wood=1.8,brick=2.6,roof=3.2,block=1.32,tiles=1.2,sign=1,leather=1,sash=1,glass=1)
GLASS='dz/structures/furniture/decoration/wallboards/wall_board_03/data/glass'
SCALE.update(wetbase=2.45,limewash=3.3,base=2.45,brick=3.2,chalk=1,linoleum=1.22,stone=1.80,board=2,book=1,paper=1)
def acabado(p,normal):
    if p['m'] in ('linoleum',):
        if normal[2]<-.9:return "lime"
        if normal[2]<.9:return "cement"
    return p['m']
def uv(n,points,normal):
    from numpy import array
    v=array(points)
    axis=max(range(3),key=lambda j:abs(normal[j]))
    if axis==2:u,w=v[:,0],v[:,1]
    elif axis==1:u,w=v[:,0],v[:,2]
    else:u,w=v[:,1],v[:,2]
    if n in ('sign','chalk'):
        import numpy as np
        u,w=(u-u.min())/max(float(np.ptp(u)),1e-8),(w-w.min())/max(float(np.ptp(w)),1e-8)
        if n=='chalk':u=1-u
    else:u,w=u/SCALE[n],w/SCALE[n]

    return list(zip(u.tolist(),w.tolist()))


