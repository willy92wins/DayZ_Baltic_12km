"""Comprueba la cadena misión, PBO, arranque y cierre del mismo servidor."""
from banco13 import *
import re
def checked(path,pin):
 assert sha(path)==pin,path
 return get(path)
def receipt(task,part='a'):
 root=V/('banco-'+task+part)
 ctl=get(root/('geo-'+task+'.json'))
 pin=ctl['pin']
 plan=checked(Path(ctl['mini']),pin)
 assert sha(root/ctl['script'])==ctl['code']
 proof=root/'recibos'/(pin[:12]+'.json')
 r=get(proof);g=plan['graph'];m=plan['mission']
 assert task==r['task']==plan['task'] and r['job']==pin and r['script_sha256']==ctl['code']
 assert r['verdict']=='CLEAN_TERMINAL' and r['done'] and r['clean'] and not r['errors']
 assert r['terminal']==m['terminal'] and g['wrp']==WRP and g['package']==ctl['package']
 def f(k):
  e=r['files'][k];p=Path(e['path'])
  assert p==root/r['rel']/k and p.resolve()==p and sha(p)==e['sha256'] and p.stat().st_size==e['bytes']
  return p
 status=r['session_status']
 assert status['ok'] and status['self']=='none' and status['matching']==0 and not status['pending'] and not status['ownedAlive'] and not status['degraded']
 idx,inst,conf,start,close=[get(f(k+'.json'))for k in ('index','installed','checked','run','close')]
 assert idx['job']==inst['job']==pin and idx['clean'] and idx['terminal']
 assert r['run']==idx['run']==status['run']==conf['run']==start['run_id']==close['run']==close['close']['run_id']
 assert close['released']['ok'] and close['post']==dict(ok=True,self='none',matching=0) and close['close']['run_retired'] and close['close']['graceful']
 assert start['phase']=='completed' and start['mode']=='server' and start['before']==start['after'] and start['before']['server_run_id']==r['run']
 proc,=start['before']['processes']
 # native_process_guard.py:80–90. Identidad de la ruta. validate() del controlador comprueba aparte el binario.
 diag=Path('C:/Program Files (x86)/Steam/steamapps/common/DayZ/DayZDiag_x64.exe')
 assert proc['role']=='server' and proc['identity_scheme']=='psutil-argv-v2' and proc['executable_sha256']==code(b'psutil-exe-v2\0'+str(diag).casefold().encode())
 assert start['server_boot']['complete'] and start['server_boot']['script_errors']==0
 assert inst==conf['before']==dict(conf['after'],stamp=None) and conf['completed'] and inst['bridge']==BRIDGE
 assert inst['files']==m['files'] and inst['addons']==g['addons'] and inst['mission']==m['mission']==start['request']['mission']
 assert inst['extra_mods']==start['request']['extra_mods'] and inst['mod']==g['mod'] and not start['request']['takeover']
 pkg=V/'mundo04'/('privado' if task=='gen' else 'final')/'verified.json';meta=get(pkg)
 assert meta['sha256']==g['package'] and g['addons']==meta['addon_sha256'] and meta['wrp_sha256']==WRP
 assert (task=='gen')==g['reused_navmesh'] and (task!='gen')==g['navigation_generation_bound_to_wrp']==meta['regenerated']
 assert g['navigation']==meta['navmesh'] and (task=='gen' or g['source']==sha(pkg))
 assert idx['files']=={k:v['sha256'] for k,v in r['files'].items()if k!='index.json'}
 rpt=f(conf['rpt']['file']);assert sha(rpt)==conf['rpt']['sha']
 log=rpt.read_bytes().decode('utf-8-sig',errors='replace')
 assert all(x.lower()in log[:100000].lower()for x in [*inst['extra_mods'],m['mission']])
 notes=[s.strip()[:195] for s in log.splitlines() if re.search(r'(?:navmesh|[.]nm\b|cannot open object.+baltic|cannot load.+baltic|script error|error compiling|exception code)',s,re.I) and not re.search(r'(-mod=|-profiles=|command line|\.exe\s)',s,re.I)]
 record=dict(job=pin,run=r['run'],receipt=sha(proof),path=str(proof),rpt=sha(rpt),rpt_notes=notes[:18],rpt_matches=len(notes),
        server=proc['pid'],closed=True,script_errors=0,controller=inst['controller'],terminal=m['terminal'],mission=m['files'],package=g['package'],navigation=g['navigation'],wrp=WRP)
 return f,record,plan,start
