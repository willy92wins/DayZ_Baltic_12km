from pathlib import Path
import os,json,subprocess
from palette import R,NAME,surfaces
SRC=R/'Fuente'/NAME
DZ=Path(os.environ['DAYZ_PROJECTS'])
BIN=Path(os.environ['DAYZ_TOOLS'])/'Bin'
CONV=BIN/'ImageToPAA/ImageToPAA.exe'
paths={n:path+'_co.paa' for n,path in surfaces.items()}
def run(args,cwd=R):
    subprocess.run(list(map(str,args)),cwd=cwd,check=True,creationflags=subprocess.CREATE_NO_WINDOW,stdout=subprocess.DEVNULL)
def make():
    for d in (R/'Cache',R/'qa',SRC/'data'):d.mkdir(parents=True,exist_ok=True)
    for n,path in paths.items():
        assert (DZ/path).is_file()
        run([CONV,DZ/path,R/'Cache'/(n+'.tga')])
        normal=surfaces[n]+'_nohq.paa'
        if n=='blue':normal=surfaces['green']+'_nohq.paa'
        if not (DZ/normal).is_file():normal='#(argb,8,8,3)color(0.5,0.5,1,1,NOHQ)'
        metal=n in ('tin','iron')
        specular='0.35,0.35,0.35' if metal else '0.045,0.045,0.045'
        specmap='#(argb,8,8,3)color(1,0.08,0.45,1,SMDI)' if metal else '#(argb,8,8,3)color(1,0.012,0.10,1,SMDI)'
        stages=[normal,'#(argb,8,8,3)color(0.5,0.5,0.5,0.5,DT)','#(argb,8,8,3)color(0,0,0,0,MC)','#(argb,8,8,3)color(1,1,1,1,AS)',specmap,'#(ai,32,128,1)fresnel(1.3,0.6)','dz/data/data/env_land_co.paa']
        body='ambient[]={1,1,1,1}; diffuse[]={1,1,1,1}; forcedDiffuse[]={0,0,0,1}; emmisive[]={0,0,0,1}; specular[]={'+specular+',1}; specularPower='+('75' if metal else '12')+'; PixelShaderID="Super"; VertexShaderID="Super";\n'
        for i,t in enumerate(stages,1):
            body+='class Stage%d { texture="%s"; uvSource="%s"; };\n'%(i,t.replace('/',chr(92)),'tex' if i<6 else 'none')
        (SRC/'data'/(n+'.rvmat')).write_text(body)
    field='dz/structures_bliss/underground/terrain/data/en_soil_co.paa'
    run([CONV,DZ/field,R/'Cache/field.tga'])
    manifest=[dict(nombre=n,ruta=paths[n]) for n in surfaces]+[dict(nombre='field',ruta=field)]
    (R/'Scripts/materiales-vanilla.json').write_text(json.dumps(manifest,indent=2))
def rv(n):return NAME+'/data/'+n+'.rvmat'
if __name__=='__main__':make()
