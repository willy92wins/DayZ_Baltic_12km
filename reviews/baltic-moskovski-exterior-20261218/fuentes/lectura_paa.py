"""Muestras de referencia y contraste independiente frente a los mip reales de ImageToPAA."""
from base_m01 import *
import lectura,lzokay
from road_texture_inputs.consume import dds
def mip(b,nivel=0):
 t,=struct.unpack_from('<H',b)
 assert t in (0xff01,0xff05),hex(t)
 p=2
 while b[p:p+4]==b'GGAT':
  h,=struct.unpack_from('<I',b,p+8)
  p+=h+12
 assert b[p:p+2]==b'\0\0'
 p+=2
 sizes=[];mat=None
 while b[p:p+4]!=b'\0\0\0\0':
  w,h=struct.unpack_from('<HH',b,p)
  sz=int.from_bytes(b[p+4:p+7],'little');p+=7
  z=w>=32768;w&=32767
  assert max(w,h)<=8192 and w*h>0 and p+sz<=len(b)
  if sizes:assert (w,h)==tuple(max(1,a//2)for a in sizes[-1])
  if len(sizes)==nivel:
   raw=b[p:p+sz]
   total=((w+3)//4)*((h+3)//4)*(8 if t==0xff01 else 16)
   if z:raw=lzokay.decompress(raw,total)
   assert len(raw)==total
   mat=np.array(dds(raw,w,h,t))
  sizes.append([w,h])
  p+=sz
 # ImageToPAA termina en el bloque DXT completo de menor dimensión.
 assert mat is not None and min(sizes[-1])==4 and all(k%4==0 for k in sizes[-1])
 return mat,hex(t),sizes
def muestras():
 tab={}
 for nm in ['station_small_001','station_small_002','rs_win','rail_warehouse_details']:
  for kind in ['_co','_smdi','_nohq']:
   n=nm+kind
   p=DZ/'structures/rail/houses/data'/(n+'.paa')
   b=p.read_bytes()
   ar,t,sizes=mip(b,2)
   vals=ar.reshape(-1,4)
   mean=vals.mean(0).round(2)
   print(n,t,sizes[0],mean,flush=True)
   tab[n]=dict(formato=t,pixeles=sizes[0],mip=sizes[2],media=mean,cuantiles=np.percentile(vals,[5,50,95],axis=0),sha256=code(b))
 save(E/'muestras.json',tab)
if __name__=='__main__':muestras()
