from fuentes import *
refm=m0
from package_approach_terrain import copy_bytes
import zipfile
NM='navmesh/baltic_trial.nm';MAP='baltic_trial.wrp'
root=P;dist=root/'previa'
def inputs():
 m,=read(P/'lamina/models.json')
 path=P/'lamina/native/output'/Path(m['name']).name
 assert m['oid']==16817669 and sha(path)==m['compiled']
 assert sha(P/'zona/certified.wrp')==read(P/'zona/relectura.json')['wrp']
 return {m['name']:path,world+'/'+MAP:P/'zona/certified.wrp'}
def build(src,namespace,changes,z):
 assert sha(src)==refm['archivos'][src.name]
 out=hashlib.sha256()
 before={};after={};ret=hashlib.sha256()
 with src.open('rb') as f,z.open('@BalticPondShore/Addons/'+src.name,'w') as g:
  hdr,table,pr=pbo_table(f,src.stat().st_size)
  assert pr['prefix'].replace(chr(92),'/').lower().strip('/')==namespace,(pr,namespace)
  old=hashlib.sha1(hdr)
  additions={s:p for s,p in changes.items()if s not in table}
  changes={s:p for s,p in changes.items()if s in table}
  assert len(additions)==int(namespace==namespaces[0]) and len(changes)==int(namespace==world)
  for k,p in additions.items():
   assert hdr[-21:]==bytes(21) and k.startswith('p31_zhelcha_')
   ns=p.stat().st_size
   hdr[-21:-21]=k.encode('ascii')+b'\0'+struct.pack('<5I',0,0,0,0,ns)
  for n,pth in changes.items():
   r=table[n];ns=pth.stat().st_size
   if r.original:struct.pack_into('<I',hdr,r.fields+4,ns)
   struct.pack_into('<I',hdr,r.fields+16,ns)
  g.write(hdr);out.update(hdr);new=hashlib.sha1(hdr)
  for k,row in table.items():
   assert f.tell()==row.offset
   if k in changes:
    hold=hashlib.sha256();copy_bytes(f,None,row.size,old,hold)
    before[k]=hold.hexdigest()
    pin=hashlib.sha256();path=changes[k]
    with path.open('rb') as h1:copy_bytes(h1,g,path.stat().st_size,new,pin,out)
    after[k]=pin.hexdigest()
    assert after[k]==sha(path) and before[k]!=after[k]
   else:copy_bytes(f,g,row.size,old,new,ret,out)
  for k,p in additions.items():
   pin=hashlib.sha256()
   with p.open('rb') as h:copy_bytes(h,g,p.stat().st_size,new,pin,out)
   after[k]=pin.hexdigest()
   assert after[k]==sha(p)
  assert f.read(21)==b'\0'+old.digest() and not f.read(1);g.write(b'\0'+new.digest());out.update(b'\0'+new.digest())
 return dict(namespace=namespace,padre=sha(src),ahora=out.hexdigest(),antes=before,modelos=after,conservados=len(table)-len(changes),resto=ret.hexdigest(),cabecera=hashlib.sha256(hdr).hexdigest())
def craft():
 dist.mkdir(exist_ok=True)
 files=inputs()
 assert refm['mundo']==sha(orig/'certified.wrp')
 bins={}
 pkg=dist/'Baltic-Zhelcha.zip'
 with zipfile.ZipFile(pkg,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=5)as z:
  for ns,f,n in zip(namespaces,src,[1,0,1]):
   change={k[len(ns)+1:]:v for k,v in files.items() if k.startswith(ns+'/')}
   assert len(change)==n
   bins[f.name]=build(f,ns,change,z)
   print(f.name,bins[f.name]['conservados'])
 save(P/'pbo.json',bins)
 assert bins[src[1].name]['padre']==bins[src[1].name]['ahora']
 assert bins[src[-1].name]['antes'][MAP]==refm['mundo']
 print('comprimido',pkg.stat().st_size)
def verify():
 bins=read(P/'pbo.json')
 pkg=dist/'Baltic-Zhelcha.zip'
 files={};nav=wrp=0
 with zipfile.ZipFile(pkg)as z:
  assert z.namelist()==['@BalticPondShore/Addons/'+n for n in bins]
  for ent in z.infolist():
   name=Path(ent.filename).name;note=bins[name]
   with z.open(ent)as f:
    hdr,tab,pr=pbo_table(f,ent.file_size)
    assert hashlib.sha256(hdr).hexdigest()==note['cabecera'] and len(tab)==len(note['modelos'])+note['conservados']
    pin=hashlib.sha256(hdr);tail=hashlib.sha1(hdr);equal=hashlib.sha256()
    for k,row in tab.items():
     assert f.tell()==row.offset
     item=hashlib.sha256()
     if k in note['modelos']:
      if k==MAP:
       wrp+=1
       copy_bytes(f,None,row.size,tail,pin,item)
       assert item.hexdigest()==read(root/'zona/relectura.json')['wrp']
      else:
       data=f.read(row.size)
       for dig in [tail,pin,item]:dig.update(data)
       files[note['namespace']+'/'+k]=data
      assert item.hexdigest()==note['modelos'][k]
     else:
      copy_bytes(f,None,row.size,tail,pin,equal,item)
      assert k!=MAP
      if k==NM:nav+=1;assert item.hexdigest()==refm['malla']
    assert equal.hexdigest()==note['resto']
    tag=f.read(21);assert tag==b'\0'+tail.digest();pin.update(tag)
    assert not f.read(1) and pin.hexdigest()==note['ahora']
   print('relectura',name,note['ahora'][:10])
 assert wrp==nav==1 and len(files)==1 and all(sha(inputs()[n])==hashlib.sha256(b).hexdigest() for n,b in files.items())
 proof=dict(zip=sha(pkg),bytes=pkg.stat().st_size,zip_releido=True,malla=refm['malla'],archivos={n:note['ahora'] for n,note in bins.items()})
 save(P/'zip.json',proof)
 print('verificado',proof)
 return files
if __name__=='__main__':
 if 'verify' not in sys.argv:craft()
 verify()
