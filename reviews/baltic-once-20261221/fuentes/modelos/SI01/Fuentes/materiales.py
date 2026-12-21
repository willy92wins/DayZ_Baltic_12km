from pathlib import Path

import os,subprocess

SRC=Path(__file__).resolve().parent

OUT=SRC.parent

BOX=OUT.parent

PRE='blt_once_si01'

MOD=OUT/'Fuente'/PRE

DZ=Path(os.environ['DZ_ROOT'])

TOOLS=Path('C:/Program Files (x86)/Steam/steamapps/common/DayZ Tools/Bin')

# base de ruta, sufijo alfa, metros de repetición

def pair(k):

 base,suf,scale=MAT[k]

 local='/' not in base

 prefix=PRE if local else 'dz'

 tex=f'{prefix}/{base}_{suf}.paa'

 mat=f'dz/{base}.rvmat' if (DZ/(base+'.rvmat')).exists() else ''

 return tex.replace('/','\\'),mat.replace('/','\\')

def raster(k):

 base,suf,_=MAT[k]

 return (OUT/'Fuentes'/'Arte'/(base+'_'+suf+'.png') if '/' not in base else BOX/'cache'/(Path(base).name+'.png'))

MAT={
 'cubierta':('structures/data/roof/roof_bitumen','co',2.5),
 'cal':('cal','co',.08),'cafe':('cafe','co',.08),'mortero':('mortero','co',.27),
 'estuco':('structures/data/plaster/plasterwhite_old2','co',3.3),
 'hierro':('structures/data/metal/metal_green_paint','co',1.8),
 'vidrio':('structures/data/windows/glass','ca',1.8),
 'chapa':('structures/data/metal_plates_old','co',2.4),
 'madera':('structures/data/wood/wood_plank_old','co',1.8),
 'terrazo':('terrazo','co',1.42),'mosaico':('mosaico','co',.82),
 'azulejo':('azulejo','co',1.18),'cromo':('cromo','co',.46),
 'porcelana':('porcelana','co',.26),'lino':('lino','co',.34),
 'asiento':('asiento','co',.58),'goma':('goma','co',.22),
 'reloj':('reloj','co',.15),'carta':('carta','co',1)
}
def prepare(solo_vanilla=False):
 from PIL import Image,ImageDraw,ImageFont
 import numpy as np
 MOD.mkdir(exist_ok=True,parents=True)
 for k,(base,suf,scale) in MAT.items():
  if solo_vanilla and '/' not in base:continue
  tgt=raster(k);tgt.parent.mkdir(parents=True,exist_ok=True)
  if '/' in base:
   a,b=DZ/(base+'_'+suf+'.paa'),tgt
  else:
   cols={'cafe':(108,69,42),'mortero':(142,135,118),'cal':(211,199,164),'terrazo':(138,128,112),'mosaico':(71,98,92),'azulejo':(105,141,128),'cromo':(174,172,164),'porcelana':(218,212,190),'lino':(185,168,137),'asiento':(135,91,52),'goma':(45,42,38),'reloj':(219,213,186),'carta':(214,198,154)}
   rng=np.random.default_rng(list(MAT).index(k)+52);n=512
   y,x=np.indices((n,n));low=np.asarray(Image.fromarray(np.uint8(rng.random((10,10))*255)).resize((n,n),Image.Resampling.BICUBIC))/255
   tone=(low-.5)*18+rng.normal(0,2,(n,n))
   if k in ('mosaico','azulejo'):
    step=32 if k=='mosaico' else 64
    tone+=rng.normal(0,7,(n//step,n//step))[y//step,x//step]
    groove=(x%step<2)|(y%step<2);tone[groove]=-29 if k=='mosaico' else 39
    tone+=(x%step==3)*11+(y%step==3)*9
   if k=='lino':tone+=np.cos(x*2.7)*6+np.sin(y*2.9)*4
   if k=='asiento':tone+=np.sin(y*.28+low*6)*7
   if k=='cromo':tone+=rng.normal(0,3,n)[:,None]
   rgb=np.uint8(np.clip(np.array(cols[k])+tone[:,:,None],0,255));im=Image.fromarray(rgb);d=ImageDraw.Draw(im)
   if k=='terrazo':
    for _ in range(12000):
     a1,b1=rng.integers(0,n,2);sz=int(rng.choice([1,2,2,3,4,5,7]));c=tuple(map(int,rng.choice([(219,206,171),(88,89,82),(172,143,125),(80,70,62),(192,188,180)])))
     d.polygon([(a1,b1),(a1+sz,b1-1),(a1+sz//2,b1+sz)],fill=c)
   if k=='cromo':
    for _ in range(220):
     px,py=rng.integers(0,n,2);ln=int(rng.integers(4,26));d.line((px,py,px+ln,py+int(rng.integers(-2,3))),fill=(154,153,146))
    for _ in range(64):
     px,py=rng.integers(0,n,2);r=int(rng.integers(1,4));d.ellipse((px,py,px+r,py+r),fill=(124,108,87))
   if k=='reloj':
    import math
    d.ellipse((9,9,503,503),outline=(52,49,42),width=17)
    for i in range(21):
     a1=math.radians(130+14*i);cs,sn=math.cos(a1),math.sin(a1);d.line((256+203*cs,256+203*sn,256+170*cs,256+170*sn),fill=(43,42,39),width=5)
    d.line((256,256,169,123),fill=(128,46,29),width=9);d.text((256,334),'bar',anchor='mm',font=ImageFont.truetype('arial.ttf',41),fill=(63,65,57))
   if k=='carta':
    d.rectangle((15,15,497,497),outline=(83,101,83),width=5)
    for i,t in enumerate(['KOHVIK','MEREVAADE','————','Kohv     0.25','Piim     0.10','Sai      0.15','SILLAMÄE']):
     d.text((256,60+i*62),t,anchor='mm',font=ImageFont.truetype('times.ttf',46 if i==0 else 34),fill=(62,79,71))
   im.save(tgt);a,b=tgt,MOD/(base+'_'+suf+'.paa')
  assert a.is_file(),a
  subprocess.run([TOOLS/'ImageToPAA/ImageToPAA.exe',a,b],cwd=BOX,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
  assert b.stat().st_size>100
if __name__=='__main__':
 import sys
 prepare('--vista' in sys.argv)
