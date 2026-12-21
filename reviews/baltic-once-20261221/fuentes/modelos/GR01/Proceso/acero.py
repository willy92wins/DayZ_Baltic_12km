"""Materiales vanilla y ajustes compartidos por el PBO y el editable."""
from pathlib import Path
import numpy as np
TREAD='dz/structures/data/metal/metal_treadplate_green'
DETAIL='dz/data/data/metal_detail_dt.paa'
# Longitud física de una repetición de la plancha estampada y del grano superficial.
PITCH=1.48
GRAIN=.76
def rvmat(k):
 def stage(i,path,scale=None):
  matrix=''
  if scale:
   a,b=scale
   matrix=f'class uvTransform {{aside[]={{{a:.8f},0,0}}; up[]={{0,{b:.8f},0}}; dir[]={{0,0,0}}; pos[]={{0,0,0}};}};'
  return f'class Stage{i} {{texture="{path.replace("/",chr(92))}"; uvSource="tex"; {matrix}}};\n'
 isdeck=k=='tablero'
 uv=(10/PITCH,3.2/PITCH) if isdeck else (1,1)
 base='1,1,1' if isdeck else '.46,.40,.34'
 spec='.105,.10,.09' if isdeck else '.075,.07,.06'
 body=f'ambient[]={{{base},1}}; diffuse[]={{{base},1}}; forcedDiffuse[]={{0,0,0,0}}; emmisive[]={{0,0,0,1}}; specular[]={{{spec},1}}; specularPower=24; PixelShaderID="Super"; VertexShaderID="Super";\n'
 body+=stage(1,TREAD+'_nohq.paa',uv)
 body+=stage(2,DETAIL,(10/GRAIN,3.2/GRAIN) if isdeck else (2.,2.))
 body+=stage(3,'#(argb,8,8,3)color(0,0,0,0,MC)')
 body+=stage(4,'#(rgb,8,8,3)color(1,1,1,1,AS)')
 body+=stage(5,TREAD+'_dtsmdi.paa',uv)
 body+=stage(6,'#(ai,32,128,1)fresnel(1.48,0.12)')
 return body+stage(7,'dz/data/data/env_land_co.paa')
def previews(root,cache,read_paa):
 from PIL import Image
 cache.mkdir(exist_ok=True,parents=True)
 normal=read_paa(root/(TREAD+'_nohq.paa')).convert('RGBA')
 # DXT5 NOHQ encodes X in alpha, Y in green, Z in blue.
 r,g,b,a=normal.split()
 Image.merge('RGB',(a,g.point(lambda v:255-v),b)).save(cache/'relieve_vanilla.png')
 read_paa(root/DETAIL).convert('RGB').save(cache/'detalle_vanilla.png')
 read_paa(root/(TREAD+'_dtsmdi.paa')).convert('RGB').save(cache/'brillo_vanilla.png')

