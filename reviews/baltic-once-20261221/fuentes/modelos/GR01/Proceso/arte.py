"""Albedo original de la chapa, con las juntas en metros de las placas."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw

def originales(out):
 w,h=4096,1024
 rng=np.random.default_rng(74471)
 def noise(nx,ny):
  v=rng.integers(0,256,(ny,nx),dtype=np.uint8)
  return np.asarray(Image.fromarray(v).resize((w,h),Image.Resampling.BICUBIC),dtype=np.float32)/255
 yy,xx=np.ogrid[:h,:w]
 x=(xx+.5)*10/w-5
 y=1.6-(yy+.5)*3.2/h
 large=noise(18,9);chips=noise(300,137);pits=noise(882,319);streak=noise(35,120)
 joints=[-3.6,-2.16,-.72,.72,2.16,3.6]
 distance=np.minimum.reduce([abs(x-v) for v in joints])
 # Narrow and wide wheels drift and graze different spots on each plate.
 track=np.zeros((h,w),np.float32)
 for side in (-1,1):
  offset=side*(.83+.076*np.sin(.58*x+.7*side)+.035*np.sin(x*2.7+side))
  width=.20+.05*np.cos(.64*x+side)
  track+=np.exp(-((y-offset)/width)**2)*(.16+.48*large+.36*streak)
 corrosion=np.clip((.36*large+.32*chips+.14*pits+.19*np.exp(-distance/.073)+.14*(abs(y)/1.6)**3-.45)*3.1,0,1)
 exposure=(1-.50*track)
 shade=.3+.72*corrosion*exposure
 # Blue-black mill scale and small dark umber oxide blooms.
 grain=rng.normal(0,1.8,(h,w)).astype(np.float32)
 grey=6.5*track+11*(chips-.5)+9*(large-.5)+6*(streak-.5)+grain+3*np.cos(np.floor((x+3.6)/1.44)*2.7)
 metal=np.array([57,59,57])+grey[:,:,None]+(shade-.38)[:,:,None]*np.array([36,13,1])
 # A thin, uneven dust film accumulates where the gravel meets steel.
 approach=np.maximum(0,(abs(x)-3.83)/1.17)**1.54
 dirt=np.clip(approach*(.28+1.25*chips+.62*large-.60)*(1-.73*track),0,.87)
 soil=np.array([84.,77.,61.])+(pits-.5)[:,:,None]*29
 metal=metal*(1-dirt[:,:,None])+soil*dirt[:,:,None]
 for joint in joints:
  t=x-joint
  metal-=22*np.exp(-abs(t)/.012)[:,:,None]*(.58+.74*chips[:,:,None])
  metal+=9*np.exp(-abs(t-.010)/.003)[:,:,None]
 img=Image.fromarray(np.uint8(metal.clip(0,255)));d=ImageDraw.Draw(img)
 for bx in joints:
  px=round((bx+5)*w/10)
  d.line((px,0,px,h),fill=(34,33,30),width=3)
  for py in [24,117,255,512,767,895,999]:
   for i in [-10,10]:
    d.ellipse((px+i-5,py-4,px+i+5,py+4),fill=(47,46,41),outline=(78,75,66),width=1)
 for _ in range(1680):
  a,b=rng.integers(2,w-2),rng.integers(1,h-1);light=int(rng.integers(57,80))
  d.line((a,b,a+rng.integers(1,11),b+rng.integers(-1,2)),fill=(light+2,light,light-3))
 img.save(out/'tablero_co.png')

