"""Dos pasadas a velocidad de patio sobre GR01. El coche se deposita una sola vez por caso."""
from vistas_o import *
import banco_o as bo
from banco_control_o import molde,version,HPY,HEN,HMIN
import ast,importlib.util
PROBE=('@BalticDriveInputProbe','baltic_drive_input.pbo','4f693887ec4f6fa2670ac4cea6fde6d03e4116a82b7a907bbb26207f20285d80')
D0=REV.parent/'baltic-cierre-20261215/evidencia/drivea'
def enc(q):return (json.dumps(q,ensure_ascii=False,indent=2)+'\n').encode()
def vehiculo():
 guide=read(D0/'geo-drive.json');original=D0/'mini-1d48041415af.json'
 assert sha(original)==guide['pin']and sha(D0/guide['script'])==guide['code']
 item=read(original);h=item['files_pin'];archivo=D0/('items-'+h[:12]+'.zip');assert sha(archivo)==h
 with zipfile.ZipFile(archivo)as z:
  init=z.read('init.c');pb=z.read(PROBE[1])
  assert code(pb)==PROBE[2]and code(init)==item['mission']['files']['init.c']=='8a5045dfeed974ad74b0d3b6a118d5cbfcfa09e44f26b494e3bc203ccc102169'
  assert code(z.read('routes.csv'))==item['mission']['files']['routes.csv']
 return item['mission'],init.decode(),pb
def consignas(log):
 m,s,pb=vehiculo()
 assert s.count('baltic_cruces15_tigoda')==3
 s=s.replace('baltic_cruces15_tigoda',log)
 s=version(s,'m_Case>=6','m_Case>=2')
 s=version(s,'CallLater(DriveTick,100,true)','CallLater(DriveTick,50,true)')
 s=version(s,'0.1+(6.94444 - speed)*0.25','0.1+(5.00 - speed)*0.25')
 s=version(s,'speed - 7.4','speed - 5.45')
 assert s.count('m_Car.SetPosition(')==1 and s.count('m_Car.SetOrientation(')==1 and 'SetVelocity('not in s
 assert s.index('m_Car.SetPosition(')<s.index('m_Start=GetGame()')<s.index('m_Car.EngineStart()') and 'm_Car.BalticDriveInput(throttle,steering,brake,gear)'in s
 return m,s.encode(),pb
def giro_grano(h,con_tablero):
 p=ficha('GR01');o=np.array(p['p']);rot=giro(p['giro'])
 assert p['giro']==0 and p['cota']==3.17
 vn.utilizar(h)
 d=read(ANT/'registro_nucleos.json');t,_,vegetal=obstaculos('GR01',d)
 linea=sh.LineString([o-[17.75,0],o+[17.75,0]])
 seg=(t.geometries[t.nearest(linea)].distance(linea))
 veg=(sh.distance(sh.points(vegetal[:,:2]),linea)-vegetal[:,2]).min()
 assert seg>1.3 and veg>1.25,(seg,veg)
 dx=np.arange(-15.,16.)
 ps=o+np.c_[dx,dx*0]@rot
 suelo=cot(ps,h)
 assert np.ptp(suelo)<.1
 ys=suelo.copy()
 if con_tablero:
  f=forma('GR01');det=read(carpeta('GR01')/'encaje.json');aceptar(det)
  prev=abs(dx)<4.999
  hi,lo=campo(f.v['W'][f.f['W']],ps[prev]-o)
  ys[prev]=hi+p['cota']
  assert abs(hi-lo).max()<.001
 assert np.max(abs(np.diff(ys)))<.03
 r=[]
 for m_case,seq in enumerate((range(len(ps)),range(len(ps)-1,-1,-1))):
  for j,i in enumerate(seq):
   x,z=ps[i];r.append(f'{m_case};{j};{x:.6f};{ys[i]:.6f};{z:.6f}')
 print('Entorno de GR01 · línea libre de inmuebles y vegetación',np.round([seg,veg],3),'mínimo y máximo',ys.min(),ys.max())
 return ('\r\n'.join(r)+'\r\n').encode()
def controlador(g,m,runtime,job):
 old=json.loads(molde('mini-209d2fed7c63.json',HMIN))
 src=molde('probar_geom_'+HPY[:12]+'.py',HPY)
 assert runtime==old['runtime']and runtime['closure']=='a90dc00941f207cbe55e5b5a08b6dd0772261cde982b4fcd00496cc6b8b3015a'
 assert set(g['addons'])==set(M['archivos'])|{pref(k)+'.pbo'for k in REFS}and len(g['addons'])==38
 for x,y in [(repr(old['graph']),repr(g)),(repr(old['graph']['addons']),repr(g['addons'])),
   ("key in ('views',)","key=='drive'"),("and key=='views','mesh'","and key=='drive','mesh'"),
   ("mod=b.mods/('@BalticNav1212ZF_'+suffix)","mod=b.mods/('@Baltic_CuatroHitos_'+suffix)"),
   ("side=FIX.get(key)","side="+repr(PROBE)),
   ("set(g['addons'])==set(b.pins)","set(g['addons'])==set("+repr(sorted(g['addons']))+")"),
   ("    recipe(pin)","    check(pin=="+repr(job)+",'wrong job')\n    recipe(pin)"),
   ("Baltic Recorrido ","Baltic Bascula ")]:
  src=version(src,x,y)
 oldline,=[a for a in src.splitlines()if "if key=='views':check(entry=="in a]
 src=version(src,oldline,"    if key=='drive':check(entry=="+repr(m)+",'drive')")
 # El mapa ha sido instalado y releído previamente por la misión fotográfica. No hay un segundo despliegue.
 assert 'if key==\'views\' and mod.exists()'in src and "takeover=False" in src and "mode='all' if key=='views' else 'server'"in src
 ast.parse(src)
 return src.encode()
