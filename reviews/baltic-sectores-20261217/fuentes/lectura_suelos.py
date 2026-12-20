from tallar_sur import *
def pixeles(src,nivel=0):
 kind=int.from_bytes(src[:2],'little')
 ofs=struct.unpack_from('<I',src,src.index(b'GGATSFFO')+12+nivel*4)[0]
 w,h=struct.unpack_from('<HH',src,ofs)
 size=int.from_bytes(src[ofs+4:ofs+7],'little');data=src[ofs+7:ofs+7+size]
 assert kind in (0xff01,0xff05)
 if w>=32768:
  w=w-32768
  data=lzokay.decompress(data,(w*h if kind==0xff05 else w*h//2))
 return np.array(dds(data,w,h,kind))
def estudio():
 t=recurso(rnames[1239])
 print([x.decode('ascii')for x in re.findall(rb'texture\x00([^\x00]+)\x00',t)],flush=True)
 a=re.findall(r'texture="(dz\\[^"]+_co.paa)"',recurso(world+'/streams/data/riberas51_arena.rvmat').decode('ascii'))+ [str(u)for u in (ff.P/'dz/rocks/data/maintextures/terrain').glob('*gravel*_co.paa')]
 b=[x.decode('ascii')for x in re.findall(rb'texture\x00([^\x00]+)\x00',t) if x.lower().endswith(b'_ca.paa')]
 if not b:b=[x.decode('ascii')for x in re.findall(rb'texture\x00([^\x00]+)\x00',t) if '_ca.' in str(x)]
 for f in a+b:
  z=ff.P/f
  if not z.is_file():
   print(f,'ausente');continue
  data=z.read_bytes();c=pixeles(data);rgb=c[:,:,:3];print(f,c.shape, np.mean(rgb,axis=(0,1)).round(2),np.std(rgb,axis=(0,1)).round(2),[c[:,:,3].min(),c[:,:,3].max()]if c.shape[2]>3 else 'NA')
if __name__=='__main__':estudio()
