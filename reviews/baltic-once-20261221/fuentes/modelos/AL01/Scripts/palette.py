from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1]
NAME='blt_once_al01'
BASE='dz/structures/data/'
SAKHAL='dz/structures_sakhal/data/wood/'
surfaces={
    'wood':BASE+'wood/wood_plank_old',
    'grey':BASE+'wood/wood_plank_old',
    'tin':BASE+'metal/metal_plate_bare',
    'iron':BASE+'metal/metal_grey_rusty',
    'stone':'dz/rocks/data/maintextures/rock_mid',
    'blue':SAKHAL+'wood_planks_blue',
    'ochre':BASE+'wood/wood_planks_yellow1',
    'green':BASE+'wood/wood_planks_green',
}
SCALE={'wood':1.8,'grey':1.11,'tin':2.2,'iron':1.7,'stone':.64}
# Position, orientation, width of each course and its atlas offset.
# U runs across the printed boards, V follows the timber grain.
painted={
    'blue':(-2.01,-.015,.018,.65/3,.61),
    'ochre':(-1.15,.016,-.027,.665/3,.22),
    'green':(1.15,-.014,.021,.73/4,.46),
}
def uv(n,points,normal):
    v=np.asarray(points);axis=np.argmax(np.abs(normal))
    u,w=(v[:,0],v[:,1]) if axis==2 else (v[:,1] if axis==0 else v[:,0],v[:,2])
    if n in painted:
        x,y,a,h,base=painted[n];co,si=np.cos(a),np.sin(a)
        across=(v[:,0]-x)*co+(v[:,1]-y)*si
        along=-(v[:,0]-x)*si+(v[:,1]-y)*co
        # The four sides and adjacent box courses sample separate lengths of plank.
        face=(0 if normal[1]<0 else 1) if axis==1 else (2 if normal[0]<0 else 3)
        layer=int(np.floor((v[:,2].mean()-.624+.0005)/h))
        slide=(base+.173*layer+.219*face)%1
        if axis==2:return list(zip(base+across*.47,slide+along*.63))
        grain=across if axis==1 else along
        cross=(v[:,2]-.624-layer*h)/h
        start=(base+.213*layer+.129*face)%1
        return list(zip(start+cross*.098,slide+grain*.66))
    if n in ('wood','grey'):u,w=w,u
    return list(zip(u/SCALE[n],w/SCALE[n]))
