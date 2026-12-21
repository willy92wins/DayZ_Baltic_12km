from pathlib import Path

import os,subprocess

SRC=Path(__file__).resolve().parent

OUT=SRC.parent

BOX=OUT.parent

PRE='blt_once_si01'

MOD=OUT/'Fuente'/PRE

DZ=Path(os.environ['DZ_ROOT'])

TOOLS=Path('C:/Program Files (x86)/Steam/steamapps/common/DayZ Tools/Bin')

# base de ruta, sufijo alfa, metros de repetición

def pair(k):

 base,suf,scale=MAT[k]

 local='/' not in base

 prefix=PRE if local else 'dz'

 tex=f'{prefix}/{base}_{suf}.paa'

 mat=f'dz/{base}.rvmat' if (DZ/(base+'.rvmat')).exists() else ''

 return tex.replace('/','\\'),mat.replace('/','\\')

def raster(k):

 base,suf,_=MAT[k]

 return (OUT/'Fuentes'/'Arte'/(base+'_'+suf+'.png') if '/' not in base else BOX/'cache'/(Path(base).name+'.png'))

MAT={
 'cubierta':('structures/data/roof/roof_bitumen','co',2.5),
 'cal':('cal','co',.08),'cafe':('cafe','co',.08),'mortero':('mortero','co',.27),
 'estuco':('structures/data/plaster/plasterwhite_old2','co',3.3),
 'hierro':('structures/data/metal/metal_green_paint','co',1.8),
 'vidrio':('structures/data/windows/glass','ca',1.8),
 'chapa':('structures/data/metal_plates_old','co',2.4),
 'madera':('structures/data/wood/wood_plank_old','co',1.8),
 'baldosa':('structures/data/floor/floor_white_generalstore','co',3.04),'terrazo':('terrazo','co',.79),'mosaico':('mosaico','co',.82),
 'azulejo':('azulejo','co',1.18),'cromo':('structures/data/metal/metal_plate_bare','co',1.32),
 'porcelana':('porcelana','co',.26),'lino':('lino','co',.34),
 'asiento':('structures/data/wood/wood_brown','co',.91),'goma':('goma','co',.22),
 'reloj':('reloj','co',.15),'carta':('carta','co',1)
}
def prepare(solo_vanilla=False):
 from PIL import Image,ImageDraw,ImageFont
 import numpy as np
 MOD.mkdir(exist_ok=True,parents=True)
 for k,(base,suf,scale) in MAT.items():
  if solo_vanilla and '/' not in base:continue
  tgt=raster(k);tgt.parent.mkdir(parents=True,exist_ok=True)
  if '/' in base:
   a,b=DZ/(base+'_'+suf+'.paa'),tgt
  else:
   a,b=tgt,MOD/(base+'_'+suf+'.paa')
  assert a.is_file(),a
  subprocess.run([TOOLS/'ImageToPAA/ImageToPAA.exe',a,b],cwd=BOX,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
  assert b.stat().st_size>100
if __name__=='__main__':
 import sys
 prepare('--vista' in sys.argv)
