from atlas import *
import numpy as np
from statistics import median
# Valores digitales de JPEG intactos, no exposición física ni color lineal.
def image(f):
 with Image.open(f)as im:
  assert im.size==(1600,900)and im.format=='JPEG'and im.mode=='RGB'
  return np.asarray(im).astype('float32')
def window(a,r):
 x,y,u,v=r
 return a[y:v,x:u]
def lum(a):
 return a[:,:,0]*.2126+a[:,:,1]*.7152+a[:,:,2]*.0722
def quant(a):
 return [round(float(s),2)for s in np.percentile(a,[10,50,90])]
def measure(path):
 a=image(path);y=lum(a)
 # Dos franjas fijas a cada lado de la junta en la toma del Vruda.
 rois=dict(talud=[1420,474,1575,497],grava=[1420,524,1575,554],verde_control=[760,348,860,395],agua_control=[885,526,1035,544],bosque_control=[888,242,1040,297],cercana_superior=[1010,605,1070,633],cercana_inferior=[1010,702,1070,730],borde_izq=[549,830,602,886],borde_der=[622,830,675,886])
 regions={k:dict(xyxy=r,lum=quant(window(y,r)),rgb=[round(float(m),1)for m in np.median(window(a,r),axis=(0,1))])for k,r in rois.items()}
 diff=regions['grava']['lum'][1]-regions['talud']['lum'][1]
 # Salto máximo entre ventanas separadas 10 px, mediana por columnas en la banda.
 def jump(b):
  z=np.stack([np.median(b[i:i+7],axis=0)for i in range(len(b)-6)])
  return quant(np.max(np.abs(z[10:]-z[:-10]),axis=0))
 leaps=jump(window(y,[1420,474,1575,554]))
 bottom=jump(window(y,[560,832,674,883]).T)
 return dict(sha=sha(path),regiones=regions,diferencia=round(diff,2),salto_10px=leaps,esquina=bottom)
def azul(path):
 a=image(path)
 b=window(a,[790,405,885,490])
 k=(b[:,:,2]-b[:,:,0]>29.)&(b[:,:,2]-b[:,:,1]>10.)&(b[:,:,2]>106)
 my,mx=np.nonzero(k)
 rect=None if not len(mx)else [int(mx.min())+790,int(my.min())+405,int(mx.max())+790,int(my.max())+405]
 return dict(sha=sha(path),n=len(mx),rect=rect,centro=[round(float(s),1)for s in np.median(a[439:448,831:840],axis=(0,1))])
def main(letters):
 a=read(old/'indice.json')
 pic={k:[old/f['file']for t in a['items']if t['id']==k for f in t['frames']] for k in ('VR1','TPUENTE')}
 for l in letters:
  f,v=source(l)
  for k in pic:
   if k in f:pic[k].insert(0,Path(f[k]['path']))
 result={'VR1':{},'TPUENTE':{}}
 for p in pic['VR1']:
  t=measure(p);result['VR1'][p.name]=t
  print(p.name,t['diferencia'],t['salto_10px'],t['esquina'],[q['lum'][1]for q in t['regiones'].values()])
 for p in pic['TPUENTE']:
  t=azul(p);result['TPUENTE'][p.name]=t
  print(p.name,t['n'],t['rect'],t['centro'])
 dst=D/letters[-1] if letters else D
 put(dst/'analisis_luz.json',enc(result))
if __name__=='__main__':main(sys.argv[1:])
