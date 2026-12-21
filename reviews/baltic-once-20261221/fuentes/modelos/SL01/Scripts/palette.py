from pathlib import Path
import math
R=Path(__file__).resolve().parents[1]
NAME='blt_once_sl01'
SCALE=dict(porcelain=1,red=1,ceramic=2.1,base=2.7,stucco=3.3,lime=3.6,floor=2.4,metal=2.2,cement=2.6,wood=1.8,brick=2.6,roof=3.2,block=1.32,tiles=1.2,sign=1,leather=1,sash=1,glass=1)
GLASS='dz/structures/furniture/decoration/wallboards/wall_board_03/data/glass'
def uv(n,points,normal):
    from numpy import array
    v=array(points)
    axis=max(range(3),key=lambda j:abs(normal[j]))
    if axis==2:u,w=v[:,0],v[:,1]
    elif axis==1:u,w=v[:,0],v[:,2]
    else:u,w=v[:,1],v[:,2]
    if n=='numero':
        import numpy as np
        col=int(round(float(v[:,0].mean())*11))%4
        row=int(round(float(v[:,0].mean())*3))%4
        t=(u-u.min())/max(float(np.ptp(u)),1e-8)
        if normal[1]>0:t=1-t
        u=(col+.03+.94*t)/4
        w=(row+.03+.94*(w-w.min())/max(float(np.ptp(w)),1e-8))/4
        return list(zip(u.tolist(),w.tolist()))
    if n in ('sign','higiene'):
        import numpy as np
        u,w=(u-u.min())/max(float(np.ptp(u)),1e-8),(w-w.min())/max(float(np.ptp(w)),1e-8)
    else:u,w=u/SCALE[n],w/SCALE[n]

    return list(zip(u.tolist(),w.tolist()))


