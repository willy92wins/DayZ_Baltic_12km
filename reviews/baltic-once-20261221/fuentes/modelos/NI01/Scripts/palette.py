from pathlib import Path
import math
R=Path(__file__).resolve().parents[1]
NAME='blt_once_ni01'
surfaces={'brick':('bricks/housev_2i_brick',2.4),'worn':('bricks/brick_wall_dirty',2.2),'wood':('wood/wood_planks_browndesat',2.2),'pine':('wood/wood_plank_old',1.8),'roof':('metal/metal_wave',2.5),'rust':('metal/metal_servicehangar_rust',1.8),'iron':('metal/metal_grey_rusty',1.4),'cement':('concrete/concrete_bare_rough',2.8)}
originals={'soot':1,'clay':1,'sign':1,'firebrick':1,'plumel':1,'plumer':1}
SCALE={n:k for n,(_,k) in surfaces.items()}|originals
GLASS='dz/structures/furniture/decoration/wallboards/wall_board_03/data/glass'
def uv(n,points,normal):
    from numpy import array
    v=array(points)
    axis=max(range(3),key=lambda j:abs(normal[j]))
    if n=='brick' and v[:,2].min()>4.2 and abs(normal[2])<.2:
        import numpy as np
        ang=np.unwrap(np.arctan2(v[:,1]+2.05,v[:,0]+7.55)); u=ang*2.4/math.pi; w=v[:,2]
    elif axis==2:u,w=v[:,0],v[:,1]
    elif axis==1:u,w=v[:,0],v[:,2]
    else:u,w=v[:,1],v[:,2]
    if n.startswith('plume') and axis==1:
        cx=-7.15 if v[:,0].mean() < -5.73 else -4.34
        return list(zip((.5+(v[:,0]-cx)/2.19).tolist(),((v[:,2]-.92)/1.683).tolist()))
    if n in ('sign','higiene'):
        import numpy as np
        u,w=(u-u.min())/max(float(np.ptp(u)),1e-8),(w-w.min())/max(float(np.ptp(w)),1e-8)
    else:u,w=u/SCALE[n],w/SCALE[n]

    return list(zip(u.tolist(),w.tolist()))


