from pathlib import Path
import os,json,subprocess
from PIL import Image,ImageDraw,ImageFont
import numpy as np
R=Path(__file__).resolve().parents[1]
NAME='blt_once_ni01'
SRC=R/'Fuente'/NAME
DZ=Path(os.environ['DAYZ_PROJECTS'])
BIN=Path(os.environ['DAYZ_TOOLS'])/'Bin'
CONV=BIN/'ImageToPAA/ImageToPAA.exe'
# material, diffuse, tiling repeat in meters
surfaces={'brick':('bricks/housev_2i_brick',2.4),'worn':('bricks/brick_wall_dirty',2.2),'wood':('wood/wood_planks_browndesat',2.2),'pine':('wood/wood_plank_old',1.8),'roof':('metal/metal_wave',2.5),'rust':('metal/metal_servicehangar_rust',1.8),'iron':('metal/metal_grey_rusty',1.4),'cement':('concrete/concrete_bare_rough',2.8)}
originals={'soot':1,'clay':1,'sign':1,'firebrick':1,'plumel':1,'plumer':1}
paths={}
for name,(p,scale) in surfaces.items():
    root='dz/structures/data/'+p
    paths[name]=root+'_co.paa'
for n in originals: paths[n]=NAME+'/data/'+n+('_ca.paa' if n.startswith('plume') else '_co.paa')
SCALE={n:k for n,(_,k) in surfaces.items()}|originals
def run(args,cwd=R):
    subprocess.run(list(map(str,args)),cwd=cwd,check=True,creationflags=subprocess.CREATE_NO_WINDOW,stdout=subprocess.DEVNULL)
def make():
    rng=np.random.default_rng(42)
    for n in originals:
        h,w=256,512
        yy,xx=np.mgrid[:h,:w]
        cloud=np.array(Image.fromarray(rng.normal(0,1,(18,24)).astype('f')).resize((w,h),Image.Resampling.BICUBIC))
        base={'soot':(43,38,33),'clay':(161,99,66),'firebrick':(112,66,46),'plumel':(24,22,20),'plumer':(27,25,23),'sign':(66,63,55)}[n]
        noise=cloud*7+rng.normal(0,4,(h,w))
        a=np.array(base)+noise[:,:,None]
        if n in ('soot','firebrick','clay'):
            a+=np.where(rng.random((h,w))>.96,21,0)[:,:,None]
        im=Image.fromarray(np.uint8(np.clip(a,0,255)));dr=ImageDraw.Draw(im)
        if n.startswith('plume'):
            # Feather edges and drift each plume differently in local masonry coordinates.
            v=yy/(h-1); u=xx/(w-1)
            centre=.49+(.105 if n=='plumel' else -.071)*(1-v)+.014*np.sin(10*v+(.4 if n=='plumel' else 2.1))
            wid=(.125 if n=='plumel' else .102)+.026*v
            density=np.exp(-((u-centre)/wid)**2)*np.exp(-((v-.52)/(.36 if n=='plumel' else .31))**2)
            plume=np.clip((.83+cloud*.085)*density,0,.92)
            im.putalpha(Image.fromarray(np.uint8(plume*255)))
        if n=='sign':
            dr.rectangle((7,10,w-8,h-12),outline=(175,159,126),width=4)
            for s,y,size in [('НИКОЛЬСКОЕ',73,53),('ПЕЧЬ  № 2',165,57)]:
                dr.text((w/2,y),s,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',size),anchor='mm',fill=(214,193,155))
        stem=n+('_ca' if n.startswith('plume') else '_co');target=R/'Arte'/(stem+'.png');im.save(target)
        run([CONV,target,SRC/'data'/(stem+'.paa')])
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
        for i,t in enumerate(stages,1):
            body+='class Stage%d { texture="%s"; uvSource="%s"; };\n'%(i,t.replace('/',chr(92)),'tex' if i<6 else 'none')
        (SRC/'data'/(n+'.rvmat')).write_text(body)
    (R/'Scripts/materiales-vanilla.json').write_text(json.dumps([dict(nombre=n,ruta=paths[n]) for n in surfaces],indent=2))
    print('Materials ready',flush=True)
def rv(n):return NAME+'/data/'+n+'.rvmat'
if __name__=='__main__':make()





