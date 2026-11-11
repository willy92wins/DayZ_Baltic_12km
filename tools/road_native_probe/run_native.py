"""One-shot native probe supervisor, followed by the independent observer."""

from pathlib import Path

import hashlib,json,os,subprocess,sys,time

sys.path.insert(0,'E:/DayZ-Baltic-Build/shape-repair-20261025/dry-road-build-dependencies-20261028')

import psutil

def save(p,v):
    with Path(p).open('xb') as f:f.write((json.dumps(v,indent=2)+'\n').encode());f.flush();os.fsync(f.fileno())

def hashrow(p):
    p=Path(p);s=p.stat();i=lambda t:[t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns];h=hashlib.sha256();n=0
    if s.st_size>33554432:raise ValueError('METADATA_CAP')
    with p.open('rb') as f:
        if i(os.fstat(f.fileno()))!=i(s):raise ValueError('IDENTITY')
        while True:
            b=f.read(1048576)
            if not b:break
            n+=len(b)
            if n>33554432:raise ValueError('METADATA_CAP')
            h.update(b)
        if i(os.fstat(f.fileno()))!=i(s):raise ValueError('IDENTITY')
    if i(p.stat())!=i(s) or n!=s.st_size:raise ValueError('IDENTITY')
    return {'bytes':n,'sha256':h.hexdigest(),'identity':i(s)}

def run(command,cwd,dest,seconds,rsscap,diskroot=None):
    dest=Path(dest);dest.mkdir();start=time.monotonic();owned={};peak=0;diskpeak=0;reason=None;nextdisk=0
    with (dest/'stdout').open('xb') as stdout,(dest/'stderr').open('xb') as stderr:
        child=subprocess.Popen(command,cwd=cwd,stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,creationflags=0x08000000)
        p=psutil.Process(child.pid);owned[p.pid]=p.create_time();birth=owned[p.pid]
        save(dest/'running.json',{'command':command,'root_pid':p.pid,'root_birth':birth,'seconds':seconds})
        def live():
            result=[]
            for pid,t in list(owned.items()):
                try:
                    q=psutil.Process(pid)
                    if q.create_time()==t and q.is_running():result.append(q)
                except psutil.NoSuchProcess:pass
            return result
        try:
            while True:
                for q in live():
                    try:
                        for node in q.children(recursive=True):owned[node.pid]=node.create_time()
                    except psutil.NoSuchProcess:pass
                active=live();rss=0
                for q in active:
                    try:rss+=q.memory_info().rss
                    except psutil.NoSuchProcess:pass
                peak=max(peak,rss);elapsed=time.monotonic()-start
                if elapsed>=seconds:reason='TIMEOUT';break
                if rss>rsscap:reason='MEMORY_LIMIT';break
                if diskroot and elapsed>=nextdisk and Path(diskroot).exists():
                    count=0;size=0
                    for file in Path(diskroot).rglob('*'):
                        count+=1
                        if count>32768:raise ValueError('ENTRY_CAP')
                        if file.is_file():size+=file.stat().st_size
                    diskpeak=max(size,diskpeak);nextdisk=elapsed+1
                    if size>2147483648:reason='DISK_LIMIT';break
                if any((dest/n).stat().st_size>33554432 for n in ['stdout','stderr']):reason='STREAM_CAP';break
                if child.poll() is not None and not active:break
                time.sleep(.10)
        except Exception as e:reason='SUPERVISOR:'+type(e).__name__+':'+str(e)
        finally:
            for q in reversed(live()):
                try:
                    if q.create_time()==owned[q.pid]:q.kill()
                except psutil.NoSuchProcess:pass
            try:child.wait(timeout=5)
            except subprocess.TimeoutExpired:reason='DRAIN_TIMEOUT'
        psutil.wait_procs(live(),timeout=5)
        retired=not live()
    r={'command':command,'root_pid':child.pid,'root_birth':birth,'rc':child.returncode,'reason':reason,'seconds':time.monotonic()-start,'peak_rss':peak,'observed_disk_peak':diskpeak,'identities':owned,'owned_retired':retired,'stdout':{'path':str(dest/'stdout'),**hashrow(dest/'stdout')},'stderr':{'path':str(dest/'stderr'),**hashrow(dest/'stderr')}}
    save(dest/'completion.json',r);return r


