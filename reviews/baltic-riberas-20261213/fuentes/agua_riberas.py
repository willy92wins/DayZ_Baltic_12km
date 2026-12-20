from nuevoagua import *
Q=Path(os.environ['BALTIC_U'])/'modelos02'
meta=read(Q/'agua.json')
final=read(O/'Baltic-Paisaje.json')
from package_approach_terrain import copy_bytes
def agua():
 source=A/'agua04'/pbos[0].name;dst=Q/source.name
 assert sha(source)==final['archivos'][source.name]
 replacements={Path(k['name']).name:k['compiled'] for k in meta}
 retained=hashlib.sha256()
 with source.open('rb') as f,dst.open('xb') as g:
  hdr,table,pr=pbo_table(f,source.stat().st_size)
  assert len(table)==5312
  old=hashlib.sha1(hdr)
  for n,pin in replacements.items():
   p=Q/'native/output'/n;assert sha(p)==pin
   row=table[n];ns=p.stat().st_size
   if row.original:struct.pack_into('<I',hdr,row.fields+4,ns)
   struct.pack_into('<I',hdr,row.fields+16,ns)
  new=hashlib.sha1(hdr);g.write(hdr)
  for n,row in table.items():
   assert f.tell()==row.offset
   if n in replacements:
    copy_bytes(f,None,row.size,old);buf=(Q/'native/output'/n).read_bytes()
    g.write(buf);new.update(buf)
   else:copy_bytes(f,g,row.size,old,new,retained)
  assert f.read(21)==b'\0'+old.digest() and not f.read(1);g.write(b'\0'+new.digest())
 with dst.open('rb') as f:
  head,tab,props=pbo_table(f,dst.stat().st_size)
  assert head==hdr and pr==props and list(table)==list(tab)
  tail=hashlib.sha1(head);check=hashlib.sha256()
  for name,row in tab.items():
   assert f.tell()==row.offset
   if name in replacements:
    buf=f.read(row.size);tail.update(buf);assert hashlib.sha256(buf).hexdigest()==replacements[name]
    ob=od.ODOL.from_bytes(buf,strict=True);assert not ob.lod_errors
    a=next(a for a in meta if Path(a['name']).name==name)
    tr=trid(ob.lods[-1],np.asarray(a['pose']),True)
    assert np.array_equal(tr,np.load(Q/(str(a['oid'])+'.npy')))
   else:copy_bytes(f,None,row.size,tail,check)
  assert check.digest()==retained.digest() and f.read(21)==b'\0'+tail.digest() and not f.read(1)
 note=dict(antes=sha(source),ahora=sha(dst),modelos=replacements,conservados=len(tab)-len(replacements),resto=check.hexdigest())
 print(note['ahora'],note['conservados'])
 save(Q/'pbo.json',note)
if __name__=='__main__':agua()
