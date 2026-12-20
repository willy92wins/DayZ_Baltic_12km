from copia_original import *
import io,tarfile,lzma,hashlib,sys,shutil,re
root=a/'fuentes-20261219'
archivo=root/'Terreno-anterior.tar.xz'
idx=root/'Terreno-anterior.json'
def entradas():
 tabla=load(e/'oferta_historica.json');pedido=[]
 for k,row in tabla.items():
  if '20261212'in k or k=='baltic-forest48-interior-20261121':continue
  top=a/'limpieza-20261213'if k.startswith('rios-')else b
  d=top/k/'package'
  assert re.fullmatch('[a-zA-Z0-9_-]+',k) and d==Path(row['paquete'])
  for n,m in row['wrp'].items():
   assert re.fullmatch('[a-z0-9-]+.wrp',n)and m['links']==1
   source=d/n
   firma=row['numeros'].get('verified.json',{})
   pin=firma.get('wrp_sha256') if Path(firma.get('wrp','')).name==n else None
   pedido.append((m['fecha'],source.relative_to(a.parent).as_posix(),m,pin))
 assert len(pedido)==98 and sum(u[2]['bytes'] for u in pedido)==21949253430
 return sorted(pedido)
def datos(t,q):
 s=regular(t)
 assert s.st_ino==int(q['id']) and s.st_nlink==1 and s.st_size==q['bytes']and s.st_mtime_ns==q['mtime'],t
 return s
class Leido:
 def __init__(self,f):self.f=f;self.digest=hashlib.sha256()
 def read(self,t):
  s=self.f.read(t);self.digest.update(s);return s
def crear():
 assert not archivo.exists()and not idx.exists()
 pedido=entradas()
 assert shutil.disk_usage(a).free>38*2**30
 # Un solo hilo, diccionario apenas mayor que un WRP. El formato es TAR POSIX en XZ.
 filtros=[dict(id=lzma.FILTER_LZMA2,dict_size=224*2**20,mode=lzma.MODE_FAST,mf=lzma.MF_HC3,nice_len=64,depth=7)]
 ret={}
 with lzma.LZMAFile(archivo,'xb',filters=filtros,check=lzma.CHECK_CRC64)as xf,tarfile.open(mode='w|',fileobj=xf,format=tarfile.USTAR_FORMAT,bufsize=2**20)as tr:
  for i,(_,n,r,pin) in enumerate(pedido):
   path=a.parent/n
   assert valid(path.parent)and valid(path.parent.parent)and path.resolve()==path and path.is_relative_to(a.parent)
   st=datos(path,r)
   info=tarfile.TarInfo(n)
   info.size=st.st_size;info.mtime=int(st.st_mtime);info.mode=0o644
   with path.open('rb',buffering=2**20)as f:
    buf=Leido(f)
    tr.addfile(info,buf)
    h=buf.digest.hexdigest()
   datos(path,r)
   ret[n]=dict(bytes=st.st_size,sha256=h,mtime=st.st_mtime_ns,id=str(st.st_ino),pin=pin,concuerda=pin==h if pin else None)
   if (i+1)%10==0 or i in(0,97):print('Fuente',i+1,archivo.stat().st_size,flush=True)
  c=json.dumps(ret,ensure_ascii=False,indent=2).encode('utf-8')
  info=tarfile.TarInfo('INDICE.json');info.size=len(c)
  tr.addfile(info,io.BytesIO(c))
 with idx.open('xb')as f:f.write(c)
def verificar():
 expected={x[1]:(x[2],x[3])for x in entradas()}
 ref=load(idx)
 assert set(ref)==set(expected) and len(ref)==98
 vistos=set()
 with lzma.open(archivo,'rb')as xf,tarfile.open(mode='r|',fileobj=xf,bufsize=2**20)as tr:
  for ti in tr:
   assert ti.isfile() and ti.name not in vistos and not Path(ti.name).is_absolute()and '..'not in Path(ti.name).parts
   vistos.add(ti.name)
   with tr.extractfile(ti)as f:
    if ti.name=='INDICE.json':assert f.read()==idx.read_bytes()
    else:
     q=ref[ti.name]; assert ti.size==q['bytes']==expected[ti.name][0]['bytes']
     raw=hashlib.sha256()
     while t:=f.read(2**20):raw.update(t)
     assert raw.hexdigest()==q['sha256']
     datos(a.parent/ti.name,expected[ti.name][0])
  while xf.read(2**20):pass
 assert vistos==set(ref)|{'INDICE.json'}
 with archivo.open('rb') as f:pin=hashlib.file_digest(f,'sha256').hexdigest()
 distinto=[n for n,info in ref.items()if info['concuerda']==False]
 rec=dict(ruta=archivo.as_posix(),sha256=pin,bytes=archivo.stat().st_size,ficheros=len(ref),verificado=True,indice=hashlib.sha256(idx.read_bytes()).hexdigest(),coinciden=sum(1 for n in ref.values()if n['concuerda']==True),distinto=distinto)
 save(e/'acta_reserva_terreno.json',rec)
 print('Archivo revisado',len(ref),rec['bytes'],pin,'ajenas',distinto[:3],flush=True)
if __name__=='__main__':
 assert __debug__ and valid(a) and valid(b)
 root.mkdir(exist_ok=True)
 assert valid(root) and root.parent==a
 if len(sys.argv)>1 and sys.argv[1]=='crear':crear()
 verificar()
