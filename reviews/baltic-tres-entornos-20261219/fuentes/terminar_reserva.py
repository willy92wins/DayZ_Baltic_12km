"""Componer un TAR estándar recuperando el flujo XZ íntegro y continuando en el byte exacto de corte."""
from continuar_reserva import *
from compactar_reserva import Flujo
def borradores():
 assert __debug__ and valid(root)and root.parent==a
 primero=regular(archivo)
 assert primero.st_size==5062772168 and primero.st_mtime_ns==1797655360050098600 and primero.st_ino==3940649681865781
 assert regular(prefijo).st_size==498006840 and regular(prefijo).st_ino==1688849869178434
 assert regular(corte).st_size==223 and load(corte)['estado']=='INCOMPLETO'
 p=load(e/'prefijo_terreno.json')
 assert p['sha256']=='5605df45056a59308742ea19e0f735938805becb5bcea969630127f0fb574476'
 assert len(p['completos'])==87 and p['longitud']==19689037824 and p['informe']==firma(corte)
 return p
def completar(ligero=False):
 p=borradores()
 assert not nueva.exists() and not idx.exists() and shutil.disk_usage(root).free>10*2**30
 previo=p['completos'].copy()
 tabla=entradas()
 assert list(previo)==[n for _,n,r,pin in tabla[:87]]
 assert tabla[87][1]==p['nombre']and p['cab']==512 and 0<p['usados']<tabla[87][2]['bytes']and not p['pad']
 prefs=[dict(id=lzma.FILTER_LZMA2,dict_size=(16 if ligero else 224)*2**20,mode=lzma.MODE_FAST,mf=lzma.MF_HC4,nice_len=64,depth=176)]
 with nueva.open('xb',buffering=2**20)as g:
  h=hashlib.sha256()
  with prefijo.open('rb') as f:
   while b0:=f.read(1<<20):
    assert g.write(b0)==len(b0)
    h.update(b0)
  assert g.tell()==p['comprimido']and h.hexdigest()==p['sha256']
  # El primer flujo XZ ya está cerrado y tiene CRC. El segundo completa el mismo TAR.
  sz=p['longitud']
  with lzma.LZMAFile(g,'wb',filters=prefs,check=lzma.CHECK_CRC64)as xf:
   for i,(_,n,r,pin) in enumerate(tabla[87:],88):
    src=a.parent/n
    assert valid(src.parent)and valid(src.parent.parent)and src.resolve()==src
    datos(src,r)
    size=0;h=hashlib.sha256()
    if i!=88:
     assert xf.write(meta(n,r))==512
     sz+=512
    with src.open('rb',buffering=2**20)as f:
     if i==88:
      while size<p['usados']:
       blk=f.read(min(1<<20,p['usados']-size))
       assert blk
       h.update(blk);size+=len(blk)
      assert h.hexdigest()==p['parcial']
     while blk:=f.read(1<<20):
      h.update(blk);size+=len(blk)
      assert xf.write(blk)==len(blk)
      sz+=len(blk)
    assert size==r['bytes']
    datos(src,r)
    pad=(-size)%512
    if pad:
     assert xf.write(bytes(pad))==pad
     sz+=pad
    previo[n]=anota(r,pin,h.hexdigest())
    print('Recuperado',i,'de 98',g.tell(),flush=True)
   c=json.dumps(previo,ensure_ascii=False,indent=2).encode('utf-8')
   assert xf.write(cabecera('INDICE.json',len(c),0))==512
   assert xf.write(c)==len(c)
   sz+=512+len(c)
   pad=(-sz)%512+1024
   pad+=(-(sz+pad))%10240
   assert xf.write(bytes(pad))==pad
   sz+=pad
   assert sz%10240==0
 with idx.open('xb')as f:f.write(c)
def verificar_total():
 p=borradores();ref=load(idx)
 matriz={n:(r,pin)for _,n,r,pin in entradas()}
 assert set(ref)==set(matriz)and len(ref)==98
 vistos=set()
 with lzma.open(nueva,'rb')as raw:
  contenido=Flujo(raw)
  with tarfile.open(fileobj=contenido,mode='r|',bufsize=2**20) as tr:
   for item in tr:
    assert item.isfile()and item.name not in vistos and (item.name in matriz or item.name=='INDICE.json')
    vistos.add(item.name)
    with tr.extractfile(item)as f:
     if item.name=='INDICE.json':
      assert f.read()==idx.read_bytes()
      continue
     r,pin=matriz[item.name]
     assert item.size==r['bytes']
     h=hashlib.sha256()
     while b0:=f.read(2**20):h.update(b0)
     assert ref[item.name]==anota(r,pin,h.hexdigest()),item.name
     datos(a.parent/item.name,r)
  while contenido.read(2**20):pass
 assert vistos==set(ref)|{'INDICE.json'}and len(vistos)==99
 assert contenido.n%10240==0 and 21949253430<contenido.n<21950253430
 rec=dict(ruta=nueva.as_posix(),sha256=firma(nueva),bytes=regular(nueva).st_size,ficheros=len(ref),verificado=True,indice=firma(idx),coinciden=sum(1 for n in ref.values()if n['concuerda']==True),distinto=[n for n,k in ref.items()if k['concuerda']==False],tar_sha256=contenido.h.hexdigest(),tar_bytes=contenido.n,primera=p['sha256'],primera_bytes=p['comprimido'],recuperados=len(p['completos']),completados=11,informe_corte=p['informe'])
 save(e/'acta_reserva_compacta.json',rec)
 print('Verificados',rec['ficheros'],rec['bytes'],rec['sha256'],'coinciden',rec['coinciden'],'distintos',rec['distinto'],flush=True)
if __name__=='__main__':
 if '--crear'in sys.argv:completar('--ligero'in sys.argv)
 verificar_total()