def carpeta_coche(stage):
 assert re.fullmatch('visita[6-9][0-9]',stage)
 return T/stage/'coche'
def preparar(stage):
 root=carpeta_coche(stage);env=T/stage
 f=env/'banco';q=read(f/'geo-views.json');v=read(Path(q['mini']))
 assert sha(Path(q['mini']))==q['pin']and sha(f/q['script'])==q['code']
 ver=read(env/'entrada.json');datos=read(Path(ver['sector'])/MAN)
 assert datos['mapa']==v['graph']['package']==ver['map']and datos['mundo']==v['graph']['wrp']
 assert datos['archivos']==v['graph']['addons']and datos['malla']==M['malla']
 g=v['graph'];pin=v['graph_pin']
 assert code(enc(g))==pin and g['graph_use']=='BALTIC_ONCE_2112'
 uid=pin[:12];lab='BalticPasoZF_'+uid;log='baltic_paso_zf_'+uid
 m,script,pb=consignas(log)
 m['mission']=version(m['mission'],'BalticCruces13Cauce15',lab)
 assert m['log']=='baltic_cruces15_tigoda.log'
 m['log']=log+'.log';m['placement']=log+'_placement.log'
 files={'init.c':script,'routes.csv':giro_grano(mundo().h,True)}
 m['files']={k:code(b)for k,b in files.items()}
 stream=io.BytesIO()
 with zipfile.ZipFile(stream,'w')as z:
  for name,data1 in {**files,PROBE[1]:pb,'graph.json':enc(g),'mission.json':enc(m)}.items():
   z.writestr(zipfile.ZipInfo(name,(2026,12,21,0,0,0)),data1)
 raw=stream.getvalue();items=code(raw)
 spec=enc(dict(task='drive',graph=g,graph_pin=pin,mission=m,mission_pin=code(enc(m)),files_pin=items,runtime=v['runtime']))
 job=code(spec);mini=root/('mini-'+job[:12]+'.json')
 rb=controlador(g,m,v['runtime'],job);fp=code(rb);name='probar_geom_'+fp[:12]+'.py'
 poner(root/name,rb);poner(mini,spec);poner(root/('items-'+items[:12]+'.zip'),raw)
 guardar(root/'geo-drive.json',dict(mini=str(mini),pin=job,script=name,code=fp,source=q['source'],archive=q['archive'],package=q['package']))
 guardar(root/'ficha.json',dict(mundo=datos['mundo'],mapa=datos['mapa'],modelo=dato('GR01')['modelo'],control=PROBE[2],origen=ficha('GR01')['origen'],velocidad_objetivo_kmh=18,metros=30,casos=2,envio=job))
 for n,u in files.items():poner(root/n,u)
 print(job[:12],fp[:12],m['log'],enlace(stage)[2])
def enlace(stage):
 f=bo.plant.ANT/'enlace.py'
 assert sha(f)==HEN
 spec=importlib.util.spec_from_file_location('transporte_sedan',f)
 u=importlib.util.module_from_spec(spec);spec.loader.exec_module(u)
 u.P=carpeta_coche(stage)
 mf,v,pin,py,pyhash,d=u.job('drive');a=read(u.P/'ficha.json')
 assert pin==a['envio'] and v['graph']['package']==a['mapa'] and v['graph']['wrp']==a['mundo']and v['mission']['task']=='drive'
 return u,v,pin,d
def operar(op,stage):
 u,v,pin,d=enlace(stage)
 if op in ('start','task','retire'):
  if op=='start':
   s=u.desk()
   assert s['desktop']and not s['games']and read(u.P/d/'installed.json')['job']==pin and len(sys.argv)==3
  return u.schedule('drive',op)
 if op=='envio':
  p=bo.pt.enlace(stage)
  assert read(p[0].P/p[2]/'installed.json')['addons']==v['graph']['addons']
  return u.stage('drive')
 assert op in ('estado','retorno')
 s=u.state('drive',10)
 if op=='estado':
  print(len(s['controllers']),[{k:x[k]for k in ('event','state','rows','at','seconds','terminal','clean','status')if k in x}for x in s['events']]);return
 eventos=[x for x in s['events']if x.get('event')=='INDEX']
 assert len(eventos)==1 and not s['controllers']
 idx=u.read(u.fetch(d+'/index.json',eventos[0]['pin']))
 assert idx['job']==pin and idx['files']
 for k,h in idx['files'].items():
  assert re.fullmatch(r'[a-zA-Z0-9_\-.]+[.](?:json|jsonl|log|RPT)',k),k
  u.fetch(d+'/'+k,h)
 print('Recibidos',len(idx['files']),idx['run'],idx['clean'],idx['terminal'],flush=True)
if __name__=='__main__':
 op=sys.argv[1]
 if op=='preparar':preparar(sys.argv[2])
 elif op=='medir':
  m,s,p=consignas('baltic_paso_zf_000000000000');print(m['task'],len(s),len(p))
  print(len(giro_grano(mundo().h,False)))
 else:operar(op,sys.argv[2])
