from sedan import *
import copy
old=w/'reviews/baltic-cierre-20261215/evidencia/drivea'
def enc(q):return (json.dumps(q,ensure_ascii=False,indent=2)+'\n').encode()
def replace(s,a,b):
 assert s.count(a)==1,(a,s.count(a));return s.replace(a,b)
def line(s,needle,r):
 old,=[l for l in s.splitlines()if needle in l];return replace(s,old,r)
def build(letter):
 kit=D/('visita'+letter)
 p=read(kit/'geo-views.json');v=read(p['mini'])
 assert sha(Path(p['mini']))==p['pin'] and sha(kit/p['script'])==p['code']
 q=read(D/'M/Baltic-Riberas51.json')
 assert q['mapa']==v['graph']['package']and q['mundo']==v['graph']['wrp']
 assert v['runtime']['closure']=='a90dc00941f207cbe55e5b5a08b6dd0772261cde982b4fcd00496cc6b8b3015a'
 folder=D/('rodaje'+letter)
 template=old/'mini-1d48041415af.json';guide=old/'geo-drive.json'
 g0=read(guide);assert sha(template)==g0['pin']and sha(old/g0['script'])==g0['code']
 ms=read(template);m0=ms['mission'];h=ms['files_pin'];arc=old/('items-'+h[:12]+'.zip');assert sha(arc)==h
 with zipfile.ZipFile(arc)as z:
  init=z.read('init.c');rt=z.read('routes.csv');pb=z.read('baltic_drive_input.pbo')
 assert code(pb)=='4f693887ec4f6fa2670ac4cea6fde6d03e4116a82b7a907bbb26207f20285d80'
 assert code(init)==m0['files']['init.c']and code(rt)==m0['files']['routes.csv']
 g=v['graph'];pin=v['graph_pin']
 assert code(enc(g))==pin
 uid=pin[:12];lab='BalticPasoZF_'+uid;log='baltic_paso_zf_'+uid
 m=copy.deepcopy(m0)
 m['mission']=replace(m['mission'],'BalticCruces13Cauce15',lab)
 assert m['log']=='baltic_cruces15_tigoda.log'
 m['log']=log+'.log';m['placement']=log+'_placement.log'
 # Caso de referencia, misma central, mismas consignas y misma cadencia. Después un recorrido por carril.
 text=init.decode()
 assert text.count('baltic_cruces15_tigoda')==3
 text=text.replace('baltic_cruces15_tigoda',log)
 text=replace(text,'m_Case>=6','m_Case>=3')
 text=replace(text,'m_Case>=3 && remaining.Length()>32','remaining.Length()>32')
 text=replace(text,'        GetGame().GetCallQueue(CALL_CATEGORY_GAMEPLAY).CallLater(DriveTick,100,true);','''        int delayMs = 100;
        if (m_Case > 0) delayMs = 50;
        GetGame().GetCallQueue(CALL_CATEGORY_GAMEPLAY).CallLater(DriveTick,delayMs,true);''')
 text=replace(text,'                if (speed>=3) gear=CarGear.SECOND;','''                if (m_Case > 0 && remaining.Length()>45)
                {
                    throttle=Math.Clamp(0.13+(14.44444 - speed)*0.25,0,0.82);
                    brake=Math.Clamp((speed - 14.91)*0.2,0,0.5);
                }
                if (speed>=3) gear=CarGear.SECOND;''')
 assert text.count('m_Car.SetPosition(')==1 and 'SetVelocity(' not in text
 baseline=[l for l in rt.decode().splitlines()if l.startswith('3;')]
 assert len(baseline)==91
 rows=['0'+l[1:]for l in baseline];measured=[]
 root=D/'M/native/output'
 for m_case,start,fin,off in [(1,103.0,351.,-1.48),(2,401.,155.,1.48)]:
  st=np.linspace(start,fin,int(abs(fin-start)/2)+1)
  Q=grid('O-H',st,np.array([off-.81,off,off+.81]))
  road,ids=surfaces(Q,root)
  h0=calc(road[0][0],Q)
  assert h0.min()>1.5 and np.max(np.abs(np.diff(h0,axis=0)))<.17
  rail=calc(road[1][0],Q)
  assert np.min(h0-rail)>-.003
  base=Q[:,1]
  assert np.max(np.abs(lens(np.diff(base,axis=0))-2))<.055
  for j,((x,z),y)in enumerate(zip(base,h0[:,1])):rows.append(f'{m_case};{j};{x:.6f};{y:.6f};{z:.6f}')
  measured.append(dict(caso=m_case,inicio=start,fin=fin,lateral=off,objetivo=52,contacto_minimo=float((h0-rail).min()),tramos=sorted(ids)))
 rawrt=('\r\n'.join(rows)+'\r\n').encode()
 previous=D/'rodajeK'
 plan0=read(next(previous.glob('mini-*.json')))
 with zipfile.ZipFile(previous/('items-'+plan0['files_pin'][:12]+'.zip')) as z:
  before=z.read('routes.csv')
  init0=z.read('init.c').decode()
  assert z.read('baltic_drive_input.pbo')==pb
  proj=lambda data:np.array([[float(n)for n in l.split(';')]for l in data.decode().splitlines()])
  t0,t1=proj(before),proj(rawrt)
  assert np.array_equal(t0[:,[0,1,2,4]],t1[:,[0,1,2,4]]) and abs(t0[:,3]-t1[:,3]).max()<.04
  assert np.array_equal(t0[t0[:,1]==0],t1[t1[:,1]==0])
  assert init0.replace(plan0['mission']['log'][:-4],log)==text
  rawrt=before # Misma ruta, mismos controles. Solo importa Y al depositar el coche.
 files={'init.c':text.encode(),'routes.csv':rawrt}
 m['files']={k:code(b)for k,b in files.items()}
 # Usar el controlador de esta versión del banco, fijando únicamente tarea, ficheros de misión y auxiliar del coche.
 pilot=(kit/p['script']).read_text('utf8')
 pilot=replace(pilot,"key in ('views',)","key=='drive'")
 pilot=replace(pilot,"and key=='views','mesh'","and key=='drive','mesh'")
 pilot=line(pilot,"if key=='views':check(entry==",f"    if key=='drive':check(entry=={m!r},'drive')")
 ctrl,=[l for l in (old/g0['script']).read_text('utf8').splitlines()if l.startswith("FIX={'drive'")]
 assert code(pb)in ctrl
 pilot=line(pilot,"FIX={'drive'",ctrl)
 pilot=replace(pilot,'Baltic Recorrido ','Baltic Doble Paso ')
 pilot=replace(pilot,"'drive':370","'drive':385")
 stream=io.BytesIO()
 with zipfile.ZipFile(stream,'w')as z:
  for name,data1 in {**files,'baltic_drive_input.pbo':pb,'graph.json':enc(g),'mission.json':enc(m)}.items():z.writestr(zipfile.ZipInfo(name,(2026,12,16,0,0,0)),data1)
 raw=stream.getvalue();items=code(raw)
 spec=enc(dict(task='drive',graph=g,graph_pin=pin,mission=m,mission_pin=code(enc(m)),files_pin=items,runtime=v['runtime']))
 job=code(spec);mini=folder/('mini-'+job[:12]+'.json')
 rb=pilot.encode();fp=code(rb);name='probar_geom_'+fp[:12]+'.py'
 link=(kit/'enlace.py').read_text('utf8').replace(p['code'],fp)
 for nm,txt in [('enlace.py',link),('recibir.py',(kit/'recibir.py').read_text('utf8')),(name,pilot)]:
  compile(txt,nm,'exec');put(folder/nm,txt.encode())
 put(mini,spec);put(folder/('items-'+items[:12]+'.zip'),raw)
 save(folder/'geo-drive.json',dict(mini=str(mini),pin=job,script=name,code=fp,source=p['source'],archive=p['archive'],package=p['package']))
 save(folder/'recorridos.json',dict(base=ms['files_pin'],caso0=3,otros=measured,auxiliar=code(pb)))
 print(job[:12],fp[:12],m['log'],len(rows))
if __name__=='__main__':build(sys.argv[1])
