from lectura import *
from PIL import Image,ImageDraw,ImageFont
pts=[(7440,9816),(8046,7980),(7986,90),(8010,8928),(11250,8352),(9036,7944),(2658,480),(5418,1938),(7506,6534),(8208,6690),(11100,8736),(2466,6948),(11262,3558),(7422,6792),(8880,8832),(10098,8532)]
def colores(f,dep,st,ref):
 y,x=np.gradient(f,st)
 d=np.clip((.65*x+.5*y+.85)/np.sqrt(1+x*x+y*y),-.6,1.15)[...,None]
 dry=np.clip((f-ref)/6.,0,1)[...,None]
 c=(1-dry)*np.array([201.,180.,128.])+dry*np.array([110.,143.,95.])
 c=np.where((dep>0)[...,None],np.array([78.,158.,178.])-np.clip(dep,0,1)[...,None]*[53.,63.,46.],c)
 lines=np.abs((f+.5) % 1.-.5);m=np.where((dep<=0)&(np.hypot(y,x)>.1),np.clip(1.-lines/np.clip(np.hypot(y,x)*st,.001,.36),0,1),0)
 return np.clip(c*(.66+.44*d-.18*m[...,None]),0,255).astype(np.uint8)
def grupo(coords,nombre,r=44,n=318,cols=4,T=G0):
 tab=np.full((((len(coords)+cols-1)//cols)*(n+28),cols*(n+3),3),239,'u1')
 for j,(x,z) in enumerate(coords):
  a,w,b=relieve(x,z,r,n,T)
  f=np.maximum(a,b);v=np.maximum(w,f);dep=w-f;wet=(dep>0)
  ref=np.median(w[wet]) if wet.any()else np.percentile(f,15)
  p,q=(j//cols)*(n+28)+26,(j%cols)*(n+3);tab[p:p+n,q:q+n]=colores(v,dep,r*2/(n-1),ref)
  print(x,z,'agua',np.round([ref,wet.mean(),v.max()-ref],2))
 im=Image.fromarray(tab);g=ImageDraw.Draw(im);font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',16)
 for j,(x,z) in enumerate(coords):g.text(((j%cols)*(n+3)+6,(j//cols)*(n+28)+1),f'{x} / {z}',fill=(35,59,68),font=font)
 im.save(D/(nombre+'.png'))
if __name__=='__main__':grupo(pts,'laderas')
