from comun import *
from importlib.util import module_from_spec,spec_from_file_location
# Tiempo de servidor y memoria durante la misma espera de la captura. No confundirlos con FPS de cliente.
perfil="""
    t0=time.monotonic()
    try:
        def muestra_procesos():
            output={}
            for peer in snap['processes']:
                proc=psutil.Process(peer['pid'])
                stamp=datetime.fromisoformat(peer['creation_time_utc'].replace('Z','+00:00')).timestamp()
                check(abs(proc.create_time()-stamp)<.02,'identity during sample')
                mem=proc.memory_info()
                cpu=proc.cpu_times()
                output[peer['role']]=dict(rss=mem.rss,private=mem.private,cpu=cpu.user+cpu.system,
                    read_bytes=proc.io_counters().read_bytes)
            return output
        trace=None;client_sample=None
        if aimed and ident in ('V03','V09','V11','V12','V14','V19','V20','V21','V27','V28','V29'):
            try:
                trace_start=await call('player_trace',mode='start',sample_hz=20,max_samples=224,timeout_s=2.0)
                data=trace_start.get('player_trace')or{}
                if data.get('mode')=='start' and data.get('trace_id') and data.get('active'):trace=data['trace_id']
                else:event('MEDIDA_NO_DISPONIBLE',site=ident,reason=trace_start.get('error_code'))
            except Exception as exc:event('SIN_CONTADOR',site=ident,reason=type(exc).__name__)
        a1=muestra_procesos()
        try:
            await asyncio.sleep(.60)
            obs=await call('server_perf',window_s=2.0,timeout_s=4.0)
        finally:
            if trace:
                try:
                    resp=await call('player_trace',mode='stop',trace_id=trace,timeout_s=2.4)
                    head=resp.get('player_trace')or{}
                    if head.get('trace_id')==trace and head.get('active') is False:
                        try:
                            if head.get('stop_reason')=='requested' and not head.get('overflow'):
                                reply=await call('player_trace',mode='read',trace_id=trace,limit=64,cursor=0,timeout_s=2.5)
                                page=reply.get('player_trace')or{}
                                if page.get('trace_id')==trace and page.get('mode')=='read' and page.get('count')==head.get('count'):
                                    rows=[[s['sequence'],s['tick'],s['monotonic_s'],s['pos']]for s in page['samples']]
                                    client_sample=dict(total=head['count'],samples=rows)
                                    event('MEDIDA_CLIENTE',site=ident,n=len(rows))
                        finally:
                            await call('player_trace',mode='clear',trace_id=trace,timeout_s=2.0)
                except Exception as exc:event('SIN_CONTADOR',site=ident,reason=type(exc).__name__)
        perf={k:v for k,v in obs.items() if isinstance(v,(float,bool,int)) and k in ('ok','fps','avg_fps','min_fps','window_s','samples','insufficient_samples','sample_count','duration_s','frames','entity_count','entities','players','players_count','actual_window_s','elapsed_s')}
        await asyncio.sleep(max(0.,3.55-(time.monotonic()-t0)))
        a2=muestra_procesos()
        elapsed=time.monotonic()-t0
        lines=rawrows(logs[0])
        ok=bool(lines and lines[-1].startswith('READY;'+ident+';'))
        record(loc/'recursos.jsonl',dict(site=ident,run=run,at=now(),fixed=ok,aim=aimed,pre=a1,post=a2,seconds=elapsed,server_perf=perf,cliente=client_sample))
    except Exception as exc:
        event('SIN_MEDIDA',site=ident,reason=type(exc).__name__)
    await asyncio.sleep(max(0.,3.6-(time.monotonic()-t0)))
"""
def construir(caja,hoja,ruta,plataformas=()):
 p=M/'fuentes/visor17.py'
 assert sha(p)=='148a2a6a7b3acd65dde70745bc2528040abd677fbc52e57bdee615c1da2b775a'
 src=p.read_text('utf8')
 os.environ['PAS_HOME']=str(D);os.environ['ORIG15']=str(W/'reviews/baltic-cierre-20261215')
 assert src.count("'Baltic-Margenes.json'")==1
 src=src.replace("'Baltic-Margenes.json'","'Baltic-Sectores.json'")
 assert src.count(" rb=runner.encode();fp=")==1
 src=src.replace(" rb=runner.encode();fp="," runner=replace(runner,'    await asyncio.sleep(3.6)\\n    succeeded',"+repr(perfil.rstrip()+'\n    succeeded')+")\n rb=runner.encode();fp=")
 if plataformas:
  punto=" files={'init.c':"
  assert src.count(punto)==1
  src=src.replace(punto,''.join(' init=replace(init,'+repr(a)+','+repr(b)+')\n'for a,b in plataformas)+punto)
 out=put(D/(('visor_sectores_medida_'+hoja+'.py') if not plataformas else 'visor_tablones_'+hoja+'.py'),src.encode())
 spec=spec_from_file_location('banco',out);v=module_from_spec(spec);spec.loader.exec_module(v)
 kit=D/hoja
 if not kit.exists():v.build(caja,hoja,ruta)
 h=read(kit/'geo-views.json');p=read(h['mini']);q=read(D/caja/(pack+'.json'))
 assert sha(h['mini'])==h['pin']and sha(kit/h['script'])==h['code']and sha(h['archive'])==q['mapa']==h['package']
 assert p['graph']['wrp']==q['mundo']and p['graph']['addons']==q['archivos']and p['graph']['navigation']==A['malla']
 lista=read(D/ruta)
 assert p['mission']['views']==[{k:r[k]for k in ('id','feet','target')}for r in lista]
 assert p['mission']['terminal']=='END;'+str(len(lista))
 assert p['runtime']['closure']=='a90dc00941f207cbe55e5b5a08b6dd0772261cde982b4fcd00496cc6b8b3015a'
 runner=(kit/h['script']).read_text('utf8')
 assert 'import datetime'in runner and 'psutil.Process'in runner and perfil.strip()in runner
 assert h['code']in (kit/'enlace.py').read_text('utf8') and "session_acquire_wait"in runner and "session_release"in runner and "final_close("in runner
 print('Verificado',h['pin'][:12],h['code'][:12],h['package'][:12],len(lista))
def generar(tag,hoja,cam):
 ids={'V'+str(k).zfill(2) for k in cam}
 t=read(D/'rutaB1.json');assert len(ids)==len(cam) and ids<={q['id']for q in t}
 for suf in ('','-sitios'):
  rows=read(D/('rutaB1'+suf+'.json'))
  save(D/('ruta'+tag+suf+'.json'),[v for v in rows if v['id']in ids])
 construir(tag,hoja,'ruta'+tag+'.json')
if __name__=='__main__':generar(sys.argv[1],sys.argv[2],list(map(int,sys.argv[3:])))
