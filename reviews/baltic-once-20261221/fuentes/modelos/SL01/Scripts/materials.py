from pathlib import Path
import os,json,subprocess
from PIL import Image,ImageDraw,ImageFont
import numpy as np
R=Path(__file__).resolve().parents[1]
NAME='blt_once_sl01'
SRC=R/'Fuente'/NAME
DZ=Path(os.environ['DAYZ_PROJECTS'])
BIN=Path(os.environ['DAYZ_TOOLS'])/'Bin'
CONV=BIN/'ImageToPAA/ImageToPAA.exe'
# material, diffuse, tiling repeat in meters
surfaces={'stucco':('plaster/housebt_plaster1',3.3),'lime':('plaster/plasterwhite_old',3.6),'floor':('wood/wood_planks_brown_old',2.4),'metal':('metal/metal_plate_bare',2.2),'cement':('concrete/concrete_bare_rough',2.6),'wood':('wood/wood_planks_green',1.8),'brick':('bricks/housev_2i_brick',2.6),'roof':('roof/roof_ethernit',3.2)}
surfaces['ceramic']=('floor/tiles/tiles_checker_tilted_dusty',2.1)

originals={'base':2.7,'porcelain':1,'red':1,'tiles':1.2,'sign':1,'sash':1}
originals.update(higiene=1,numero=1)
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
        base={'numero':(66,77,62),'higiene':(154,141,112),'base':(72,68,57),'porcelain':(201,197,173),'red':(112,60,37),'block':(111,154,139),'tiles':(197,186,153),'sign':(119,85,58),'leather':(80,60,44),'sash':(62,84,66)}[n]
        noise=rng.normal(0,4,(h,w))+np.sin(xx/23+yy/49)*3
        a=np.array(base)+noise[:,:,None]
        if n in ('block','tiles'):
            period=N//(6 if n=='tiles' else 4) if n=='block' else N//8
            px,py=xx%period,yy%period
            d=np.minimum.reduce((px,py,period-px,period-py))
            a+=(-15*np.exp(-d/5)+8*np.exp(-abs(d-7)/3))[:,:,None]
            a[d<2]=(135,135,118)
            if n=='block':
                rib=np.sin(px*.45+np.sin(py*.18)*1.6)+np.sin(py*.32+np.cos(px*.17)*1.3)
                a+=(rib*9+22*np.exp(-abs(d-10)/3)-12*np.exp(-abs(d-20)/3))[:,:,None]
        if n in ('sash','red','tiles'):
            cloud=np.array(Image.fromarray(rng.normal(0,1,(14,14)).astype('f')).resize((w,h),Image.Resampling.BICUBIC))
            a+=cloud[:,:,None]*5
            if n!='tiles':
                chip=(cloud+noise*.055>1.45)
                a[chip]=np.array([98,70,44])+noise[chip,None]*2
            else:
                chipped=(cloud+noise*.025>1.45)&(d<np.maximum(0,(cloud-1)*4+noise*.22))
                a[chipped]=np.array([134,120,99])+noise[chipped,None]
        if n=='base':
            a+=(-28*np.exp(-yy/56)+np.sin(xx/9+np.sin(yy/32))*(4+8*np.exp(-yy/96)))[:,:,None]
            low=np.array(Image.fromarray(rng.normal(0,1,(20,20)).astype('f')).resize((w,h),Image.Resampling.BICUBIC));a+=low[:,:,None]*13
        if n=='sign':a+=(-35*np.exp(-np.minimum(yy,h-1-yy)/12))[:,:,None]
        im=Image.fromarray(np.uint8(np.clip(a,0,255)));dr=ImageDraw.Draw(im)
        if n=='sign':
            dr.rounded_rectangle((8,9,w-9,h-10),radius=14,outline=(166,159,128),width=4)
            for x in (22,w-22):
                for y in (22,h-22):dr.ellipse((x-5,y-5,x+5,y+5),fill=(156,149,123))
            for s,y,size in [('СЛАНЦЫ   •   ШАХТА',49,40),('СМЕННАЯ БАНЯ',147,88)]:
                dr.text((w/2,y),s,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',size),anchor='mm',fill=(222,213,181))
        if n=='numero':
            for j in range(4):
                for i in range(4):
                    num=str(7+i*2+j*9)
                    dr.text((i*128+63,j*128+62),num,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',87),anchor='mm',fill=(174,163,129))
        if n=='higiene':
            dr.rectangle((10,12,w-11,h-13),outline=(99,78,56),width=4)
            for s,y,size in [('ЧИСТОТА — ЗДОРОВЬЕ',72,72),('ШАХТЁРА',175,99)]:
                dr.text((w/2,y),s,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',size),anchor='mm',fill=(102,65,41))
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
        for i,t in enumerate(stages,1):
            body+='class Stage%d { texture="%s"; uvSource="%s"; };\n'%(i,t.replace('/',chr(92)),'tex' if i<6 else 'none')
        (SRC/'data'/(n+'.rvmat')).write_text(body)
    print('Materials ready',flush=True)
def rv(n):return NAME+'/data/'+n+'.rvmat'
if __name__=='__main__':make()





