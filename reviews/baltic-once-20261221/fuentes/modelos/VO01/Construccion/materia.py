from pathlib import Path
import os,sys,struct,subprocess
import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE.parent
BOX=OUT.parent
CACHE=BOX/'cache'
SRC=OUT/'Fuente/blt_once_vo01'
PRE='blt_once_vo01'
TOOLS=Path(os.environ.get('DAYZ_TOOLS','C:/Program Files (x86)/Steam/steamapps/common/DayZ Tools/Bin'))
ROOT=Path(os.environ['DAYZ_PROJECT'])
LIB=Path(os.environ['DAYZ_READERS'])
sys.path.insert(0,str(LIB))
DATA='dz/structures/data/'
roles={'cal':('plaster/plaster_4x4_white_old',4.8),'azul':('plaster/plaster_blue',3.3),'gres':('floor/tiles/tiles_checker_grey',2.4),'ladrillo':('brick_red_old_01',2.4),'zinc':('metal/metal_plates3',4.5),'madera':('wood/planksold_02',2.5),'hierro':('metal/metal_grey_rusty',1.8),'hoja':('',1.),'acero':('',1.8),'pintura':('',2.5),'placa':('',1.),'vidrio':('',1.)}
def routes(k):
 stem=roles[k][0]
 tex=DATA+stem+'_co.paa' if stem else PRE+'/'+k+('_ca' if k=='vidrio' else '_co')+'.paa'
 if k=='cierre':mat=DATA+'metal/metal_rollup.rvmat'
 else:mat=PRE+'/'+k+'.rvmat'
 return tex.replace('/','\\'),mat.replace('/','\\')
