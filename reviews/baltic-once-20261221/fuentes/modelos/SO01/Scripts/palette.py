from pathlib import Path
import math
R=Path(__file__).resolve().parents[1]
NAME='blt_once_so01'
SCALE={'gray':2.45,'clad':1.65,'cast':1.33,'split':1,'masonry':2.4, 'old': 1.8, 'beam': 1.0, 'dry': 2.1, 'floor': 2.5, 'wood': 1.6, 'pale': 1.15, 'metal': 0.95, 'roof': 3.3, 'brick': 1.65, 'stone': 0.9, 'bark': 0.71, 'end': 0.39, 'iron': 1.3, 'cement': 1.6, 'sign': 1, 'linen': 0.74, 'glass': 1}
GLASS='dz/structures/furniture/decoration/wallboards/wall_board_03/data/glass'
def uv(n,points,normal):
    from numpy import array
    v=array(points)
    axis=max(range(3),key=lambda j:abs(normal[j]))
    if axis==2:u,w=v[:,0],v[:,1]
    elif axis==1:u,w=v[:,0],v[:,2]
    else:u,w=v[:,1],v[:,2]
    if n in ('clad','dry','wood','old') and axis!=2:u,w=w,u
    if n=='masonry' and axis!=2:w=w+.98
    if n=='split' and axis==1:
        import numpy as np
        col=int(math.floor(v[:,0].mean()*7))%2; row=int(math.floor(v[:,2].mean()*9))%2
        # Planar mapping at actual log pitch, common to all cap triangles.
        u=(col+.50+((u+.075)%.213-.1065)*3.95)/2
        w=(row+.50+((w-.12+.0865)%.173-.0865)*4.65)/2
        return list(zip(u.tolist(),w.tolist()))
    if n in ('sign','higiene'):
        import numpy as np
        u,w=(u-u.min())/max(float(np.ptp(u)),1e-8),(w-w.min())/max(float(np.ptp(w)),1e-8)
    else:u,w=u/SCALE[n],w/SCALE[n]

    return list(zip(u.tolist(),w.tolist()))




def surface_uv(p,face,normal):
    if 'cloth_uv' in p:
        size=len(p['v'])//2
        if all(i<size for i in face) or all(i>=size for i in face):
            return [p['cloth_uv'][i] for i in face]
    if 'coords' in p:return [p['coords'][i] for i in face]
    return uv(p['m'],[p['v'][i] for i in face],normal)
