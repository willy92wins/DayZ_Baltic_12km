from pathlib import Path
import os,json,subprocess
from PIL import Image,ImageDraw,ImageFont
import numpy as np
R=Path(__file__).resolve().parents[1]
NAME='blt_once_pu01'
SRC=R/'Fuente'/NAME
DZ=Path(os.environ['DAYZ_PROJECTS'])
BIN=Path('C:/Program Files (x86)/Steam/steamapps/common/DayZ Tools/Bin')
CONV=BIN/'ImageToPAA/ImageToPAA.exe'
# material, diffuse, tiling repeat in meters
surfaces={'stucco':('plaster/housebt_plaster1',3.3),'lime':('plaster/plasterwhite_old',3.6),'floor':('wood/wood_planks_brown_old',2.4),'metal':('metal/metal_plate_bare',2.2),'cement':('concrete/concrete_bare_rough',2.6),'wood':('wood/wood_planks_green',1.8),'brick':('bricks/brick_wall_dirty',2.6),'roof':('roof/roof_bitumen',3.2)}
surfaces['ceramic']=('floor/tiles/tiles_checker_tilted_dusty',2.1)

originals={'base':2.7,'limewash':3.7,'board':2,'linoleum':2.4,'sign':1,'sash':1,'book':1,'paper':1}
for key in ('limewash','base'): originals.pop(key)
surfaces.update(wetbase=('bricks/bricks_rocks_castle_01',2.45),limewash=('plaster/housebt_plaster1',3.3),base=('bricks/bricks_rocks_castle_01',2.45),brick=('bricks/housev_2i_brick',3.2))
originals['chalk']=1
for n,par in {'linoleum': ('floor/school_floor_lino', 1.22), 'stone': ('floor/tiles/concrete_tile_floor', 1.8)}.items():
    originals.pop(n,None)
    surfaces[n]=par
paths={}
for name,(p,scale) in surfaces.items():
    root='dz/structures/data/'+p
    paths[name]=root+'_co.paa'
for n in originals: paths[n]=NAME+'/data/'+n+'_co.paa'
SCALE={n:k for n,(_,k) in surfaces.items()}|originals
def run(args,cwd=R):
    subprocess.run(list(map(str,args)),cwd=cwd,check=True,creationflags=subprocess.CREATE_NO_WINDOW,stdout=subprocess.DEVNULL)
def make():
    for pp in [R/'Cache',SRC/'data',R/'qa']:pp.mkdir(parents=True,exist_ok=True)
    for n in originals:
        target=R/'Arte'/(n+'_co.png')
        assert target.is_file()
        run([CONV,target,SRC/'data'/(n+'_co.paa')])
    glass='dz/structures/furniture/decoration/wallboards/wall_board_03/data/glass_ca.paa'
    run([CONV,DZ/glass,R/'Cache/glass.tga'])
    for n,p in paths.items():
        target=DZ/p if n in surfaces else SRC/'data'/Path(p).name
        assert target.exists(),target
        if n in surfaces:
            run([CONV,target,R/'Cache'/(n+'.tga')])
        rv=NAME+'/data/'+n+'.rvmat'
        normal='dz/structures/data/'+surfaces[n][0]+'_nohq.paa' if n in surfaces else ''
        if not normal or not(DZ/normal).exists():normal='#(argb,8,8,3)color(0.5,0.5,1,1,NOHQ)'
        stages=[normal,'#(argb,8,8,3)color(0.5,0.5,0.5,0.5,DT)','#(argb,8,8,3)color(0,0,0,0,MC)','#(argb,8,8,3)color(1,1,1,1,AS)','#(argb,8,8,3)color(1,0.08,0.45,1,SMDI)','#(ai,32,128,1)fresnel(1.3,0.6)','dz/data/data/env_land_co.paa']
        shiny=n in ('tiles','block','sign')
        body='ambient[]={1,1,1,1}; diffuse[]={1,1,1,1}; forcedDiffuse[]={0,0,0,1}; emmisive[]={0,0,0,1}; specular[]={0.35,0.35,0.35,1}; specularPower='+('75' if shiny else '24')+'; PixelShaderID="Super"; VertexShaderID="Super";\n'
        if n=='wetbase':body=body.replace('diffuse[]={1,1,1,1}','diffuse[]={0.66,0.70,0.56,1}')
        if n=='limewash':body=body.replace('diffuse[]={1,1,1,1}','diffuse[]={1,0.84,0.58,1}')
        for i,t in enumerate(stages,1):
            body+='class Stage%d { texture="%s"; uvSource="%s"; };\n'%(i,t.replace('/',chr(92)),'tex' if i<6 else 'none')
        (SRC/'data'/(n+'.rvmat')).write_text(body)
    print('Materials ready',flush=True)
def rv(n):return NAME+'/data/'+n+'.rvmat'
if __name__=='__main__':make()





