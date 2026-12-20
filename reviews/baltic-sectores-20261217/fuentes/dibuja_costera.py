from ribera_costera import *
lugares=[[3144,7410],[4173,8949],[4299,5997],[3273,7383],[3466,7238],[3009,7245],[2739,8553],[4197,8991],[4201,9003]]
def indice(q):return np.array([int(q[1]//6),int(q[0]//6)])
def tierra(t,q):
 a,b=q[...,0]/6.,2047.-q[...,1]/6.
 i,j=np.floor(a).astype('i'),np.floor(b).astype('i')
 fx=a-i;fy=b-j
 return t[j,i]*(1-np.maximum(fx,fy))+t[j+1,i+1]*np.minimum(fx,fy)+t[j,i+1]*np.maximum(fx-fy,0.)+t[j+1,i]*np.maximum(fy-fx,0.)
def esquema(x,fin,lugares,nombre='inicial',agua=.75,ancho=327,long=46.,marcas=True,df=3):
 t=x['t'];ok=x['seguro'] & ~x['vegetacion']
 h=ancho;alto=(len(lugares)+df-1)//df
 total=Image.new('RGB',(df*(h+1),alto*(h+1)),(247,243,235))
 f=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',14)
 for no,c in enumerate(lugares):
  s=np.linspace(-long/2,long/2,h)
  q=np.stack(np.meshgrid(s,-s),-1)+c;v=tierra(t,q);a=tierra(fin,q)
  label=agua
  gi,gj=cel(q.reshape(-1,2))
  z=x['humedal'][gi,gj].reshape(h,h)
  rgb=np.clip(np.where((a<label)[:,:,None],[74,142,162],[210.,188.,132.])+np.clip((a-label)*60.,-52.,20.)[:,:,None],0,255)
  rgb[(a>=label)&(v<label)]=[233,105,66];rgb[(a<label)&(v>=label)]=[47,222,215]
  if marcas:rgb[z]=.64*rgb[z]+.36*np.array([73,114,41])
  rgb[abs(a-label)<.0025]=245
  im=Image.fromarray(np.uint8(rgb));d=ImageDraw.Draw(im)
  if marcas:
   for b in np.unique(gi*2048+gj):
    p=mundo(np.array([b]))[0]
    pos=(p-c)*[1,-1]/long*(h-1)+(h-1)/2.
    if min(pos)<4 or max(pos)>h-5:continue
    pt=tuple(pos)
    if ok.flat[b]:d.ellipse([pos[0]-3.4,pos[1]-3.4,pos[0]+3.4,pos[1]+3.4],'white','#242225')
    elif x['seguro'].flat[b]:d.ellipse([pos[0]-2.9,pos[1]-2.9,pos[0]+2.9,pos[1]+2.9],'#1b4a32','#d3cda9')
    else:d.ellipse([pos[0]-1.7,pos[1]-1.7,pos[0]+1.7,pos[1]+1.7],'#4a423d')
  d.rounded_rectangle((5,5,111,30),4,fill='#232e2e')
  d.text((12,8),f'{c[0]}   {c[1]}',font=f,fill='white')
  total.paste(im,((no%df)*(h+1),(no//df)*(h+1)))
 total.save(WRK/(nombre+'.png'))
if __name__=='__main__':
 x=cargar();esquema(x,x['t'],lugares)