def native(cmd):
 subprocess.run([str(x) for x in cmd],cwd=BOX,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
def paa(p):
 from PIL import Image
 from lzo_decompress import decompress_lzo
 b=p.read_bytes();typ=struct.unpack_from('<H',b)[0];i=2
 while b[i:i+4]==b'GGAT':i+=12+struct.unpack_from('<I',b,i+8)[0]
 i+=2
 w,h=struct.unpack_from('<HH',b,i);sz=int.from_bytes(b[i+4:i+7],'little');d=b[i+7:i+7+sz]
 enc=w&32768;w&=32767
 mode={0xff01:1,0xff05:3}[typ]
 if enc:d=decompress_lzo(d,0,((w+3)//4)*((h+3)//4)*(8 if mode==1 else 16),True)[0]
 return Image.frombytes('RGBA',(w,h),bytes(d),'bcn',(mode,'DXT1' if mode==1 else 'DXT5'))
def prepare(only=None):
 from PIL import Image,ImageDraw,ImageFont
 CACHE.mkdir(exist_ok=True);SRC.mkdir(parents=True,exist_ok=True)
 rng=np.random.default_rng(1284)
 for k,(stem,sz) in roles.items():
  if only and k not in only:continue
  tex,mat=routes(k)
  if stem:
   im=paa(ROOT/tex)
   im.thumbnail((1024,1024));im.save(CACHE/(k+'.png'))
  else:
   n=1024 if k in ('placa','hoja') else 256
   tint={'lona':(193,184,158),'hoja':(210,205,172),'acero':(150,152,146),'pintura':(180,173,153),'aro':(183,71,35),'cordel':(138,116,79),'placa':(212,202,163),'vidrio':(132,166,165)}[k]
   a=rng.normal(0,7,(n,n))+np.asarray(Image.fromarray(rng.integers(10,110,(16,16),dtype='uint8')).resize((n,n),Image.Resampling.BICUBIC))*0.22-13
   if k=='cordel':a+=10*np.cos(np.indices((n,n)).sum(0)*.24)
   grain=np.array(tint)+a[:,:,None]
   yy,xx=np.indices((n,n))
   if k in ('aro','lona','pintura','vidrio'):
    patches=np.asarray(Image.fromarray(rng.integers(0,255,(28,20),dtype='uint8')).resize((n,n),Image.Resampling.BICUBIC)).astype(float)+rng.normal(0,26,(n,n))
    fade=np.clip((patches-163)/90,0,1)[:,:,None]
    target=np.array((109,99,81) if k!='aro' else (149,119,90))
    grain=grain*(1-fade*.80)+target*fade*.80
    if k=='lona':grain+=3*(np.cos(xx*2.7)+np.cos(yy*2.7))[:,:,None]
   im=Image.fromarray(np.uint8(np.clip(grain,0,255)))
   if k=='placa':
    im=im.resize((1024,512));d=ImageDraw.Draw(im);font='C:/Windows/Fonts/arialbd.ttf'
    for pos,txt,size in [(120,'ВОЛОСОВО',70),(325,'МОЛОКО',185)]:d.text((512,pos),txt,anchor='mm',font=ImageFont.truetype(font,size),fill=(54,85,101))
    d.rounded_rectangle((15,15,1009,497),radius=10,outline=(91,80,62),width=7)
    for x in [36,988]:
     for y in [36,476]:d.ellipse((x-8,y-8,x+8,y+8),fill=(68,59,48))
    for j in range(940):x,y=rng.integers([0,0],[1024,512]);d.line((x,y,x+rng.integers(1,8),y+1),fill=(152,137,106))
   if k=='hoja':
    im=im.resize((512,704));d=ImageDraw.Draw(im)
    f=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',33);fs=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',18)
    d.text((26,62),'ПРИЁМ МОЛОКА',font=f,fill=(57,65,57));d.text((30,116),'Дата       Хозяйство                 Литры',font=fs,fill=(56,65,58))
    for j in range(14):
     y=154+34*j;d.line((26,y,486,y),fill=(106,111,101),width=2)
     if j<9:d.text((35,y+5),str(12+j//2)+'.09',font=fs,fill=(59,69,105));d.text((184,y+5),['Заря','Ручьи','Лесное'][j%3],font=fs,fill=(59,69,105));d.text((400,y+4),str((312+17*j)%505),font=fs,fill=(59,69,105))
    for x in (26,147,368,486):d.line((x,145,x,598),fill=(104,106,95),width=2)
   if k=='hoja':im=im.resize((512,1024),Image.Resampling.LANCZOS)
   if k=='vidrio':im=im.convert('RGBA');im.putalpha(Image.fromarray(np.uint8(38+np.clip((patches-119)*.4,0,45))))
   dest=OUT/'Arte'/(Path(tex).stem+'.png');im.save(dest);im.save(CACHE/(k+'.png'))
   native([TOOLS/'ImageToPAA/ImageToPAA.exe',dest,SRC/Path(tex).name])
  if k=='cierre':assert (ROOT/mat).exists();continue
  no=DATA+stem+'_nohq.paa' if stem else ''
  if not stem or not (ROOT/no).is_file():no='#(argb,8,8,3)color(0.5,0.5,1,1,NOHQ)'
  neutral='#(argb,8,8,3)color'
  values=[no,neutral+'(0.5,0.5,0.5,1,DT)',neutral+'(0,0,0,0,MC)',neutral+'(1,1,1,1,AS)',neutral+'(0.6,0.25,0.1,1,SMDI)',neutral+'(0.3,1,0.9,1,CO)',r'dz\data\data\env_land_co.paa']
  assert (ROOT/values[-1]).exists()
  body='ambient[]={1,1,1,1}; diffuse[]={1,1,1,1}; forcedDiffuse[]={0,0,0,0}; emmisive[]={0,0,0,1}; specular[]={0.23,0.23,0.23,1}; specularPower=40; PixelShaderID="Super"; VertexShaderID="Super";\n'
  for i,t in enumerate(values,1):body+='class Stage%d {texture="%s"; uvSource="%s";};\n'%(i,t.replace('/','\\'),'tex' if i<=5 else 'none')
  (SRC/(k+'.rvmat')).write_text(body,encoding='ascii')
if __name__=='__main__':prepare()



