from transicion import *
from aforo import rawscene
from restaurar import classes
import shutil
import time
from package_approach_terrain import Reader,native_prefix
root=P/'zona';destino=root/'certified.wrp'
def sha0(b):return hashlib.sha256(b).hexdigest()
def build():
 src=orig/'certified.wrp'
 assert sha(src)==m0['mundo']
 a,entries,r,finish,roads=escena(src)
 s=Reader(r,time.monotonic()+80.)
 s.pos=sum(map(len,a['sections'].values()))
 for j in range(s.u32()):s.string();s.take('<B')
 start=s.pos
 assert s.u32()==len(names)
 encoded=[s.string() for _ in names]
 assert s.pos==finish
 assert [t.decode('ascii').lower().replace(chr(92),'/')for t in encoded]==names
 old=pool[tile]['model']
 print('viejo',old,encoded[old],len(encoded),start,finish)
 at,=np.nonzero(entries['ids']==tile)[0]
 assert np.array_equal(entries['matrix'][at],pose(tile).ravel()) and entries['model'][at]==old
 print('registro',entries[at])
 assert (entries['model']==old).sum()==4
 assert vv.DTYPE.itemsize==64 and vv.DTYPE.fields['model'][1]==4
 slot=a['offset']+at.item()*vv.DTYPE.itemsize+4
 # No changes to spatial indices, surfaces, materials or poses. One catalogue entry and one 32-bit model selector.
 record=zid.replace('/',chr(92)).encode('ascii')+b'\0'
 root.mkdir(exist_ok=True)
 with src.open('rb') as f,destino.open('xb') as g:
  g.write(f.read(start));f.read(4);g.write(struct.pack('<I',len(names)+1));g.write(f.read(finish-f.tell()));g.write(record)
  while f.tell()<slot:g.write(f.read(min(4*2**20,slot-f.tell())))
  assert struct.unpack('<I',f.read(4))[0]==old
  g.write(struct.pack('<I',len(names)))
  shutil.copyfileobj(f,g,4*2**20)
 save(root/'registro.json',dict(entrada=sha(src),salida=sha(destino),original=original,nuevo=zid,cambios=[start,finish,slot],longitud=len(record),registro=at.item()))
def verify():
 src=orig/'certified.wrp';note=read(root/'registro.json')
 assert sha(src)==note['entrada']==m0['mundo'] and sha(destino)==note['salida']
 a,entries,r,f,roads=escena(src)
 expanded=names+[zid];b,n,r1,f1,roads1=rawscene(destino,expanded)
 layout=vv.layout(r1,destino.stat().st_size)
 assert layout['offset']==b['offset'] and layout['names']==b['names']==expanded
 assert np.array_equal(b['heights'],a['heights']) and b['materials']==a['materials']
 assert len(n)==len(entries)==m0['controles']['objetos']
 for key in ('ids','matrix','shape','reserved'):assert np.array_equal(n[key],entries[key])
 delta=np.flatnonzero(entries['model']!=n['model'])
 assert delta.tolist()==[note['registro']] and n['ids'][delta].item()==tile
 assert b['names'][n['model'][delta].item()]==zid
 assert (n['model']==pool[tile]['model']).sum()==3
 assert (n['model']==len(names)).sum()==1
 c,end=classes(r1,f1)
 # Verify unchanged binary spans, including the complete section following the object list.
 ix,at,slot=note['cambios'];k=note['longitud'];assert at==f and at+k==f1
 assert b['offset']==a['offset']+k and b['count']==a['count'] and b['map_size']==a['map_size']
 with src.open('rb') as x,destino.open('rb') as y:
  for off,off2,size in [(0,0,ix),(ix+4,ix+4,at-ix-4),(at,at+k,slot-at),(slot+4,slot+4+k,src.stat().st_size-slot-4)]:
   x.seek(off);y.seek(off2)
   while size:
    amount=min(size,4*2**20)
    u=x.read(amount);assert len(u)==amount and u==y.read(amount)
    size-=amount
  assert not x.read(1) and not y.read(1)
 controls=m0['controles'].copy()
 assert sha0(r1[roads1:b['offset']])==controls['hash_viales'] and sha0(r1[f1:end])==controls['hash_clases']
 assert len(layout['roads']['roads'])==controls['viales'] and len(c)==controls['clases']
 assert sha0(b['heights'].tobytes())==controls['altura_sha']
 controls.update(indices_reordenados=0,catalogo_sha256=vv.LARGE_MODEL_INVENTORIES[len(expanded)],wrp=sha(destino),origen=sha(src),modelos=len(expanded),fallos_pose=0,redondeos_corregidos=0,id_y_modelo_verificados=len(n),error_pose=[0]*12,vegetacion=dict(vegetacion=controls['vegetacion']['vegetacion'],reajustes=0,error_max=0,maxima_bajada=0,maxima_subida=0))
 controls['nativo_origen']=controls.pop('native')
 save(root/'relectura.json',controls)
 print('válido',controls['wrp'],len(n),len(names),len(expanded),n[delta])
if __name__=='__main__':
 if 'verify'not in sys.argv:build()
 verify()
