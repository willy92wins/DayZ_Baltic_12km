"""Lectura de la solera física para decidir la cara accesible de una estructura."""
from trama_n import *
from PIL import Image,ImageDraw,ImageFont
reg=read(T/'datos/regional.json')
def dib(n):
 d=reg[n];f=forma(d['path']);c=np.array(d['cen'])
 im=Image.new('RGB',(316,316),'#fbf8ef');d0=ImageDraw.Draw(im);u=250/(max(np.array(d['bb'])[::2]))
 def pix(p):return tuple(np.rint([158,160]+np.array(p)*[u,-u]).astype(int))
 def cara(puntos,color):
  for tri in puntos:d0.polygon([pix(b[[0,2]])for b in tri],fill=color)
 for k,col in [('V','#d1d8da'),('W','#e8af54'),('G','#173745')]:
  if k not in f.f:continue
  t=f.v[k][f.f[k]]-c
  if k=='G':
   for tt in t:
    for ht in (0.32,.82,1.36):
     pp=[]
     for a,b in zip(tt,np.roll(tt,1,axis=0)):
      if (a[1]<=ht<b[1])or(b[1]<=ht<a[1]):pp.append(pix((a+(b-a)*((ht-a[1])/(b[1]-a[1])))[[0,2]]))
     if len(pp)==2:d0.line(pp,col,width=2)
  else:cara(t if k=='V'else t[(t.min(1)[:,1]<1.6)&(t.max(1)[:,1]>-.18)],col)
 for a in range(-30,31,5 if max(d['bb'][::2])>14 else 1):
  x,z=pix([a,a])
  if x>10 and x<300:
   d0.text((x,298),str(a),'#4e4d44',anchor='mm');d0.text((12,z),str(a),'#4e4d44',anchor='mm')
 d0.text((15,6),n,fill='#334455',font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',14))
 d0.ellipse((155,157,161,163),'#d95038')
 return im
def make(ns):
 im=Image.new('RGB',(1264,316*math.ceil(len(ns)/4)),'white')
 for i,n in enumerate(ns):im.paste(dib(n),(316*(i%4),316*(i//4)))
 im.save(T/'bocetos'/'soleras.png')
if __name__=='__main__':make(sys.argv[1:])
