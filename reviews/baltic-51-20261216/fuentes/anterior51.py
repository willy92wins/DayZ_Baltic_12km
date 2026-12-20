from sedan import *
import mmap
def check():
 prev=before.parent
 q=read(prev.parent/'mini-1d48041415af.json')
 inst=read(prev/'installed.json');idx=read(prev/'index.json')
 assert q['graph']['addons']==inst['addons'] and idx['files'][before.name]==sha(before)==read(D/'anterior.json')['sha']
 assert idx['files']['installed.json']==sha(prev/'installed.json')
 assert idx['terminal']
 H=O/'Baltic-Cauce.zip'
 assert sha(H)==q['graph']['package']
 ids=set(i for r in read(D/'colision-J.json')['rows']if r['key']=='O-H'for i in r['models'])
 assert len(ids)>=10
 f=D/'control_anterior_51.pbo'
 assert not f.exists() and sum(p.stat().st_size for p in D.rglob('*') if p.is_file())+1450*1024**2<8*1024**3
 try:
  with zipfile.ZipFile(H)as zi,zi.open('@BalticPondShore/Addons/narva_trial.pbo') as src, f.open('xb') as ph:shutil.copyfileobj(src,ph,8<<20)
  with f.open('rb') as raw,mmap.mmap(raw.fileno(),0,access=mmap.ACCESS_READ)as buf:
   assert code(buf)==inst['addons']['narva_trial.pbo']
   hh,entries,props=pbo_table(raw,len(buf));pins={}
   wr=entries['baltic_trial.wrp']
   assert code(memoryview(buf)[wr.offset:wr.offset+wr.size])==q['graph']['wrp']
   raw0=buf[wr.offset:wr.offset+(32<<20)]
   pre=vv.native_prefix(raw0)[0];data0=vv.Reader(raw0,time.monotonic()+80.)
   data0.pos=sum(map(len,pre.values()))
   for _ in range(data0.u32()):data0.string();data0.take('<B')
   original=[data0.string().decode('ascii').replace('\\','/').lower()for _ in range(data0.u32())]
   pin=code(b''.join(n.encode('ascii')+b'\0'for n in sorted(original)))
   print('Catálogos',len(original),pin,len(names),read(B/'objetos.json')['pin'])
   assert len(original)==16674 and pin=='b8a105dabf95331069a54ed4f606104a0cabad3be146da1e646cc0383bf11cc0'
   assert all(model(i)in original for i in ids)
   assert vv.LARGE_MODEL_INVENTORIES.setdefault(len(original),pin)==pin
   d,_,_=vv.world_sections(raw0,wr.size)
   objs=np.frombuffer(buf,dtype=vv.DTYPE,count=d['count'],offset=wr.offset+d['offset']).copy()
   for i in sorted(ids):
    rec,=objs[objs['ids']==i]
    assert d['names'][rec['model']]==model(i)and model(i).startswith(world+'/')
    assert np.array_equal(item(i)['matrix'],rec['matrix'])
    r=entries[model(i)[len(world)+1:]]
    rawmodel=buf[r.offset:r.offset+r.size];hh=code(rawmodel)
    if hh!=code(data(model(i))):
     print('Cambia',i,model(i),hh,code(data(model(i))))
     put(D/'Cauce/'/Path(model(i)).name,rawmodel)
    differences=[not np.array_equal(u,v)for u,v in zip(layers(i),layers(i,D/'Cauce'))]
    assert differences[:2]==[False,False],(i,differences)
    pins[str(i)]=dict(diferencias_roadway_geo_visual=differences,modelo=model(i),sha256=hh,shaJ=code(data(model(i))),matriz=rec['matrix'].tolist())
   roi=np.s_[2047-1565:2047-1525,1474:1497]
   delta=np.max(abs(d['heights'][roi]-ground[roi]))
   assert delta==0.
   out=dict(via='O-H',inventario_previo=pin,modelos_antes=len(original),modelos_J=len(names),paquete=q['graph']['package'],base51=A['mapa'],run=idx['run'],registro=sha(before),pbo=inst['addons'],entorno=pins,delta_terreno=float(delta))
   save(D/'contraste_cauce_g.json',out)
   print('Referencia cotejada',len(pins),'tramos',delta)
 finally:
  if f.resolve()==f and f.parent==D and f.is_file()and f.name=='control_anterior_51.pbo':f.unlink()
if __name__=='__main__':check()
