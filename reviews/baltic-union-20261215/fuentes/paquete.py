from control import *
from entrega import tabla
import copy,struct,viaje
rib=base;waterfile='baltic_water_v30.pbo'
def one(root):
 idx=0
 info=coord(root)
 save(root/'datos.json',{str(zt):dict(modelo=nfile)})
 with zipfile.ZipFile(O/'Baltic-Ribera.zip')as z:data0=z.read('@BalticPondShore/Addons/'+waterfile)
 assert code(data0)==rib['archivos'][waterfile]
 hdr,t,p=tabla(data0,idx);h0=len(hdr)
 files={f.name:f.read_bytes()for f in (root/'native/output').glob('*.p3d')}
 assert set(files)=={r['modelo']for r in read(root/'datos.json').values()}
 v=bytearray();k=h0
 for n,f in t.items():
  assert k==f.offset
  k+=f.size
  if n in files:
   if f.original:struct.pack_into('<I',hdr,f.fields+4,len(files[n]))
   struct.pack_into('<I',hdr,f.fields+16,len(files[n]));v+=files[n]
  else:v+=data0[f.offset:k]
 assert k==len(data0)-21
 body=bytes(hdr)+v;new=body+b'\0'+hashlib.sha1(body).digest()
 hh,u,q=tabla(new,idx);assert list(t)==list(u) and p==q and len(hh)==h0
 left=hashlib.sha256();a={};b={}
 for n,r in t.items():
  j=u[n];x=data0[r.offset:r.offset+r.size];y=new[j.offset:j.offset+j.size]
  if n in files:
   assert y==files[n] and x!=y
   a[n]=code(x);b[n]=code(y)
  else:assert x==y;left.update(y)
 assert a=={nfile:info['antes']} and b=={nfile:info['despues']}
 return new,dict(namespace=p['prefix'],padre=code(data0),ahora=code(new),antes=a,modelos=b,conservados=len(t)-len(a),resto=left.hexdigest(),cabecera=code(hh))
def pack(root,canalroot=None):
 new,receipt=one(root)
 base='@BalticPondShore/Addons/'
 original=O/'Baltic-Ribera.zip'
 name='Baltic-Ribera'
 dst=root/(name+'.zip')
 assert sha(original)==rib['mapa']=='2f3a53a09c8b0b7d04b3442cb722b7a81f208769425c3fc998abad65d84d02a4'
 watername=waterfile
 pins=rib['archivos'].copy();pins[watername]=code(new)
 with zipfile.ZipFile(original)as z,zipfile.ZipFile(dst,'x',zipfile.ZIP_DEFLATED,compresslevel=5)as w:
  assert z.namelist()==[base+n for n in pins]
  for n in z.namelist():
   if n==base+watername:
    w.writestr(zipfile.ZipInfo(n,(2026,12,15,12,0,0)),new,compress_type=zipfile.ZIP_DEFLATED,compresslevel=5)
   else:
    # Copia literal de los dos bloques ya comprimidos, valida CRC y SHA al releer.
    f=copy.copy(z.getinfo(n));at=f.header_offset;stop=f._end_offset
    assert stop>at and not (f.flag_bits&9)
    f.header_offset=w.fp.tell();z.fp.seek(at)
    left=stop-at
    while left:
     q=z.fp.read(min(4*1024**2,left));assert q;w.fp.write(q);left-=len(q)
    w.start_dir=w.fp.tell();w.filelist.append(f);w.NameToInfo[n]=f
 with zipfile.ZipFile(dst)as z:
  assert z.namelist()==[base+n for n in pins]
  for n,pin in pins.items():
   with z.open(base+n)as f:assert hashlib.file_digest(f,'sha256').hexdigest()==pin
 print('ZIP',sha(dst))
 meta=dict(unidad=rib['unidad'],fecha='2026-12-15',estado='Zhelcha. Unión del arroyo con el río. Nueva caída visible y de contacto sobre la misma base y el mismo relieve.',fichero='Baltic-Union.zip',padre=rib['mapa'],mapa=sha(dst),bytes=dst.stat().st_size,archivos=pins,zip_releido=True,probado_en_cliente=False,probado_en_servidor=False)
 for k in ('mundo','malla','malla_generada_con_mundo','malla_corresponde_a_este_mundo','navegacion','pbo'):meta[k]=copy.deepcopy(rib[k])
 meta['pbo'][watername]=receipt;meta['modelos_leidos']=read(root/'inspeccion.json')
 meta['pruebas_heredadas_de_cauce']=rib['pruebas_heredadas_de_cauce']
 meta['pbo'].pop('baltic_stream_pilot.pbo',None)
 meta['malla_sin_regenerar']='Mismo WRP, ajuste local de la lámina y del contacto. Navegación sin revalidar en la nueva orilla.'
 assert meta['malla_corresponde_a_este_mundo']
 save(root/(name+'.json'),meta)

def prepare(box,tour):
 root=D/box
 if not(root/'Baltic-Ribera.json').is_file():pack(root)
 assert sha(root/'Baltic-Ribera.zip')==read(root/'Baltic-Ribera.json')['mapa']
 ruta=read(prev/'fuentes/rutaH.json')[:2]
 assert [t['id']for t in ruta]==['ZALTO','ZPUNTA']
 def floorpos(x,z):return [x,round(float(floor(np.array([[x,z]]))[0]),7),z]
 ruta.append(dict(id='ZLADO',feet=floorpos(1435.16,1153.34),target=[1428.87,2.95,1155.45],alts=[floorpos(1435.,1152.32),floorpos(1434.2,1153.13)]))
 name='ruta'+tour[-1]+'.json'
 save(D/name,ruta);viaje.P=D;viaje.build(box,tour,name)
if __name__=='__main__':prepare(*sys.argv[1:])
