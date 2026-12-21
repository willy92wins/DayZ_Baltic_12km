from pathlib import Path
import os,json,subprocess
from PIL import Image,ImageDraw,ImageFont
import numpy as np
R=Path(__file__).resolve().parents[1]
NAME='blt_once_al01'
SRC=R/'Fuente'/NAME
DZ=Path(os.environ['DAYZ_PROJECTS'])
BIN=Path(os.environ['DAYZ_TOOLS'])/'Bin'
CONV=BIN/'ImageToPAA/ImageToPAA.exe'
# material, diffuse, tiling repeat in meters
from palette import surfaces,originals
paths={}
for name,(p,scale) in surfaces.items():
    root='dz/structures/data/'+p
    paths[name]=root+'_co.paa'
paths['stone']='dz/rocks/data/maintextures/rock_mid_co.paa'
for n in originals: paths[n]=NAME+'/data/'+n+'_ca.paa'
SCALE={n:k for n,(_,k) in surfaces.items()}|originals
def run(args,cwd=R):
    subprocess.run(list(map(str,args)),cwd=cwd,check=True,creationflags=subprocess.CREATE_NO_WINDOW,stdout=subprocess.DEVNULL)
def make():
    from finish import paint
    for d in (R/'Arte',R/'Cache',R/'qa',SRC/'data'):d.mkdir(parents=True,exist_ok=True)
    for n in originals:
        target=R/'Arte'/(n+'_ca.png')
        paint(n).save(target)
        run([CONV,target,SRC/'data'/(n+'_ca.paa')])
    for n,p in paths.items():
        target=DZ/p if n in surfaces else SRC/'data'/Path(p).name
        assert target.exists(),target
        if n in surfaces:
            run([CONV,target,R/'Cache'/(n+'.tga')])
        rv=NAME+'/data/'+n+'.rvmat'
        normal='dz/structures/data/'+surfaces[n][0]+'_nohq.paa' if n in surfaces else ''
        if n=='stone':normal='dz/rocks/data/maintextures/rock_mid_nohq.paa'
        if not normal or not(DZ/normal).exists():normal='#(argb,8,8,3)color(0.5,0.5,1,1,NOHQ)'
        stages=[normal,'#(argb,8,8,3)color(0.5,0.5,0.5,0.5,DT)','#(argb,8,8,3)color(0,0,0,0,MC)','#(argb,8,8,3)color(1,1,1,1,AS)','#(argb,8,8,3)color(1,0.08,0.45,1,SMDI)','#(ai,32,128,1)fresnel(1.3,0.6)','dz/data/data/env_land_co.paa']
        shiny=n in ('tin','iron')
        body='ambient[]={1,1,1,1}; diffuse[]={1,1,1,1}; forcedDiffuse[]={0,0,0,1}; emmisive[]={0,0,0,1}; specular[]={0.35,0.35,0.35,1}; specularPower='+('75' if shiny else '24')+'; PixelShaderID="Super"; VertexShaderID="Super";\n'
        for i,t in enumerate(stages,1):
            body+='class Stage%d { texture="%s"; uvSource="%s"; };\n'%(i,t.replace('/',chr(92)),'tex' if i<6 else 'none')
        (SRC/'data'/(n+'.rvmat')).write_text(body)
    (R/'Scripts/materiales-vanilla.json').write_text(json.dumps([dict(nombre=n,ruta=paths[n]) for n in surfaces],indent=2))
    field='dz/structures_bliss/underground/terrain/data/en_soil_co.paa'
    run([CONV,DZ/field,R/'Cache/field.tga'])
    manifest=[dict(nombre=n,ruta=paths[n]) for n in surfaces]+[dict(nombre='field',ruta=field)]
    (R/'Scripts/materiales-vanilla.json').write_text(json.dumps(manifest,indent=2))
    print('Materials ready',flush=True)
def rv(n):return NAME+'/data/'+n+'.rvmat'
if __name__=='__main__':make()





