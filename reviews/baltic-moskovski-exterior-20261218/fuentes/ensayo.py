"""Ensayo M01 con control acotado y anexo de diagnóstico separado de los tres PBO."""
from paso import *
from cabecera import MUELLE,EXTREMO,EXT,inside,carga
from contacto_vias import poligonos
from functools import lru_cache
import subprocess
sys.path.insert(0,str(W/'tools/playtest'))
from attach_navmesh import read_pbo
PR=R/'fuentes/prueba'
TOOLS=Path('C:/Program Files (x86)/Steam/steamapps/common/DayZ Tools/Bin')
def encuadres():
 # Mismo puesto y mismo objetivo en seis pares de comparación.
 d=read(T/'visita03/orientacion.json')
 mis={s['id']:(s['id'],d['names'][s['id']],tuple(local(s['feet'])[:2]),tuple(local(s['target'])))for s in d['photos']}
 return [mis['V01'],mis['V02'],
  ('V03','Postigo y remate de las ventanas',(13.392,-10.65),(10.32,-5.7,2.38)),
  ('V04','Herrajes de la topera y entrada',(.255,-29.22),(-.39,-24.531,.666)),
  ('V05','Banco junto a la curva',(-3.147,-39.62),(-4.537,-43.254,.934)),
  ('V06','Placas de la estación y vía 1',(-3.63,-55.067),(-5.964,-59.973,2.195)),
  mis['V07'],mis['V08'],mis['V09'],mis['V10'],
  ('V11','Recorrido desde el extremo del andén',(-2.528,-102.288),(-4.746,-89.035,1.108)),
  ('V12','Fachada norte y bajante',(18.159,13.725),(8.44,6.51,3.006))]
@lru_cache(None)
def andenes():
 ref=EXT/'nativoVias03'
 db=read(ref/'transito.json')
 assert db['entrada']==inside['mapa']
 rail=[];hormigon=[];acceso=[]
 for n in (MUELLE,EXTREMO):
  m,fn,b=carga(n);path=ref/'native/output'/(n+'.p3d')
  assert sha(path)==db['modelos'][n]['nuevo']
  o=od.ODOL.from_bytes(path.read_bytes(),strict=True)
  for k,p in poligonos(nearlod(o,3e15),fn):
   {'concrete_ext':hormigon,'wood_planks_ext':acceso,'gravel_small_ext':rail}[Path(k).stem].append(p)
 assert len(hormigon)==84 and len(acceso)==28 and len(rail)>90
 return [hormigon,acceso,rail]
def terrenos(q,src):
 obj=od.ODOL.from_bytes((src/'native/output'/(MOD+'.p3d')).read_bytes(),strict=True)
 model=triangulos(nearlod(obj,3e15))
 other=andenes()
 suelo=np.load(T/'alturas.npy')
 assert code(suelo.tobytes())==BASE['terreno']['alturas']
 alt=coords(suelo,xz(q))-H0
 capas=[alt,nivel(q,model),*(nivel(q,u) for u in other)]
 return np.maximum.reduce(capas),alt,np.argmax(capas,axis=0)
def txt(row):return ' '.join('%.7f'%x for x in row)
def fill(stage,src,tag,only=False):
 rows=encuadres()
 if only:
  assert rows[1][0]=='V02'
  rows=[rows[1],('V13','Entre los ventanales de la plaza',(-21.62,-2.36),(-18.485,.292,2.139))]
 coords2=np.vstack([RUTA_PIE,[r[2]for r in rows]])
 hh,alt,source=terrenos(coords2,src)
 n=len(RUTA_PIE)
 pos=world(np.column_stack((coords2,hh))).round(7)
 assert n==13 and source[0]==0 and source[3]==1 and source[12]==2
 assert (hh-alt<1.46).all() and (hh-alt>-.01).all()
 apos=pos[:n]
 shots=[dict(id=k,feet=p.tolist(),target=world(t).round(7).tolist())for (k,_,_,t),p in zip(rows,pos[n:])]
 print('cámaras',[(x[0],int(s),float(round(y,2)))for x,s,y in zip(rows,source[n:],(hh-alt)[n:])])
 assert (alt[n:]+H0>3.9).all() and (alt[n:]+H0<6.2).all()
 if only:assert len(rows)==2 and source[n]==source[n+1]==0
 else:assert len(rows)==12 and source[n]==source[n+4]==source[n+5]==source[n+10]==2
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
def preparar(stage,sector='bancoSala01',native='nativoSala01',only=''):
 assert re.fullmatch(r'visita[0-9][0-9]',stage)
 s=T/stage
 m=read(T/sector/'Baltic-Moskovski.json')
 assert m['zip_releido'] and m['padre']==BASE['mapa'] and m['actualiza']==inside['mapa'] and m['malla_sin_regenerar']
 tag=code((m['mapa']+stage+only).encode())[:12]
 ent=fill(s,T/native,tag,only=='solo')
 save(s/'entrada.json',dict(tag=tag,map=m['mapa'],sector=sector,native=native,mission=ent))
 print('Misión',tag,ent['foot'])
if __name__=='__main__':preparar(*sys.argv[1:])
