from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1]
NAME='blt_once_al01'
surfaces={'wood':('wood/wood_plank_old',1.8),'grey':('wood/wood_plank_old',1.11),'tin':('metal/metal_plate_bare',2.2),'iron':('metal/metal_grey_rusty',1.7),'stone':('concrete/concrete_bare_rough',.64)}
originals={'blue':1.38,'ochre':1.25,'green':1.51}
SCALE={n:k for n,(_,k) in surfaces.items()}|originals
GLASS=''
def uv(n,points,normal):
    v=np.array(points);axis=np.argmax(np.abs(normal))
    u,w=(v[:,0],v[:,1]) if axis==2 else (v[:,1] if axis==0 else v[:,0],v[:,2])
    if n in originals:
        cx,cy,width,depth,hh,angle={'blue':(-2.01,-.015,.65,.65,.65,.018),'ochre':(-1.15,.016,.69,.60,.665,-.027),'green':(1.15,-.014,.68,.65,.73,.021)}[n]
        ca,sa=np.cos(angle),np.sin(angle)
        left=(v[:,0]-cx)*ca+(v[:,1]-cy)*sa
        forward=-(v[:,0]-cx)*sa+(v[:,1]-cy)*ca
        u=.5+(left/width if axis==1 else forward/depth)
        count=4 if n=='green' else 3
        height=(w-.624)/(hh/count)/4
        return list(zip(u,height))
    if n in ('wood','grey'):u,w=w,u
    return list(zip(u/SCALE[n],w/SCALE[n]))