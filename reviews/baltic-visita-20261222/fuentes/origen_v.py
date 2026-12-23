from base_v import *
import paquete_o as pkg,paquete20 as pack
PBO=pkg.PBO;WRP=pkg.WRP;WORLD=pkg.WORLD
def original(n):
 assert n in M['archivos']and n==Path(n).name
 return T/'base'/n
def recuperar():
 z=B/M['fichero'];assert sha(z)==MP
 with zipfile.ZipFile(z)as reader:
  assert reader.namelist()==[pack.RUTA+n for n in M['archivos']]
  for n,pin in M['archivos'].items():
   f=original(n);assert f.resolve()==f and f.parent==T/'base'
   if not f.exists():
    with reader.open(pack.RUTA+n)as a,f.open('xb')as b:shutil.copyfileobj(a,b,1024*1024)
   assert sha(f)==pin,f
 print('PBO de partida leídos',len(M['archivos']))
def mapa():
 f=original(PBO)
 assert sha(f)==M['archivos'][PBO]
 wrp=T/'mapa'/WRP;prev=read(E/'bidones.json')
 assert prev['entrada']==M['mundo']and prev['salida']==sha(wrp)
 h,t,a=pack.table(f)
 assert t[WRP].size==wrp.stat().st_size==M['terreno']['bytes'] and pack.cabecera(h,t,{WRP:wrp},{})==h
 out=T/'mapa'/PBO
 assert out.resolve()==out
 if not out.exists():
  with f.open('rb') as fb,out.open('xb') as g:
   trailer=hashlib.sha1()
   def copiar(n,origen):
    for bloque in pack.bloques(origen,n):
     trailer.update(bloque);g.write(bloque)
   copiar(t[WRP].offset,fb)
   assert code(fb.read(t[WRP].size))==M['mundo']
   with wrp.open('rb')as nuevo:copiar(t[WRP].size,nuevo)
   copiar(f.stat().st_size-21-fb.tell(),fb)
   assert len(fb.read())==21
   g.write(b'\0'+trailer.digest())
 info=dict(archivo=PBO,antes=M['archivos'][PBO],ahora=sha(out),modelo=sha(wrp),bytes=out.stat().st_size)
 h2,t2,a2=pack.table(out)
 assert h==h2 and a==a2 and list(t)==list(t2)
 ctrl=read(B/'contenido.json')
 with out.open('rb')as src:
  def exacto(n):
   data=src.read(n);ha.update(data);return data
  ha=hashlib.sha1();assert exacto(len(h2))==h2
  for k,o in t2.items():
   assert src.tell()==o.offset
   pin=sha(wrp) if k==WRP else ctrl[WORLD+'/'+k.replace(chr(92),'/').lower()]
   assert code(exacto(o.size))==pin
   if k==pack.NM:assert pin==M['malla']
  assert src.read()==b'\0'+ha.digest()
 print('Mapa releído',info['ahora'],len(t2),'recursos, solo cambia',WRP,flush=True)
 save(T/'mapa'/'pin.json',info)
if __name__=='__main__':recuperar();mapa()
