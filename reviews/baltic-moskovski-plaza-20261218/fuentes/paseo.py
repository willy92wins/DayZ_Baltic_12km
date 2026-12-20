"""Recorrido a pie y vistas de la plaza ya emplazada. Mismo mando y mismos límites que en la visita exterior."""
from pasos_plaza import estudiar,RUTA_PIE
from arrabal import *
import subprocess
sys.path.insert(0,str(W/'tools/playtest'))
from attach_navmesh import read_pbo
PR=EXTERIOR/'fuentes/prueba'
TOOLS=Path('C:/Program Files (x86)/Steam/steamapps/common/DayZ Tools/Bin')
def comparativas():
 ret={}
 for n,ids in [('visita07',['V01','V08','V09']),('visita08',['V02'])]:
  h=EXTERIOR/'evidencia'/n
  a=read(h/'prueba.json')
  doc,=[x for x in MADRE['visitas']if x['visita']==n]
  assert sha(h/'prueba.json')==doc['prueba'] and a['run']==doc['run']
  for k in ids:
   q=a['imagenes'][k]
   ret[k]=[local(q['pies'])[:2],local(q['foco'])]
 return ret
def encuadres():
 antes=comparativas()
 return [
  ('V01','Desde el andén 1',*antes['V01']),
  ('V02','El número 7 y su buzón',*antes['V02']),
  ('V03','La calle que viene del norte',(-24.44,10.05),(-20.67,-1.15,.85)),
  ('V04','El quiosco y la vuelta del jardín',(-18.69,-19.14),(-27.53,-18.48,1.14)),
  ('V05','El regreso por los abedules',(-29.05,-20.58),(-16.42,-15.09,2.98)),
  ('V06','Llegada por la acera',(-28.13,1.17),(-21.26,2.39,.89)),
  ('V07','Al salir del vestíbulo',(.23,-6.99),(-3.76,-19.09,.84)),
  ('V08','El pie de la rampa',*antes['V08']),
  ('V09','El frente desde la calle de servicio',*antes['V09']),
  ('V10','El paseo de los viajeros',(-3.76,-17.07),(.30,-8.16,1.74)),
  ('V11','La espera bajo el abedul',(-2.36,-11.89),(-9.83,-11.07,1.04)),
  ('V12','El jardín del ala cerrada',(2.98,-10.65),(10.53,-12.13,1.09)),
  ('V13','El carro de equipajes',(13.83,-9.64),(16.98,-7.59,.98)),
  ('V14','La acera trasera',(19.12,8.48),(.18,7.61,1.46)),
  ('V15','Hacia la plaza desde la madera',(-4.366,-27.92),(-5.14,-17.83,.08))]
def terrenos(q,src):
 nivel,_,_=estudiar(src,T/read(src/'referencia.json')['piezas'])
 return nivel(q,True)
def vistas(rows,src):
 niv,ob,_=estudiar(src,T/read(src/'referencia.json')['piezas'])
 pos=np.vstack([q[2]for q in rows])
 z,alt,sup=niv(pos,True)
 for q,p,h,u in zip(rows,pos,z,sup):
  libre=min((sh.Point(p).distance(v),k)for k,v in ob.items() if not v.is_empty)
  print(q[0],p.round(2),u,round(h,3),round(libre[0],2),libre[1],flush=True)
  assert libre[0]>.43,(q[0],libre)
def txt(row):return ' '.join('%.7f'%x for x in row)
def fill(stage,src,tag,only=False):
 rows=encuadres()
 if only:
  ids=only.split(',')
  base={row[0]:row for row in rows}
  rows=[base[key] for key in ids]
 vistas(rows,src)
 coords2=np.vstack([RUTA_PIE,[r[2]for r in rows]])
 hh,alt,source=terrenos(coords2,src)
 n=len(RUTA_PIE)
 pos=world(np.column_stack((coords2,hh))).round(7)
 assert n==13 and source[0]==19402514 and source[3]==19402512 and source[12]==19400036
 assert (hh-alt<1.46).all() and (hh-alt>-.01).all()
 apos=pos[:n]
 shots=[dict(id=k,feet=p.tolist(),target=world(t).round(7).tolist())for (k,_,_,t),p in zip(rows,pos[n:])]
 print('cámaras',[(x[0],int(s),float(round(y,2)))for x,s,y in zip(rows,source[n:],(hh-alt)[n:])])
 assert (alt[n:]+H0>3.9).all() and (alt[n:]+H0<6.2).all()
 assert 1<=len(rows)<=16
 assert (pos[:,0]>8730).all()and(pos[:,0]<8820).all() and (pos[:,2]>10015).all() and (pos[:,2]<10160).all()
 print('extensión',pos.min(0).round(2),pos.max(0).round(2))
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
   r=subprocess.run([str(s) for s in [TOOLS/exe,*args]],capture_output=True,timeout=60,creationflags=subprocess.CREATE_NO_WINDOW)
   put(stage/'control'/(Path(exe).stem+'.log'),r.stdout+b'\n'+r.stderr)
   assert r.returncode==0 and output.is_file(),(r.returncode,r.stdout[-180:])
 _,props,entries=read_pbo(pbo)
 expected={p.relative_to(addon).as_posix().lower():p.read_bytes() for p in addon.rglob('*') if p.is_file()}
 assert props['prefix']==pp and {k.lower():v for k,v in entries.items()}==expected and len(entries)==3 and expected['config.bin'].startswith(b'\0raP')
 assert init.stat().st_size>5000 and len(sites.read_text().splitlines())==len(shots)
 return dict(views=shots,log=log,header=stamp,terminal='END;'+str(len(shots)),files={f.name:sha(f)for f in [sites,init]},client_log=cl,foot=['@M01_foot_'+tag,pbo.name,sha(pbo)],walk=apos.tolist(),only_photos=bool(only))
def preparar(stage,sector='accesos/paquete02',native='accesos/sector02',con='accesos/piezas02',only=''):
 assert re.fullmatch(r'visita[0-9][0-9]',stage)
 s=T/stage
 m=read(T/sector/'Baltic-Moskovski.json')
 assert m['zip_releido'] and m['padre']==MAP and m['actualiza']==MAP and m['malla_sin_regenerar']
 assert m['mundo']==read(T/native/'pasos.json')['entrada']==read(T/native/'wrp.json')['wrp']
 save(T/native/'referencia.json',dict(piezas=con))
 tag=code((m['mapa']+stage+only).encode())[:12]
 ent=fill(s,T/native,tag,only)
 save(s/'entrada.json',dict(tag=tag,map=m['mapa'],sector=sector,native=native,mission=ent))
 print('Misión',tag,ent['foot'])
if __name__=='__main__':preparar(*sys.argv[1:])
