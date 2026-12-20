from lugares16 import *
from PIL import Image,ImageDraw,ImageFont
from shapely.ops import nearest_points
def plano(i,d,n=500,r=12.,verde=True,extras=None):
 l=lugar(i);k=n/(2*r)
 def xy(p):
  x,z=p[:2];return (round(n*.5+k*x),round(n*.5-k*z))
 def dib(g,col,line=1,borde=None):
  if g.is_empty or not g.intersects(sh.box(-r,-r,r,r)):return
  if g.geom_type=='Polygon':
   if not col:
    dib(g.exterior,borde,line)
   else:
    draw.polygon([xy(p)for p in g.exterior.coords],fill=col,outline=borde)
    for b in g.interiors:draw.polygon([xy(p)for p in b.coords],fill='#dfddcb')
  elif g.geom_type in ('LineString','LinearRing'):draw.line([xy(p)for p in g.coords],col,line,joint='curve')
  elif hasattr(g,'geoms'):
   for s in g.geoms:dib(s,col,line,borde)
 x,z=np.meshgrid(np.linspace(-r,r,n),np.linspace(r,-r,n))
 h=l.h(np.stack([x,z],2))
 t=np.array([234.,233.,209.])+np.clip(h*39,-68,12)[:,:,None]
 im=Image.fromarray(t.clip(0,255).astype('B'));draw=ImageDraw.Draw(im)
 for a in range(-int(r),int(r)+1):
  color='#766f66'if not a else('#b8b6a9'if not a%2 else'#d9d7c6')
  draw.line([xy([a,-r]),xy([a,r])],color)
  draw.line([xy([-r,a]),xy([r,a])],color)
 for key,g in l.red.items():
  w,c={'tren':(2.6,'#ed8173'),'pistas':(2.3,'#c7ab74'),'principales':(3.75,'#9b8a7a'),'carreteras':(3.0,'#ac9787'),'caminos':(1.34,'#cbb587'),'senderos':(.8,'#e5cb8a'),'playa':(.8,'#7ebac7')}.get(key,(.12,'#ff4539'))
  dib(g.buffer(w),c)
  dib(g,'#675e57',2)
 for uid,(name,v,g,w,s)in reversed(l.fijas.items()):
  dib(w,'#a5c8cb',1,'#476d75');dib(s,'#c59f8b');dib(g,'#563c32',1,'#25160f')
 for uid,(name,v,g,w,s)in l.fijas.items():
  if uid in l.ids:
   dib(g,'#9e131b');dib(sh.box(*v[0,::2],*v[1,::2]),None,1,'#d91315')
 for uid,p,gr,esc in l.vegetacion():
  a=esc*gr['radio']
  if np.max(abs(p))>r+a:continue
  mas=gr['maxV'][1]*esc
  if mas<.55 and not verde:continue
  co='#467148' if mas>5 else('#729648' if mas>1.3 else'#a4b566')
  dib(sh.Point(p).buffer(max(a,.12)),None if mas<.55 else co,1,'#bfc48c' if mas<.55 else '#426334')
  if mas>2:dib(sh.Point(p).buffer(.109),'#302d1a')
 if extras:extras(l,dib)
 ft=ImageFont.truetype('arial.ttf',14)
 for a in range(-int(r)+2,int(r),2):
  for b in [(a,r-.46),(-r+.47,a)]:draw.text(xy(b),str(a),'#272524',ft,anchor='mm',stroke_width=1,stroke_fill='white')
 draw.text((8,n-25),f'{i}   '+l.d['localidad']+f'        {l.xyz[1]:.2f} m · {h.min():+.2f} / {h.max():+.2f}','black',ft,stroke_width=2,stroke_fill='white')
 d.mkdir(exist_ok=True,parents=True);im.save(d/f'{i:02d}.png')
def hojas(d,n=500,r=12.,extras=None):
 for i in range(1,17):plano(i,d,n,r,extras=extras)
 for j in range(4):
  m=Image.new('RGB',(n*2,n*2))
  for k in range(4):m.paste(Image.open(d/f'{j*4+k+1:02d}.png'),(k%2*n,k//2*n))
  m.save(d/f'fila{j+1}.png')
if __name__=='__main__':hojas(T/'planos')
