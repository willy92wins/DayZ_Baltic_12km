from curvas import *
roads=dbs[1]
import base64
def png(im):
 b=io.BytesIO();im.save(b,format='PNG');return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode('ascii')
def plan(db,h,x,z,r,n=852):
 m,w,b=scene(db,h,x,z,r,n);height=np.maximum(m,b)
 step=2*r/(n-1)
 dy,dx=np.gradient(height,step);lite=(.57*dy+.48*dx+.64)/np.sqrt(1+dx*dx+dy*dy)
 d=nd.gaussian_filter(height,4.7/step)-height
 shade=np.clip(.995+.59*(lite-.64)-.094*np.clip(d,-.8,1.3),.51,1.26)
 scale=np.clip((height-2.42)*.35,0,1)
 base=np.array([209,205,158])[None,None,:]-scale[:,:,None]*[52,26,29]
 dusk=.029*np.exp(-((np.sin(height*np.pi)/.116)**2))
 col=np.where((b>m)[:,:,None],[220,197,160],base)*(shade-dusk)[:,:,None]
 dep=w-height;water=np.clip(dep/.63,.0,1.)**.72
 col=np.where((dep>.001)[:,:,None],np.array([107,207,189])-water[:,:,None]*[100,112,80],col)
 im=Image.fromarray(np.clip(col,0,255).astype('u1'))
 draw=ImageDraw.Draw(im,'RGBA')
 for t in roads.local('rail',x,z,r):
  draw.polygon([((u-x)/step+(n-1)/2,(z-v)/step+(n-1)/2) for u,_,v in t],fill=(77,66,54,198))
 return im

def show(k,g,x,z,r,n=535,db=dbs[1],info=False):
 im=plan(db,g,x,z,r,n)
 if not info:return im
 d=ImageDraw.Draw(im,'RGBA')
 tr=lambda X,Z:((n-1)*(.5+(X-x)/(2*r)),(n-1)*(.5-(Z-z)/(2*r)))
 for X in np.arange(int((x-r)//6)*6,x+r,6,dtype=int):
  for Z in np.arange(int((z-r)//6)*6,z+r,6,dtype=int):
   a,b=tr(X,Z);p=where(X,Z)
   if freeze[p]:d.rectangle((a-5,b-5,a+5,b+5),fill=(160,22,22,160))
   d.text((a,b),str(round(float(g[p])*100)),fill='black' if not freeze[p] else '#8d0032',font=imgfont(10,True),anchor='mm')
 for tx,y,tz in near(wood,x,z,r):
  a,b=tr(tx,tz);d.ellipse((a-2,b-2,a+2,b+2),fill='#aa3911')
 return im
spots={'LE':[(5674,5383,21),(5651,5402,21)],'SA':[(5937,4528,20),(6036,4501,22),(6124,4426,21)]}
def enfocar(k,g,tag='prueba',n=392):
 sheet=Image.new('RGB',(n*len(spots[k]),2*n))
 for i,(x,z,r) in enumerate(spots[k]):
  sheet.paste(show(k,grid,x,z,r,n),(n*i,0));sheet.paste(show(k,g,x,z,r,n,info=True),(n*i,n))
 sheet.save(P/(k+tag+'.png'))
if __name__=='__main__':
 for k in ('LE','SA'):enfocar(k,np.load(P/(k+'1.npy')))
