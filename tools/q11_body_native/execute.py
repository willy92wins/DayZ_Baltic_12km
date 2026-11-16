"""Bound a BODY helper with the sealed own-process debugger and aggregate cap."""
from pathlib import Path
import importlib.util
import json
import os
import re
import sys
import time

HERE=Path(__file__).resolve().parent
WORK=HERE.parents[1]
sys.path.insert(0,str(HERE))
import body
import runtime

BASE=Path('E:/DayZ-Baltic-Build/baltic-q11-body-20261116')
DEBUG=WORK/'tools/road_source_diagnostic/debug_process.py'
RUNTIME=Path('E:/DayZ-Baltic-Build/baltic-resume-20261111/bed-compiled-20261112/execution-r0.json')


def execute_phase(label, args, runner=None):
    tick=time.monotonic()
    body.need(re.fullmatch('[a-z0-9-]{1,40}',label) is not None,'LABEL')
    body.need(body.sha(DEBUG)=='7d5aac6ae964539d482f0a64bf5d7e65427dc4d1fab9bf84373fda752b49cf30','OBSERVER_PIN')
    body.need(body.sha(RUNTIME)=='99b146151f3c84d112d3dad59c59651a6250df6444bf66b9d3b13e417f3b782c','RUNTIME_PINS')
    images=runtime.check_profile()
    BASE.mkdir(exist_ok=True)
    output=BASE/(label+'-process')
    body.need(not output.exists() and not (BASE/(label+'-execution.json')).exists(),'FRESH_PHASE')
    pins={str(p):body.sha(p) for p in HERE.iterdir() if p.is_file()}
    for p in BASE.glob('*-started.json'):
        body.need((BASE/(p.name.replace('-started.json','-execution.json'))).exists(),'UNKNOWN_PRIOR_BUDGET')
    receipts=[body.read(p) for p in BASE.glob('*-execution.json')]
    body.need(all(r['all_exited'] is True for r in receipts),'UNKNOWN_PRIOR_PROCESS_CLOSURE')
    prior=sum(r['seconds'] for r in receipts)
    body.need(prior<600,'AGGREGATE_BUDGET')
    cmd=[sys.executable,'-I','-B','-X','utf8',str(HERE/'run.py'),*args]
    def validate(r,previous):
        body.need(len(previous)<3 and images.get(r['exe'].lower())==r['image_sha256'],'IMAGE')
        if Path(r['exe']).name.lower()=='conhost.exe':
            body.need(r['cwd'].lower()=='c:\\windows' and len(r['argv'])==2 and re.fullmatch('0x[0-9a-fA-F]+',r['argv'][1]),'CONHOST')
        else:
            body.need(r['argv'][1:]==cmd[1:] and r['cwd']==str(WORK),'ARGV')
        body.need(not previous or r['parent_key'] in {p['key'] for p in previous},'LINEAGE')
    spec=importlib.util.spec_from_file_location('q11_body_debug',DEBUG)
    debug=importlib.util.module_from_spec(spec);spec.loader.exec_module(debug)
    with (BASE/(label+'-started.json')).open('x',encoding='utf-8') as f:
        json.dump(dict(command=cmd,started_epoch=time.time(),prior_seconds=prior),f)
        f.flush();os.fsync(f.fileno())
    receipt=dict(rc=None,reason='INCOMPLETE',all_exited=False,peak_rss_sampled=None,processes=0)
    try:
        result=(runner or debug.run)(cmd,WORK,output,min(180,600-prior-(time.monotonic()-tick)),validate,diskroot=BASE,rss_cap=2<<30)
        receipt.update({k:result[k] for k in ('rc','reason','all_exited','peak_rss_sampled')})
        receipt['processes']=len(result['processes'])
    except Exception as exc:
        receipt['reason']='EXCEPTION:'+type(exc).__name__
    finally:
        receipt.update(seconds=time.monotonic()-tick,prior_seconds=prior,source_pins=pins,
                       source_changes=[p for p,h in pins.items() if body.sha(p)!=h])
        body.dump(BASE/(label+'-execution.json'),receipt)
    print(json.dumps({k:v for k,v in receipt.items() if k!='source_pins'}),flush=True)
    body.need(receipt['rc']==0 and not receipt['reason'] and receipt['all_exited'] and not receipt['source_changes'],'PHASE_FAILED')


if __name__=='__main__':execute_phase(sys.argv[1],sys.argv[2:])
