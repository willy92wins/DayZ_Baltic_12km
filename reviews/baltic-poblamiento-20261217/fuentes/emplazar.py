from territorio import *
PALETA={'pistas':('#cf923e',3.3),'caminos':('#f5e194',1.65),'tren':('#592445',5),'principales':('#877885',7),'carreteras':('#737272',7)}
VISTAS2={'M':(8600,9920,8860,10200),'B':(5540,7970,5880,8230),'U':(2870,8440,3210,8700),'P':(3020,8660,3350,8910)}
def rotulo(d,q,t,s=12,fill='#171d28'):
 d.text(q,t,font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',s),anchor='mm',fill=fill,stroke_width=2,stroke_fill='#fffcf0')
def campo(k,v=None,esc=4,plantas=True):
 x0,z0,x1,z1=v or VISTAS2[k]
 def pix(p):return (np.asarray(p)-[x0,z1])*[esc,-esc]+[30,22]
 def xy(p):return pix(p).ravel().tolist()
 a,b=np.arange(x0-30/esc,x1+34/esc,1/esc),np.arange(z1+22/esc,z0-25/esc,-1/esc)
 x,z=np.meshgrid(a,b)
 h=suelo(np.stack([x,z],-1))
 diff=np.stack(np.gradient(h,1/esc),-1)
 rgb=np.array([235,228,203])+np.clip((h-np.median(h))[...,None],-3,3)*[4,5,8]
 rgb-=np.clip(np.linalg.norm(diff,axis=-1)[...,None],0,.22)*[120,390,330]
 rgb-=np.clip(diff[...,1,None]+.4*diff[...,0,None],-.2,.2)*90.
 rgb[(h*2%1)<np.clip(np.linalg.norm(diff,axis=-1)/esc*2,.002,.2)]*=[.82,.81,.82]
 rgb[h<1.6]=[158,189,180];rgb[h<.85]=[64,139,166]
 im=Image.fromarray(np.uint8(rgb.clip(0,255)));d=ImageDraw.Draw(im)
 p,r,l=plano()
 box=sh.box(x0-7,z0-7,x1+7,z1+7)
 if plantas:
  a=pl('U'if k=='P'else k)
  for q,m,row in zip(a['raiz'][a['veg']],a['o']['model'][a['veg']],a['o'][a['veg']]):
   q=q[::2]
   if min(q-[x0-10,z0-10])<0 or max(q-[x1+10,z1+10])>0:continue
   f=flora()[m]
   c={'matorral':'#a0af77','frondosa':'#648e57','conifera':'#377669','carrizo':'#9e9857','tronco':'#735052'}[f['tipo']]
   x2,y2=pix(q);u=np.clip(f['copa']*.48,1,4.5)*esc
   d.ellipse((x2-u,y2-u,x2+u,y2+u),fill=c);d.ellipse((x2-1,y2-1,x2+1,y2+1),fill='#273739')
 for t,(color,wid) in PALETA.items():
  for j,ps in enumerate(r[t]):
   line=sh.LineString(ps)
   if not sh.intersects(line,box):continue
   d.line(xy(ps),color,round(wid*esc),joint='curve')
   if t=='tren':d.line(xy(ps),'#ffb28e',round(2.5*esc),joint='curve')
   if t=='pistas':d.line(xy(ps),'#ffde91',1,joint='curve')
 for val in p['llegadas'].values(): d.line(xy(val['p']),'#c02444',2,joint='curve')
 for val in l['puntos'].values():
  d.line(xy([*val['plano'],val['agua'],val['fin']]),'#0080df',3)
 for i in range(math.ceil(x0/20)*20,x1+1,20):
  d.line(xy([[i,z0],[i,z1]]),'#a4a393')
  for j in [z0-2,z1+2]:rotulo(d,xy([i,j]),str(i))
 for j in range(math.ceil(z0/20)*20,z1+1,20):
  d.line(xy([[x0,j],[x1,j]]),'#a4a393')
  for i in [x0-3.5,x1+3.5]:rotulo(d,xy([i,j]),str(j))
 for i in range(math.ceil(x0/20)*20,x1+1,20):
  for j in range(math.ceil(z0/20)*20,z1+1,20):
   if suelo([i,j])>.85:rotulo(d,xy([i,j]),'%.1f'%suelo([i,j]),10,'#875c45')
 return im,d,xy
if __name__=='__main__':
 for k in 'MBUP':
  im,_,_=campo(k)
  im.save(TMP/(k+'.png'))
