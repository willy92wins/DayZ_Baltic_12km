from pathlib import Path
import os,sys,struct,subprocess
import numpy as np

HERE=Path(__file__).resolve().parent
OUT=HERE.parent
BOX=OUT/'tmp'
CACHE=BOX/'cache'
SRC=OUT/'Fuente/blt_once_gr01'
PRE='blt_once_gr01'
TOOLS=Path(os.environ.get('DAYZ_TOOLS','C:/Program Files (x86)/Steam/steamapps/common/DayZ Tools/Bin'))
ROOT=Path(os.environ['DAYZ_PROJECT'])
LIB=Path(os.environ['DAYZ_READERS'])
sys.path.insert(0,str(LIB))
DATA='dz/structures/data/'
roles={'hierro':('metal/metal_grey_rusty',.65),'madera':('wood/planksold_02',1.9),'pintura':('metal/metal_green_paint',.65),'estria':('metal/metal_treadplate_green',1.9),'tablero':('',1.),'esfera':('',1.)}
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

def prepare():
 from acero import previews,rvmat
 from arte import originales
 originales(OUT/'Arte')
 CACHE.mkdir(parents=True,exist_ok=True)
 previews(ROOT,CACHE,paa)
 paa(ROOT/'dz/structures/data/rail_warehouse_gravel_co.paa').save(CACHE/'patio.png')
 for k,(stem,size) in roles.items():
  tex,mat=routes(k)
  if stem:
   im=paa(ROOT/tex);im.thumbnail((1024,1024));im.save(CACHE/(k+'.png'))
  else:
   import shutil
   path=OUT/'Arte'/(k+'_co.png')
   shutil.copyfile(path,CACHE/(k+'.png'))
   native([TOOLS/'ImageToPAA/ImageToPAA.exe',path,SRC/(k+'_co.paa')])
  no=DATA+stem+'_nohq.paa' if stem else ''
  if not stem or not (ROOT/no).is_file():no='#(argb,8,8,3)color(0.5,0.5,1,1,NOHQ)'
  if k in ('tablero','estria'):
   (SRC/(k+'.rvmat')).write_text(rvmat(k),encoding='ascii')
   continue
  neutral='#(argb,8,8,3)color'
  values=[no,neutral+'(0.5,0.5,0.5,1,DT)',neutral+'(0,0,0,0,MC)',neutral+'(1,1,1,1,AS)',neutral+'(0.6,0.25,0.1,1,SMDI)',neutral+'(0.3,1,0.9,1,CO)',r'dz\data\data\env_land_co.paa']
  assert (ROOT/values[-1]).exists()
  body='ambient[]={1,1,1,1}; diffuse[]={1,1,1,1}; forcedDiffuse[]={0,0,0,0}; emmisive[]={0,0,0,1}; specular[]={0.23,0.23,0.23,1}; specularPower=40; PixelShaderID="Super"; VertexShaderID="Super";\n'
  for i,t in enumerate(values,1):body+='class Stage%d {texture="%s"; uvSource="%s";};\n'%(i,t.replace('/','\\'),'tex' if i<=5 else 'none')
  (SRC/(k+'.rvmat')).write_text(body,encoding='ascii')

if __name__=='__main__':prepare()
