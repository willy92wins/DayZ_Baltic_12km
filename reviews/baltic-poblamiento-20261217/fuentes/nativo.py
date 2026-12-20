from territorio import *
import subprocess as sp
sys.path.insert(0,str(ROOT/'tools/bed_compiled'))
import core as cc
import reader as wr
BIN=cc.BINARIZE
PINBIN='0888330b9884c1875515b0f8c753735e3e97e2d61721d972de24f6da2d9dc2f7'
PROJ=T/'viales/proyecto04'
def header(h):
 assert h.shape==(2048,2048)and h.dtype==np.dtype('<f4')
 with WRP.open('rb') as f:raw=f.read(22<<20)
 vv.LARGE_MODEL_INVENTORIES.setdefault(16728,PINN)
 s=vv.world_sections(raw,WRP.stat().st_size)[0]
 assert inventario(s['names'])==PINN and all(k==0 for n,k in s['materials'])
 m=vv.Reader(s['sections']['materials'],time.monotonic()+15).tree(2,256,256)
 assert 0<np.min(m) and np.max(m)<len(s['materials'])
 out=bytearray(struct.pack('<4s4If',b'0WZD',256,256,2048,2048,48.))
 out+=h[::-1].tobytes()+m.tobytes()+struct.pack('<I',len(s['materials']))
 for name,k in s['materials']:
  if name:out+=struct.pack('<I',len(name))+name
  out+=bytes(4)
 return out
def render(h,items,folder,proyecto=None):
 proj=PROJ if proyecto is None else proyecto
 root=folder;native=root/'nativo';out=native/'output'
 out.mkdir(parents=True,exist_ok=True)
 assert sha(BIN)==PINBIN and (proj/'DZ').samefile(DZ)
 assert sha(proj/WORLD/'config.cpp')==read(T/'viales/mundo04/inputs.json')['config']
 file=root/'baltic_trial.wrp';result=out/file.name
 raw=header(h)
 assert len({q['id']for q in items})==len(items)and min(q['id']for q in items)>0
 revisados={}
 for o in items:
  p=o['path'].replace('/','\\').lower()
  if p not in revisados:
   assert not Path(p).is_absolute()and '..'not in Path(p).parts and (proj/p).is_file(),p
   revisados[p]=sha(proj/p)
  assert revisados[p]==o['sha'] and (proyecto is not None or p.startswith('dz\\')and o['id']>sitios()['ma'])
  raw+=struct.pack('<12fII',*o['matrix'],o['id'],len(p))+p.encode('ascii')
 with (T/'viales/mundo04/baltic_trial.wrp').open('rb')as f:f.seek(-56,2);end=f.read()
 assert end[-4:]==bytes(4)
 raw+=end
 parsed=wr.source(raw,time.monotonic()+60)
 assert len(parsed['objects'])==len(items)and all(o['id']==q['id']and o['name']==q['path']for o,q in zip(parsed['objects'],items))
 assert parsed['heights']==h[::-1].tobytes()
 put(file,raw)
 save(root/'piezas.json',items)
 cmd=cc.directory_command(proj,native,file)
 line=cc.raw_command(cmd)
 arg=' -textures="'+str(native/'resources/baltic_trial')+'"'
 assert arg in line
 line=line.replace(arg,'')
 meta=dict(input=code(raw),exe=sha(BIN),objetos=len(items),command=line)
 save(root/'entrada.json',meta)
 log=root/'binarize.log'
 if not result.exists():
  print('compilación local de la capa',len(items),flush=True);start=time.monotonic()
  with log.open('xb') as f:
   proc=sp.Popen(line,executable=str(BIN),cwd=proj,stdout=f,stderr=sp.STDOUT,stdin=sp.DEVNULL,creationflags=sp.CREATE_NO_WINDOW)
   print('Binarize',proc.pid,flush=True)
   ret=proc.wait()
  print('salida',ret,round(time.monotonic()-start,1),'registro',log.stat().st_size,flush=True)
  assert ret==0 and result.exists()
  save(root/'recibo.json',dict(entrada=sha(file),salida=sha(result),codigo=ret,registro=sha(log),duracion=time.monotonic()-start))
 obj=read(root/'recibo.json')
 assert obj['entrada']==code(raw)and obj['salida']==sha(result)
 return result
def calib():
 h=alturas();items=[]
 ref=read(E/'referencia.json')['uso']
 for j,key in enumerate(('house_1w01','houseblock_2f2','wall_wood1_5','misc_well_pump_blue','misc_bench1','lamp_city1','garage_small','wall_gate_fenr_open','boat_small2','sidewalk3_narrow_4m','city_stand_news1','rail_station_small','misc_woodpile1')):
  path,=[n for n in ref if Path(n).stem==key]
  m=od.ODOL.from_bytes((PROJ/path).read_bytes(),strict=True)
  pos=np.array([8650+(j%4)*32,9975+(j//4)*29])
  t=math.pi*j/11
  r=np.array([[np.cos(t),0,np.sin(t)],[0.,1.,0.],[-np.sin(t),0,np.cos(t)]])
  xyz0=matriz(xyz(m.model_info.bounding_center))@r+np.array([pos[0],suelo(pos),pos[1]])
  items.append(dict(path=path,sha=sha(PROJ/path),matrix=np.r_[r.ravel(),xyz0].astype('f'),id=sitios()['ma']+1+j))
 path=render(h,items,TMP/'calibrado')
 inspect(path)
def inspect(path):
 buf=path.read_bytes()
 s,ini,pr=vv.world_sections(buf,len(buf))
 ob=np.frombuffer(buf,dtype=vv.DTYPE,count=s['count'],offset=s['offset'])
 print('WRP',len(buf),len(ob),s['max_id'],s['map_size'],len(s['materials']),len(s['names']),pr, s['offset']-pr,flush=True)
 r=vv.Reader(buf,time.monotonic()+5);r.pos=ini
 cs=[(r.string(),r.string(),r.take('<3fII'))for i in range(r.u32())]
 print('clases',len(cs),[(i[0].decode(),i[2][3:])for i in cs][:18])
 print('tiles',[(str(t.shape),int(t.min()),int(t.max()),len(np.unique(t)))for t in s['tiles']])
 print('persistencia',Counter(s['persistent']).most_common(10),'subdivisión',Counter(s['subdivision']).most_common(10))
 print('prefijo',[(n,len(q),code(q)[:8]) for n,q in s['sections'].items()])
 print('terreno',np.max(abs(s['heights']-alturas())))
 orig={q['id']:q for q in read(path.parents[2]/'piezas.json')}
 for row in ob[:18]:
  old=orig[row['ids']];assert s['names'][row['model']]==old['path']
  print(row['ids'],Path(old['path']).stem,row['shape'],row['reserved'],np.max(abs(row['matrix']-old['matrix'])),row['matrix'][9:].round(3))
if __name__=='__main__':calib()
