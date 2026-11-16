"""Bound a BODY helper with the sealed own-process debugger and aggregate cap."""
from pathlib import Path
import importlib.util
import json
import re
import sys
import time

HERE=Path(__file__).resolve().parent
WORK=HERE.parents[1]
sys.path.insert(0,str(HERE))
import body

BASE=Path('E:/DayZ-Baltic-Build/baltic-q11-body-20261116')
DEBUG=WORK/'tools/road_source_diagnostic/debug_process.py'
RUNTIME=Path('E:/DayZ-Baltic-Build/baltic-resume-20261111/bed-compiled-20261112/execution-r0.json')


def main():
    label=sys.argv[1]
    body.need(re.fullmatch('[a-z0-9-]{1,40}',label) is not None,'LABEL')
    body.need(body.sha(DEBUG)=='7d5aac6ae964539d482f0a64bf5d7e65427dc4d1fab9bf84373fda752b49cf30','OBSERVER_PIN')
    body.need(body.sha(RUNTIME)=='99b146151f3c84d112d3dad59c59651a6250df6444bf66b9d3b13e417f3b782c','RUNTIME_PINS')
    images=body.read(RUNTIME)['runtime_pins']
    BASE.mkdir(exist_ok=True)
    output=BASE/(label+'-process')
    body.need(not output.exists() and not (BASE/(label+'-execution.json')).exists(),'FRESH_PHASE')
    pins={str(p):body.sha(p) for p in HERE.iterdir() if p.is_file()}
    prior=sum(body.read(p)['seconds'] for p in BASE.glob('*-execution.json'))
    body.need(prior<600,'AGGREGATE_BUDGET')
    cmd=[sys.executable,'-I','-B','-X','utf8',str(HERE/'run.py'),*sys.argv[2:]]
    def validate(r,previous):
        body.need(len(previous)<3 and images.get(r['exe'].lower())==r['image_sha256'],'IMAGE')
        if Path(r['exe']).name.lower()=='conhost.exe':
            body.need(r['cwd'].lower()=='c:\\windows' and len(r['argv'])==2 and re.fullmatch('0x[0-9a-fA-F]+',r['argv'][1]),'CONHOST')
        else:
            body.need(r['argv'][1:]==cmd[1:] and r['cwd']==str(WORK),'ARGV')
        body.need(not previous or r['parent_key'] in {p['key'] for p in previous},'LINEAGE')
    spec=importlib.util.spec_from_file_location('q11_body_debug',DEBUG)
    debug=importlib.util.module_from_spec(spec);spec.loader.exec_module(debug)
    result=debug.run(cmd,WORK,output,min(180,600-prior),validate,diskroot=BASE,rss_cap=2<<30)
    receipt={k:result[k] for k in ('rc','reason','seconds','all_exited','peak_rss_sampled')}
    receipt.update(processes=len(result['processes']),prior_seconds=prior,source_pins=pins,
                   source_changes=[p for p,h in pins.items() if body.sha(p)!=h])
    body.dump(BASE/(label+'-execution.json'),receipt)
    print(json.dumps({k:v for k,v in receipt.items() if k!='source_pins'}),flush=True)
    body.need(receipt['rc']==0 and not receipt['reason'] and receipt['all_exited'] and not receipt['source_changes'],'PHASE_FAILED')


if __name__=='__main__':main()
