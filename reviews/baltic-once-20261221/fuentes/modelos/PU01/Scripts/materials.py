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
paths={}
for name,(p,scale) in surfaces.items():
    root='dz/structures/data/'+p
    paths[name]=root+'_co.paa'
for n in originals: paths[n]=NAME+'/data/'+n+'_co.paa'
SCALE={n:k for n,(_,k) in surfaces.items()}|originals
def run(args,cwd=R):
    subprocess.run(list(map(str,args)),cwd=cwd,check=True,creationflags=subprocess.CREATE_NO_WINDOW,stdout=subprocess.DEVNULL)
def make():
    rng=np.random.default_rng(89)
    for pp in [R/'Arte',R/'Cache',SRC/'data',R/'qa']:pp.mkdir(parents=True,exist_ok=True)
    for n in originals:
        N=1024 if n=='chalk' else 512
        h,w=(256,1024) if n=='sign' else (N,N)
        yy,xx=np.mgrid[:h,:w]
        base={'base':(88,86,74),'chalk':(52,69,62),'paper':(205,195,160),'board':(47,64,56),'book':(116,73,54),'limewash':(195,173,124),'linoleum':(141,126,112),'red':(128,49,38),'block':(111,154,139),'tiles':(108,143,125),'sign':(27,56,71),'leather':(80,60,44),'sash':(80,91,79)}[n]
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
        if n=='linoleum':
            tiles=((xx//128+yy//128)%2)
            a+=(-27*tiles+4*np.sin((xx+yy*3)/12))[:,:,None]
            a[((xx%128)<2)|((yy%128)<2)]=(93,90,81)
        if n=='limewash':
            cloud=np.array(Image.fromarray(rng.normal(0,1,(23,23)).astype('f')).resize((w,h),Image.Resampling.BICUBIC))
            patch=cloud+noise*.045
            a+=cloud[:,:,None]*8
            a[patch>1.55]=(159,151,131)+noise[patch>1.55,None]*1.3
        if n=='base':
            courses=(yy//85)%2; mortar=((yy%85)<3)|(((xx+100*courses)%205)<4)
            a[mortar]=(66,67,61)
            a+=(-28*np.exp(-yy/56)+np.sin(xx/9+np.sin(yy/32))*(4+8*np.exp(-yy/96)))[:,:,None]
            low=np.array(Image.fromarray(rng.normal(0,1,(20,20)).astype('f')).resize((w,h),Image.Resampling.BICUBIC));a+=low[:,:,None]*13
        if n=='sign':a+=(-35*np.exp(-np.minimum(yy,h-1-yy)/12))[:,:,None]
        im=Image.fromarray(np.uint8(np.clip(a,0,255)));dr=ImageDraw.Draw(im)
        if n=='chalk':
            F=lambda size:ImageFont.truetype('C:/Windows/Fonts/timesi.ttf',size)
            ink=(188,192,170)
            for x,y,txt,sz in [(68,55,'Геометрия',72),(485,210,'a² + b² = c²',64),(476,390,'∠ ACB = 90°',54),(68,826,'AB² = AC² + BC²',66),(110,708,'C',44),(306,692,'A',44),(102,264,'B',44),(187,449,'c',48),(86,468,'a',43),(215,723,'b',39)]:dr.text((x,y),txt,font=F(sz),fill=ink)
            dr.line([(135,694),(135,332),(368,694),(135,694)],fill=ink,width=5)
            dr.line([(135,664),(162,664),(162,694)],fill=ink,width=4)
            for j in range(1200):
                x,y=rng.integers(10,1014,2);dr.line((int(x),int(y),int(x)+2,int(y)),fill=(88,99,84),width=1)
        if n=='sign':
            dr.rounded_rectangle((8,9,w-9,h-10),radius=14,outline=(166,159,128),width=4)
            for x in (22,w-22):
                for y in (22,h-22):dr.ellipse((x-5,y-5,x+5,y+5),fill=(156,149,123))
            for s,y,size in [('ПУШКИН   •   УЧЕБНЫЙ КОРПУС',49,40),('ЛИЦЕЙ',147,108)]:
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
        if n=='wetbase':body=body.replace('diffuse[]={1,1,1,1}','diffuse[]={0.66,0.70,0.56,1}')
        if n=='limewash':body=body.replace('diffuse[]={1,1,1,1}','diffuse[]={1,0.84,0.58,1}')
        for i,t in enumerate(stages,1):
            body+='class Stage%d { texture="%s"; uvSource="%s"; };\n'%(i,t.replace('/',chr(92)),'tex' if i<6 else 'none')
        (SRC/'data'/(n+'.rvmat')).write_text(body)
    print('Materials ready',flush=True)
def rv(n):return NAME+'/data/'+n+'.rvmat'
if __name__=='__main__':make()





