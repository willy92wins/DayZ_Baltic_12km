"""Arte original. Rodadura por bandas, chapa con relieve y escala mecánica en kg."""
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from math import cos,sin,pi
def originales(out):
 out.mkdir(exist_ok=True)
 rng=np.random.default_rng(349102)
 def noise(w,h,cols,rows):
  a=rng.integers(0,256,(rows,cols),dtype=np.uint8)
  return np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.BICUBIC),dtype=np.float32)/255
 w,h=4096,1024
 yy,xx=np.ogrid[0:h,0:w];x=(xx+.5)*10/w-5;y=1.6-(yy+.5)*3.2/h
 broad=noise(w,h,33,16);small=noise(w,h,360,158)
 seamdist=np.minimum.reduce([np.abs(x-b) for b in (-5,-3.6,-2.16,-.72,.72,2.16,3.6,5)])
 tracks=np.exp(-((abs(y+.024*np.sin(x*2))-.88)/.22)**4)
 pits=noise(w,h,890,245)
 # Local corrosion collects around plate ends and near the unpolished verges.
 deposit=.38*np.exp(-seamdist/.09)+.30*np.clip((abs(y)-1.12)/.40,0,1)+.10*np.exp(-abs(y)/.34)
 flake=np.clip((.56*small+.32*broad+.12*pits+deposit-.61)*5,0,1)*(1-.94*tracks)
 grain=rng.normal(0,3.2,(h,w)).astype(np.float32)
 # Alternating rolled lozenges. Height in metres drives the shared normal map.
 pitch=.065
 col=np.floor((x+5)/pitch);row=np.floor((y+1.6)/pitch)
 X=((x+5)%pitch)-pitch/2;Y=((y+1.6)%pitch)-pitch/2
 flip=np.where((col+row)%2==0,1.,-1.)
 along=X*.707+Y*.707*flip;cross=-X*.707*flip+Y*.707
 ridge=np.clip(1-(np.abs(along)/.031)**2-(np.abs(cross)/.0075)**2,0,1)
 height=.0038*ridge*(1-.38*tracks)-.003*np.exp(-seamdist/.007)
 gy,gx=np.gradient(height,3.2/h,10/w)
 norm=np.stack([-gx,gy,np.ones_like(gx)],axis=-1);norm/=np.linalg.norm(norm,axis=2,keepdims=True)
 Image.fromarray(np.uint8(np.clip((norm*.5+.5)*255,0,255))).save(out/'tablero_nohq.png')
 edge=np.clip(.75*gx+.42*gy,-1,1)*90
 steel=np.array([67,69,67]);rust=np.array([121,87,62])
 colr=steel+(rust-steel)*flake[:,:,None]+(grain+edge+ridge*37+19*(small-.5)+39*tracks+10*(broad-.5))[:,:,None]
 for bx in [-3.6,-2.16,-.72,.72,2.16,3.6]:
  t=x-bx
  colr-=34*np.exp(-abs(t)/.012)[:,:,None]*(.6+small[:,:,None])
  colr+=24*np.exp(-abs(t-.010)/.004)[:,:,None]
 panel=np.floor((x+3.6)/1.44)
 colr+=(7*np.sin(panel*3.47)+3*np.cos(panel*.85))[:,:,None]
 img=Image.fromarray(colr.clip(0,255).astype('uint8'));d=ImageDraw.Draw(img)
 for bx in [-3.6,-2.16,-.72,.72,2.16,3.6]:
  px=round((bx+5)*w/10)
  d.line((px,0,px,h),fill=(35,32,28),width=4)
  d.line((px+2,0,px+2,h),fill=(133,125,109))
  for py in [24,117,255,512,767,895,999]:
   for i in [-10,10]:
    d.ellipse((px+i-5,py-4,px+i+5,py+4),fill=(61,57,51),outline=(139,124,99),width=1)
 for i in range(2480):
  a,b=rng.integers(2,w-2),rng.integers(1,h-1);light=rng.choice([69,94,105,121,133])
  d.line((a,b,a+rng.integers(1,16),b+rng.integers(-1,2)),fill=(light+5,light,light-7))
 img.save(out/'tablero_co.png')
 n=1024
 y,x=np.ogrid[:n,:n];radius=np.hypot(x-512,y-512)/512
 loss=17*radius**3+17*noise(n,n,13,16)+rng.normal(0,2.4,(n,n))
 tex=Image.fromarray((np.array([226,218,191])-loss[:,:,None]).clip(0,255).astype('uint8'))
 d=ImageDraw.Draw(tex)
 def at(a,r):return (512+sin(a)*r,512-cos(a)*r)
 def txt(pos,s,size,fill=(48,47,38),bold=False):d.text(pos,s,font=ImageFont.truetype('arialbd.ttf' if bold else 'arial.ttf',size),anchor='mm',fill=fill)
 for i in range(161):
  angle=i*2*pi/160
  d.line([at(angle,472),at(angle,424 if i%20==0 else 441 if i%5==0 else 458)],fill=(45,43,35),width=5 if i%20==0 else 2)
  if i%20==0 and i<160:txt(at(angle,365),str(i*50),46,bold=True)
 for r in (475,483):d.ellipse((512-r,512-r,512+r,512+r),outline=(81,75,60),width=2)
 txt((512,379),'ВЕСЫ   РП–8',27,bold=True);txt((564,424),'КГ',32)
 txt((512,628),'ЦЕНА ДЕЛЕНИЯ  50 кг',18);txt((512,666),'№ 07148  •  1976',17)
 for sx in (217,807):
  d.ellipse((sx-7,508,sx+7,522),fill=(87,82,66));d.line((sx-4,518,sx+4,511),fill=(43,41,33),width=2)
 tex.save(out/'esfera_co.png')


