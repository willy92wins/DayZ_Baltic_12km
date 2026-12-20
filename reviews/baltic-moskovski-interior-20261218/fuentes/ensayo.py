"""Ensayo M01 con control acotado y anexo de diagnóstico separado de los tres PBO."""
from paso import *
import subprocess
sys.path.insert(0,str(W/'tools/playtest'))
from attach_navmesh import read_pbo
PR=R/'fuentes/prueba'
TOOLS=Path('C:/Program Files (x86)/Steam/steamapps/common/DayZ Tools/Bin')
OBSERVAR=[
 ('V01','Galería y calefacción',(-13.59,-2.548),(-10.51,-5.27,1.05)),
 ('V02','Equipaje junto a los bancos',(-5.147,2.788),(-2.586,5.222,.838)),
 ('V03','Entrada desde la plaza',(-17.35,4.76),(-5.3,-1.7,2.11)),
 ('V04','Reloj y taquillas',(-6.813,.54),(5.02,.08,4.31)),
 ('V05','Sala de espera hacia la ciudad',(2.62,-4.8),(-7.16,1.1,2.51)),
 ('V06','Salida hacia las vías',(-3.77,1.39),(.19,-6.11,1.82)),
 ('V07','Taquillas de cercanías',(1.254,-.29),(4.128,2.77,1.419)),
 ('V08','Ventanilla y billetes',(2.586,1.174),(4.369,2.964,1.393)),
 ('V09','Despacho y horarios',(1.718,.371),(5.759,-1.164,1.585)),
 ('V10','Bóveda y reloj suspendido',(-4.39,-2.62),(1.052,.41,6.52))]
def terrenos(q,src):
 obj=od.ODOL.from_bytes((src/'native/output'/(MOD+'.p3d')).read_bytes(),strict=True)
 model=triangulos(nearlod(obj,3e15))
 other=read(T/'anden.json')
 suelo=np.load(T/'alturas.npy')
 assert code(suelo.tobytes())==BASE['terreno']['alturas']
 alt=coords(suelo,xz(q))-H0
 capas=[alt,nivel(q,model),nivel(q,other['plataforma']),nivel(q,other['via'])]
 return np.maximum.reduce(capas),alt,np.argmax(capas,axis=0)
