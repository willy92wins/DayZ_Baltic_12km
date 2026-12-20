from relectura_x import *
def lam(x,z,r,ids,cat,T,slot,key):
 n=481;step=2*r/(n-1)
 xx,zz=np.meshgrid(x+np.linspace(-r,r,n),z-np.linspace(-r,r,n))
 base=suelo(T,xx,zz)
 w=raster(zonaT("vista",x,z,r),x,z,step,n)
 t,ii=zonaT('gravaV',x,z,r,True)
 arr=np.vstack([t[~np.isin(ii,ids)]]+[cat[i]['gravaV']for i in ids])
 g=raster(arr,x,z,step,n)
 f=np.maximum(g,base);v=np.maximum(w,f)
 a=colores(v,w-f,step,np.median(w[w>f]))
 if slot==1:
  u=(g>base)&(f>=w);a[u]=a[u]*[1,.76,1.]
  for tag in ('rail','firme'):
   obj=zonaT(tag,x,z,r)
   if len(obj):
    m=raster(obj,x,z,step,n)>-50;a[m]=a[m]*.66+[52,4,50]
 im=Image.fromarray(a);d=ImageDraw.Draw(im)
 ij=lambda u,v:((u-x+r)/step,(z+r-v)/step)
 font=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',12)
 if slot==1:
  for u in range(x-r,x+r+1,6):
   d.text(ij(u,z+r),str(u),font=font,fill='black')
   for v0 in range(z-r,z+r+1,6):
    if u==x-r:d.text(ij(u,v0),str(v0),font=font,fill='black')
    ij0=where(u,v0);tags=''.join(k[0].upper()for k in ['humedal','reserva','navegable','apoyos','nucleo','rail','firme']if k in M and M[k][ij0])
    d.text(ij(u,v0),str(round(float(T[ij0]),1))+tags,anchor='mm',font=font,fill='white' if tags else '#25233a')
  kw=next(i for i in read(D/'rutaX.json')if i['id']==key)
  p=ij(*kw['feet'][::2]);b=ij(*kw['target'][::2]);d.line([p,b],'red',width=2);d.ellipse((p[0]-4,p[1]-4,p[0]+4,p[1]+4),fill='red')
 return im
records=[(8226,6696,36,[16821310],'ORET'),(5334,6048,24,[16829719,19395291],'VR1'),(8040,7986,24,[16821152],'LAGE'),(5214,5892,24,[19394389],'VR2')]
def draw(fn,cat,T,rows=records):
 out=Image.new("RGB",(962,481*len(rows)))
 for j,(x,z,r,ids,key)in enumerate(rows):
  for k in (0,1):out.paste(lam(x,z,r,ids,cat,T,k,key),(481*k,481*j))
 out.save(D/(fn+'.png'))
if __name__=='__main__':
 T=np.load(D/'ribazos/relieve.npy')
 lista=catalog('banco3','finos2');cat={i:objnew(i,lista[i]) for _,_,_,ids,_ in records for i in ids}
 draw('vistaX',cat,T)
 print(M.keys())
 for x,z,r,ids,key in records:
  print(key)
  for tag in ['vista','gravaV','rail','firme']:
   t,ii=zonaT(tag,x,z,r,True)
   for i in np.unique(ii):
    u=t[ii==i];print(tag,i,model(i).split('/')[-1],len(u),u.min((0,1)).round(1),u.max((0,1)).round(1))
