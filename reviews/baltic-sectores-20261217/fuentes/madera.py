from pasarelas import *
def material(path):
 b=(ff.P/path).read_bytes();k=struct.unpack_from('<H',b)[0]
 offs=struct.unpack_from('<16I',b,b.index(b'GGATSFFO')+12)
 for x in offs:
  if x==0:break
  w,h=struct.unpack_from('<HH',b,x);packed=w>32767;w&=32767
  if max(w,h)>512:continue
  l=int.from_bytes(b[x+4:x+7],'little');raw=b[x+7:x+7+l]
  if packed:raw=lzokay.decompress(raw,w*h//(2 if k==0xff01 else 1))
  return dds(raw,w,h,k).convert('RGB')
def referencias():
 tags=[ff.CON,ff.TIES,tablones]+[r'dz\structures\data\wood'+'\\'+n+'_co.paa'for n in ('bridge_wood_planks','wood_planks_brown_old','wood_planks_browndesat','planksold_01','woodboard_01','woodboard_02','woodboard_03','woodboard_04','planksold_02')]
 # Contacto local de diagnóstico de los materiales instalados. Nunca se exportan los mapas fuente.
 out=Image.new('RGB',(960,804),'#1c363c');d=ImageDraw.Draw(out)
 for j,t in enumerate(tags):
  q=material(t);pix=np.array(q);i,k=divmod(j,4)
  q.thumbnail((236,234));out.paste(q,(240*k,268*i))
  rotulo(d,240*k+6,268*i+245,Path(t).stem[:26],'#fffab7',13)
  print(Path(t).stem,pix.shape,np.mean(pix,axis=(0,1)).round().tolist(),np.percentile(np.mean(pix,2),[1,10,90,99]).round())
 out.save(D/'referencia-material.jpg',quality=93)
if __name__=='__main__':referencias()
