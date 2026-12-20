"""Misión fotográfica aislada. No modifica ni el cliente habitual ni la misión de juego."""
from camaras_hitos import *
from paseo import PR,TOOLS,subprocess,read_pbo,txt
def fill(stage,src,tag,sel):
 rows,aux=tomas(src,sel)
 only=True
 shots=[dict(id=k,feet=p,target=t)for k,_,p,t in rows]
 assert 1<=len(rows)<=19 and not aux[0]['support']
 apos=np.tile(shots[0]['feet'],(13,1))
 save(stage/'orientacion.json',dict(run=tag,walk=apos,photos=shots,names={k:caption for k,caption,_,_ in rows},support=aux))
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
 legacy='        if (pos[0] < 8730 || pos[2] < 10015 || pos[0] > 8820 || pos[2] > 10160) return false;\n        if (g < 3.80 || g > 6.30 || pos[1] < g - 0.06 || pos[1] > g + 1.50) return false;'
 assert s.count(legacy)==1 and len(shots)==len(aux)
 bounds=['        bool located = false;']
 for shot,p in zip(shots,aux):
  h=p['ground']
  bounds.append('        if (vector.DistanceSq(pos, "'+txt(shot["feet"])+'") < 0.0004 && g > %.5f && g < %.5f) located = true;'%(h-.145,h+.145))
 bounds.append('        if (!located || g < 1.20 || pos[1] < g - 0.15 || pos[1] > g + 25.55) return false;')
 s=s.replace(legacy,'\n'.join(bounds))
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
def preparar(stage,sec='paquete01',nt='nativo01',only=''):
 assert re.fullmatch('visita[0-9][0-9]',stage)
 s=T/stage
 sector=Z/sec;actual=Z/nt
 m=read(sector/'Baltic-Tres-Hitos.json')
 assert m['zip_releido'] and m['padre']==MAP and m['actualiza']==MAP and m['malla_sin_regenerar']
 assert m['mundo']==read(actual/'pasos.json')['entrada']==read(actual/'wrp.json')['wrp']
 tag=code((m['mapa']+stage+only).encode())[:12]
 ent=fill(s,actual,tag,only.split(',')if only else None)
 save(s/'entrada.json',dict(tag=tag,map=m['mapa'],sector=str(sector),native=str(actual),mission=ent))
 print('Misión',tag,ent['foot'])
if __name__=='__main__':preparar(*sys.argv[1:])
