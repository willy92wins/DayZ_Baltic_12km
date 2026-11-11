"""Read-only post-run comparison; generated extras never promote a preparation."""
from pathlib import Path
import hashlib,json,os,stat,time

ROOT=Path(r'E:\DayZ-Baltic-Build\baltic-resume-20261111')
MANIFEST=Path(r'E:\DayZ-Baltic-Build\shape-repair-20261025\road-c1b-local-author-20261029\contract.json')
PIN='b7d335883f33629f8e9fc1f1b98018dadb2cb95541a33a643f6805a3bcb3d1c6'

def digest(path,until):
    before=path.stat();identity=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)
    for part in [path,*path.parents]:
        value=part.lstat()
        if stat.S_ISLNK(value.st_mode) or getattr(value,'st_file_attributes',0)&1024:raise ValueError('REPARSE')
    if before.st_size>134217728:raise ValueError('CAP')
    h=hashlib.sha256()
    with path.open('rb') as stream:
        if identity(os.fstat(stream.fileno()))!=identity(before):raise ValueError('IDENTITY')
        while True:
            if time.monotonic()>=until:raise TimeoutError('BUDGET')
            block=stream.read(1048576)
            if not block:break
            h.update(block)
        if identity(os.fstat(stream.fileno()))!=identity(before):raise ValueError('IDENTITY')
    if identity(path.stat())!=identity(before):raise ValueError('IDENTITY')
    return {'bytes':before.st_size,'sha256':h.hexdigest()}

def main():
    out=ROOT/'native-side-effect-audit';out.mkdir(exist_ok=False);begin=time.monotonic();until=begin+120
    result={'status':'INCOMPLETE','comparison':'existing control files and newly generated extras only',
            'matched':0,'changed':[],'missing':[],'extras':[],'claims':{'prepared_pair_verified_now':False}}
    try:
        raw=MANIFEST.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=PIN:raise ValueError('MANIFEST_PIN')
        wanted={x['dest']:x for x in json.loads(raw)['files'] if x['scope'] in ['common','control']}
        base=ROOT/'prepared-current/work/control/root'
        for rel,item in wanted.items():
            path=base/rel
            if not path.is_file():result['missing'].append(rel);continue
            actual=digest(path,until)
            if any(actual[key]!=item[key] for key in ['bytes','sha256']):result['changed'].append({'path':rel,**actual})
            else:result['matched']+=1
        count=0
        for path in base.rglob('*'):
            count+=1
            if count>16384:raise ValueError('ENTRY_CAP')
            if path.is_file():
                rel=path.relative_to(base).as_posix()
                if rel not in wanted:result['extras'].append({'path':rel,**digest(path,until)})
        result['expected_files']=len(wanted)
        result['status']='EXPECTED_FILES_UNCHANGED_WITH_EXTRAS' if not result['changed'] and not result['missing'] else 'EXPECTED_FILE_DIFFERENCE'
    except Exception as exc:result['reason']=type(exc).__name__+':'+str(exc)
    result['seconds']=time.monotonic()-begin
    with (out/'report.json').open('x',encoding='utf-8') as stream:json.dump(result,stream,indent=2)
    print(json.dumps({**{k:result[k] for k in ['status','matched','seconds']},
                      'extra_files':len(result['extras']),'changed':len(result['changed']),
                      'extra_bytes':sum(x['bytes'] for x in result['extras'])}),flush=True)
    return 0 if result['status']=='EXPECTED_FILES_UNCHANGED_WITH_EXTRAS' else 2

if __name__=='__main__':raise SystemExit(main())