def txt(row):return ' '.join('%.7f'%x for x in row)
def fill(stage,src,tag,only=False):
 # El último pase repite solo los tres ángulos afectados y mira bajo cada tipo de dintel.
 rows=OBSERVAR
 if stage.name=='visita06':
  assert only
  rows=[r for r in OBSERVAR if r[0]in ('V01','V03','V05')]+[
   ('V11','Recibido del marco en la galería',(-11.716,-3.93),(-10.952,-5.52,3.85)),
   ('V12','Puerta hacia la plaza',(-16.007,3.619),(-18.21,4.445,3.09)),
   ('V13','Paso bajo el rótulo de la ciudad',(-4.109,2.52),(-6.348,3.684,3.162))]
  assert len(rows)==6
 coords2=np.vstack([RUTA_PIE,[r[2]for r in rows]])
 hh,alt,source=terrenos(coords2,src)
 n=len(RUTA_PIE)
 pos=world(np.column_stack((coords2,hh))).round(7)
 assert n==13 and source[0]==0 and source[3]==1 and source[12]==2
 assert (hh-alt<1.46).all() and (hh-alt>-.01).all()
 apos=pos[:n]
 shots=[dict(id=k,feet=p.tolist(),target=world(t).round(7).tolist())for (k,_,_,t),p in zip(rows,pos[n:])]
 print('cámaras',[(x[0],int(s),float(round(y,2)))for x,s,y in zip(rows,source[n:],(hh-alt)[n:])])
 assert list(source[n:])==[1]*len(rows) and max(abs(hh[n:]-.075))<1e-4
 save(stage/'orientacion.json',dict(run=tag,walk=apos,photos=shots,names={k:caption for k,caption,_,_ in rows},local=coords2,z=hh,ground=alt,support=source))
 mission=stage/'mision'
 sites=put(mission/'sites.csv',(''.join(f"{r['id']};{txt(r['feet'])};{txt(r['target'])};{r['id']}\n"for r in shots)).encode())
 stamp=f'BALTIC_M01;{tag};BalticTrial;{sha(sites)};{len(shots)}'
 old=PREV/'evidencia/visitaB/mision/init.c'
 assert sha(old)=='0487b91c481e2b3417e075ba259725428a0b310621a876905b70b0790b730fab'
 main=old.read_text('utf-8-sig').split('// All control')[0].strip()
 s=(PR/'init.c.in').read_text('utf8')
 log='baltic_m01_'+tag+'.log'
 cl='baltic_m01_c_'+tag+'.log'
 s=s.replace('SERVER_LOG',log).replace('TRACE_START',stamp).replace('TOTAL_VIEWS',str(len(shots))).replace('"WALK_START"','"'+txt(apos[0])+'"')
 if only:s=s.replace('m_M01First = tick;','m_M01First = tick;\n            M01EndWalk("PHOTOS_ONLY");')
 assert s.count('.SetPosition(')==1 and '.SetPosition(' not in s.split('void M01Photos(')[0]
 init=put(mission/'init.c',(main+'\n\n'+s).encode('utf-8'))
 a=(PR/'pasos.c.in').read_text('utf8').replace('// WAYPOINTS','\n        '.join(f'if (id == {i}) return "{txt(p)}";'for i,p in enumerate(apos)))
 b=(PR/'cliente.c.in').read_text('utf8').replace('CLIENT_LOG',cl).replace('STAMP_RUN',tag)
 assert '.SetPosition(' not in a+b and 'WAYPOINTS' not in a
 pp='baltic_m01_foot_'+tag
 addon=stage/'control'/pp
 put(addon/'scripts/4_World/M01Steps.c',a.encode())
 put(addon/'scripts/5_Mission/M01Client.c',b.encode())
 config=(W/'tools/navigation/prepare_continuous_pursuit.py').read_text('utf8').split("config='''")[1].split("'''")[0]
 assert 'files[]={"PREFIX/scripts/4_World"}' in config and 'files[]={"PREFIX/scripts/5_Mission"}'in config
 cpp=put(stage/'control/config.cpp',config.replace('PREFIX',pp).encode())
 addons=stage/'control/Addons'
 addons.mkdir(exist_ok=True)
 pbo=addons/(pp+'.pbo')
 for exe,args,output in [('CfgConvert/CfgConvert.exe',['-bin','-dst',addon/'config.bin',cpp],addon/'config.bin'),('PboUtils/FileBank.exe',['-property','prefix='+pp,'-property','product=dayz ugc','-dst',addons,addon],pbo)]:
  if not output.is_file():
   r=subprocess.run([str(s) for s in [TOOLS/exe,*args]],capture_output=True,timeout=60)
   put(stage/'control'/(Path(exe).stem+'.log'),r.stdout+b'\n'+r.stderr)
   assert r.returncode==0 and output.is_file(),(r.returncode,r.stdout[-180:])
 _,props,entries=read_pbo(pbo)
 expected={p.relative_to(addon).as_posix().lower():p.read_bytes() for p in addon.rglob('*') if p.is_file()}
 assert props['prefix']==pp and {k.lower():v for k,v in entries.items()}==expected and len(entries)==3 and expected['config.bin'].startswith(b'\0raP')
 assert init.stat().st_size>5000 and len(sites.read_text().splitlines())==len(shots)
 return dict(views=shots,log=log,header=stamp,terminal='END;'+str(len(shots)),files={f.name:sha(f)for f in [sites,init]},client_log=cl,foot=['@M01_foot_'+tag,pbo.name,sha(pbo)],walk=apos.tolist(),only_photos=bool(only))
def preparar(stage,sector='bancoSala01',native='nativoSala01',only=''):
 assert re.fullmatch(r'visita[0-9][0-9]',stage)
 s=T/stage
 m=read(T/sector/'Baltic-Moskovski.json')
 assert m['zip_releido'] and m['padre']==BASE['mapa'] and m['actualiza']==PRIMERA['mapa'] and m['malla_sin_regenerar']
 tag=code((m['mapa']+stage+only).encode())[:12]
 ent=fill(s,T/native,tag,only=='solo')
 save(s/'entrada.json',dict(tag=tag,map=m['mapa'],sector=sector,native=native,mission=ent))
 print('Misión',tag,ent['foot'])
if __name__=='__main__':preparar(*sys.argv[1:])
