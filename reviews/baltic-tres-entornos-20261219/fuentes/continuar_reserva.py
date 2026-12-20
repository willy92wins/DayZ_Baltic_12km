"""Recuperación independiente de la parte válida del archivo TAR. No elimina fuentes."""
from conservar_terreno import *
from compactar_reserva import nueva
prefijo=root/'Terreno-prefijo.xz'
corte=root/'Terreno-interrumpido.json'
def firma(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def cabecera(n,size,mtime):
 i=tarfile.TarInfo(n)
 i.size=size;i.mode=0o644;i.mtime=mtime
 return i.tobuf(format=tarfile.USTAR_FORMAT)
def meta(n,r):return cabecera(n,r['bytes'],int(r['mtime']/1e9))
def anota(r,pin,h):
 assert not pin or pin==h
 return dict(bytes=r['bytes'],sha256=h,mtime=r['mtime'],id=str(r['id']),pin=pin,concuerda=pin==h if pin else None)
def pref():
 assert valid(root)and root.parent==a
 assert regular(prefijo).st_size==498006840 and regular(archivo).st_size==5062772168
 assert load(corte)['estado']=='INCOMPLETO'
 completo={}
 span=0
 result={}
 with lzma.open(prefijo,'rb')as f:
  for i,(_,n,r,pin) in enumerate(entradas()):
   cab=meta(n,r)
   head=f.read(512)
   assert cab.startswith(head),('Cabecera',n)
   h=hashlib.sha256()
   if len(head)==512:
    pendientes=r['bytes']
    while pendientes:
     bloque=f.read(min(1<<20,pendientes))
     if not bloque:break
     h.update(bloque);pendientes-=len(bloque)
    usados=r['bytes']-pendientes
   else:usados=0
   final=(-r['bytes'])%512
   pad=f.read(final) if usados==r['bytes'] else b''
   assert not any(pad)
   span+=len(head)+usados+len(pad)
   if len(head)==512 and usados==r['bytes']and len(pad)==final:
    completo[n]=anota(r,pin,h.hexdigest())
   else:
    assert not f.read(1)
    result=dict(nombre=n,cab=len(head),usados=usados,pad=len(pad),parcial=h.hexdigest())
    break
 assert len(completo)>=80 and len(completo)<98 and result
 result.update(completos=completo,sha256=firma(prefijo),longitud=span,comprimido=prefijo.stat().st_size,informe=firma(corte))
 save(e/'prefijo_terreno.json',result)
 print('Miembros completos',len(completo),'siguiente',result['nombre'],'bytes válidos',span,'prefijo',result['sha256'])
if __name__=='__main__':pref()
