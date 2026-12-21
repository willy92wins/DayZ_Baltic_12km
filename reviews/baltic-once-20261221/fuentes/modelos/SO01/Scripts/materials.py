from pathlib import Path
import os,json,subprocess
from PIL import Image,ImageDraw,ImageFont
import numpy as np
R=Path(__file__).resolve().parents[1]
NAME='blt_once_so01'
SRC=R/'Fuente'/NAME
DZ=Path(os.environ['DAYZ_PROJECTS'])
BIN=Path(os.environ['DAYZ_TOOLS'])/'Bin'
CONV=BIN/'ImageToPAA/ImageToPAA.exe'
# material, diffuse, tiling repeat in meters
surfaces={'gray': ('wood/woodboard_03',2.45),'clad':('wood/wood_brown',1.65),'masonry':('bricks/village_store_stones',2.4), 'old': ('wood/wood_plank_old', 1.8), 'beam': ('wood/wood_brown', 1.0), 'dry': ('wood/wood_planks_browndesat', 2.1), 'floor': ('wood/planksold_01', 2.5), 'wood': ('wood/wood_planks_green', 1.6), 'pale': ('wood/wood_barkstripped', 1.15), 'metal': ('metal/metal_plate_bare', 0.95), 'roof': ('metal/metal_rust_green', 3.3), 'brick': ('brick_red_old_01', 1.65), 'stone': ('ground_rock', 0.9), 'bark': ('wood/wood_bark_old', 0.71), 'end': ('wood/wood_end', 0.39), 'iron': ('metal/metal_grey_rusty',1.3), 'cement': ('wood/wood_plank_old', 1.6)}
originals={'sign':1,'linen':.74,'cast':1.33,'split':1}
paths={}
for name,(p,scale) in surfaces.items():
    root='dz/structures/data/'+p
    paths[name]=root+'_co.paa'
for n in originals: paths[n]=NAME+'/data/'+n+'_co.paa'
SCALE={n:k for n,(_,k) in surfaces.items()}|originals
def run(args,cwd=R):
    subprocess.run(list(map(str,args)),cwd=cwd,check=True,creationflags=subprocess.CREATE_NO_WINDOW,stdout=subprocess.DEVNULL)
def make():
    rng=np.random.default_rng(42)
    for n in originals:
        N=512
        h,w=(256,1024) if n in ('sign','higiene') else (N,N)
        yy,xx=np.mgrid[:h,:w]
        base={'split':(148,116,76),'cast':(37,36,33),'linen':(160,146,118),'numero':(66,77,62),'higiene':(154,141,112),'base':(72,68,57),'porcelain':(201,197,173),'red':(112,60,37),'block':(111,154,139),'tiles':(197,186,153),'sign':(119,85,58),'leather':(80,60,44),'sash':(62,84,66)}[n]
        noise=rng.normal(0,4,(h,w))+np.sin(xx/23+yy/49)*3
        a=np.array(base)+noise[:,:,None]
        if n=='split':
            # Four original birch end-grain squares, with off-center heart, rings and radial splits.
            for j in range(2):
                for i in range(2):
                    cells=(xx//256==i)&(yy//256==j)
                    u=xx%256-(103+i*25);v=yy%256-(119+j*17)
                    angle=np.arctan2(v,u);radius=np.hypot(u,v)*(1+.047*np.sin(3*angle+j))
                    waves=9*np.cos(radius*.51+np.sin(angle*5)*.8)+3*np.sin(radius*.93+angle)
                    split=(np.abs(np.sin(angle-1.42*(i+1)-j+.019*np.sin(radius*.041)))<.019)&(radius>35)
                    shade=waves+noise*.65-42*split
                    a[cells]=np.array([(170,138,94),(151,118,79),(177,149,106),(145,114,80)])[i+2*j]+shade[cells,None]
        if n=='cast':
            cloud=np.array(Image.fromarray(rng.normal(0,1,(23,23)).astype('f')).resize((w,h),Image.Resampling.BICUBIC))
            oxide=np.maximum(0,cloud-.32)
            a+=oxide[:,:,None]*np.array([24,12,4])+3*np.sin(yy/8)[:,:,None]
        if n=='linen':
            # Worn homespun linen, two woven hems in a single original atlas.
            linen_rng=np.random.default_rng(413)
            cloud=np.array(Image.fromarray(linen_rng.normal(0,1,(14,16)).astype('f')).resize((w,h),Image.Resampling.BICUBIC))
            xlocal=xx%(w//2)
            weft=3.0*np.cos(yy*1.41)+2.4*np.sin(xx*1.97+np.sin(yy*.45))
            haze=cloud*8+noise*.55+weft
            edge=np.exp(-np.minimum(xlocal,255-xlocal)/13)+np.exp(-(h-1-yy)/23)
            base=np.where((xx<w//2)[:,:,None],np.array([174,165,141]),np.array([156,155,145]))
            a=base+(haze-17*edge)[:,:,None]
            for low,high in [(428,433),(440,452),(464,467)]:
                band=(yy>=low)&(yy<=high)
                tint=np.where((xx<w//2)[:,:,None],np.array([118,74,63]),np.array([79,95,96]))
                wear=np.clip(.69-.09*cloud+.05*np.sin(xx*.65),.23,.89)
                alpha=(band*wear)[:,:,None];a=a*(1-alpha)+tint*alpha
        if n=='sign':a+=(-35*np.exp(-np.minimum(yy,h-1-yy)/12))[:,:,None]
        im=Image.fromarray(np.uint8(np.clip(a,0,255)));dr=ImageDraw.Draw(im)
        if n=='sign':
            dr.rounded_rectangle((8,9,w-9,h-10),radius=14,outline=(166,159,128),width=4)
            for x in (22,w-22):
                for y in (22,h-22):dr.ellipse((x-5,y-5,x+5,y+5),fill=(156,149,123))
            for s,y,size in [('СОСНОВЫЙ БОР',49,40),('ЛЕСНАЯ БАНЯ',147,88)]:
                dr.text((w/2,y),s,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',size),anchor='mm',fill=(222,213,181))
        target=R/'Arte'/(n+'_co.png');im.save(target)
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
        if n in ('floor','clad','dry','linen'):
            body=body.replace('0.35,0.35,0.35','0.045,0.045,0.045')
            stages[4]='#(argb,8,8,3)color(1,0.03,0.15,1,SMDI)'
        for i,t in enumerate(stages,1):
            body+='class Stage%d { texture="%s"; uvSource="%s"; };\n'%(i,t.replace('/',chr(92)),'tex' if i<6 else 'none')
        (SRC/'data'/(n+'.rvmat')).write_text(body)
    print('Materials ready',flush=True)
def rv(n):return NAME+'/data/'+n+'.rvmat'
if __name__=='__main__':make()