def require(value,reason):
    if not value:raise ValueError(reason)


def execute(cfg,out,begin,config_pin):
    contract=Path(cfg['contract']);require(hashrow(contract)['sha256']==cfg['contract_sha256'],'CONTRACT_PIN')
    c=json.loads(contract.read_bytes());root=Path(c['root']);require(not root.exists(),'ROOT_EXISTS')
    for role in ['producer','consumer']:
        require(hashrow(cfg[role]['path'])['sha256']==cfg[role]['sha256'],'CODE_PIN')
    cmd=[sys.executable,'-I','-B','-X','utf8',cfg['producer']['path'],
         '--contract',str(contract),'--sha',cfg['contract_sha256']]
    producer=run(cmd,str(out),out/'producer',900,2684354560,root)
    require(producer['owned_retired'],'PRODUCER_NOT_RETIRED')
    left=1080-(time.monotonic()-begin);report=root/'report.json'
    if left<180 or not report.is_file():
        save(out/'result.json',{'status':'INCONCLUSIVE_OBSERVER_NOT_LAUNCHED',
                               'producer':producer,'remaining':left});return 2
    report_pin=hashrow(report)['sha256']
    # Reread the code/contract pins after native execution before trusting output.
    require(hashrow(contract)['sha256']==cfg['contract_sha256'],'CONTRACT_PIN')
    for role in ['producer','consumer']:
        require(hashrow(cfg[role]['path'])['sha256']==cfg[role]['sha256'],'CODE_PIN')
    cmd=[sys.executable,'-I','-B','-X','utf8',cfg['consumer']['path'],
         '--contract',str(contract),'--sha',cfg['contract_sha256'],
         '--report',str(report),'--report-sha',report_pin,'--out',str(out/'consumer.json')]
    consumer=run(cmd,str(out),out/'consumer',180,536870912)
    value=json.loads((out/'consumer.json').read_bytes()) if (out/'consumer.json').exists() else {}
    valid=all(row['rc']==0 and row['reason'] is None and row['owned_retired']
              for row in [producer,consumer])
    valid=valid and value.get('status')=='VERIFIED_COMPILE_PROBE_ONLY'
    valid=valid and value.get('contract_sha256')==cfg['contract_sha256']
    valid=valid and value.get('report_sha256')==report_pin
    elapsed=time.monotonic()-begin;valid=valid and elapsed<=1080
    result={'status':'VERIFIED_COMPILE_PROBE_ONLY' if valid else 'INCONCLUSIVE_PROBE_DIAGNOSTIC',
            'producer':producer,'consumer':consumer,'report_sha256':report_pin,
            'contract_sha256':cfg['contract_sha256'],'elapsed':elapsed,'config_sha256':config_pin,
            'code':{role:cfg[role] for role in ['producer','consumer']},
            'consumer_json':hashrow(out/'consumer.json') if (out/'consumer.json').exists() else None}
    save(out/'result.json',result)
    print(json.dumps({'status':result['status'],'producer_rc':producer['rc'],
                      'consumer_rc':consumer['rc'],'seconds':result['elapsed']}),flush=True)
    return 0 if valid else 2


def main():
    config=Path(sys.argv[1]);config_pin=hashrow(config)['sha256'];cfg=json.loads(config.read_bytes())
    out=Path(cfg['out']);out.mkdir();begin=time.monotonic()
    try:return execute(cfg,out,begin,config_pin)
    except Exception as exc:
        save(out/'result.json',{'status':'INCONCLUSIVE_DRIVER_ERROR','reason':type(exc).__name__+':'+str(exc),
             'config_sha256':config_pin,'elapsed':time.monotonic()-begin})
        return 2


if __name__=='__main__':sys.exit(main())
