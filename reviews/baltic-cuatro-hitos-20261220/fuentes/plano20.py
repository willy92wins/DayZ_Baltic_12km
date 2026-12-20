from campo20 import *
from PIL import Image,ImageDraw,ImageFont
@lru_cache(None)
def fijos():
 p=Path("E:/codex-tmp/baltic-poblamiento-1712/taller/datos/protecciones.npz")
 if (DAT/'protecciones.npz').is_file():p=DAT/'protecciones.npz'
 assert sha(p)=='b30ef7c3ca7371ef7e3a3258d8977307179343f07dc64e012d714470d08ad958'
 with np.load(p)as l:return tuple(np.logical_or.reduce([l[s]for s in bloc.split()])for bloc in ('hum situacion_agua situacion_reserva situacion_navegable situacion_apoyos litoral_wet zonasv_agua zonasv_orillas zonas2_agua','situacion_tren situacion_firme zonas2_tren zonas2_vial'))
def nodos(x,z,r):
 a,b=np.meshgrid(np.arange(math.floor((x-r)/6),math.ceil((x+r)/6)+1),np.arange(math.floor((z-r)/6),math.ceil((z+r)/6)+1))
 return (2047-b.ravel(),a.ravel()),np.stack([a.ravel(),b.ravel()],-1)*6.
def curva(p,d,rr,fil,an=2):
 for part in sh.get_parts(p):
  if isinstance(part,sh.Polygon):
   a=[rr(e) for e in part.exterior.coords]
   d.polygon(a,outline=fil,width=an)
  else:
   a=[rr(e)for e in sh.get_coordinates(part)]
   if len(a)>1:d.line(a,fill=fil,width=an,joint='curve')
def plano(k,r=82,c=830,h=H,ex=(),ons=(),moved={},p=None,f=True,veg=True):
 x,z=CENT[k] if p is None else p
 es=c/(2*r)
 def rr(e):return round(c/2+(e[0]-x)*es),round(c/2+(z-e[-1])*es)
 a,b=np.meshgrid((np.arange(c)-c/2)/es+x,z-(np.arange(c)-c/2)/es)
 t=cot(np.stack([a,b],-1),h)
 low,high=t.min(),t.max(); incr=(t-low)/(high-low)
 grad=np.sum(np.gradient(t),axis=0)*es
 rgb=(np.array([100,127,99])[None,None,:]+incr[...,None]*np.array([112,64,43])[None,None,:]-48*grad[...,None]).clip(0,255)
 if k=='S':rgb[t<1.425]=[59,117,142]
 if k=='G':rgb[(t<2.65)&(a<1180)]=[59,117,142]
 im=Image.fromarray(rgb.astype('uint8'));d=ImageDraw.Draw(im)
 paso=20 if r>=63 else (10 if r>32 else 5)
 font=ImageFont.truetype('C:/Windows/Fonts/consolab.ttf',14)
 def tag(cxy,s,txt='white'):d.text(cxy,s,font=font,fill=txt,stroke_width=1,stroke_fill='#20333a')
 for j in np.arange(int((x-r)//paso+1)*paso,int(x+r),paso):d.line([rr([j,z-r]),rr([j,z+r])],fill='#8a907c');tag((rr([j,z])[0]+1,3),str(j))
 for j in np.arange(int((z-r)//paso+1)*paso,int(z+r),paso):d.line([rr([x-r,j]),rr([x+r,j])],fill='#8a907c');tag((2,rr([x,j])[1]),str(j))
 nf=trozos(k,2*r+130)
 for (nm,pth),clr,w in zip(nf.items(),['#5d3839','#fde293','#d5aa64','#dddddd','#fff8ee','#ffcdf0','#80ecf9'],[2.2,2.4,2.3,5,4,1.3,1.4]):curva(pth,d,rr,clr,round(w*es))
 if veg:
  for row in vecinos(k,r+125):
   if row['model']not in GR:continue
   v=moved.get(int(row['ids']),raiz(row)[::2]);g=GR[row['model']]
   w=max(1,min(4,int(g['radio']*es*.7)));p,q=rr(v)
   if p<0 or q<0 or p>=c or q>=c:continue
   d.ellipse((p-w,q-w,p+w,q+w),fill='#2d5641'if g['copa']>2.6 else'#668451')
 ix,xy=nodos(x,z,r)
 if f:
  for mask,color in zip(fijos(),['#5dbfff','#fc958c']):
   for v in xy[mask[ix]]:
    u,j=rr(v);d.rectangle((u-2,j-2,u+2,j+2),fill=color)
 for geom,cl in ex:curva(geom,d,rr,cl,2)
 for v in xy:
  if 0<rr(v)[0]<c and 0<rr(v)[1]<c and int(v[0])%24==0 and int(v[1])%24==0:tag(rr(v),'%.2f'%cot(v,h),'#f4ecc5')
 for v,lab in ons:tag(rr(v),lab)
 u,j=rr(CENT[k]);d.ellipse((u-4,j-4,u+4,j+4),outline='white',width=2)
 tag((7,c-22),f'{k}   {low:.2f} – {high:.2f} m')
 return im
if __name__=='__main__':
 for k in CENT:plano(k).save(DAT/f'{k}.png')
