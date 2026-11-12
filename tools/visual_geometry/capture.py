"""Snapshot current vanilla payloads; preserve historical identities separately."""
from pathlib import Path
import hashlib,json,os,struct,sys,time

HISTORY=Path('E:/DayZ-Baltic-Build/shape-repair-20261025')
ADDONS=Path('C:/Program Files (x86)/Steam/steamapps/common/DayZ/Addons')
PINS={
 'catalog.json':('geometry-payload-discovery-resolved-20261028/all-models.json','ae1a5ff7559435c804836b519b308555396732c94125acbd2e32b0937e543eea'),
 'old-models.json':('collision-scene-b2a-r1-20261028/models.json','e31abb351c6696cd720635a58f265c31f15b7e75a0ced9cd01ad4d9aa26a5349'),
 'old-bindings.json':('geometry-payload-discovery-resolved-20261028/payload-bindings.json','bf858c8ff13a10500fbcfc6ec08d40e48db54a1675e5fc51d175663acf44d825'),
 'reader-pins.json':('deployed-surface-prototypes-20261028/inputs.json','dcfaef386a9eecb70d33f1252658a590e77f11bcc7b2831e96c39936485b4292'),
 'old-surfaces.npz':('deployed-surface-prototypes-20261028/surface-prototypes.npz','4c976c5fcf1d29213588a23489b29d56629aa5bd8824c3fcfa350df5c266f73f')}
MAX_PAYLOAD=64*1024*1024

def need(ok,why):
    if not ok: raise ValueError(why)

def digest(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def norm(s):
    return s.replace('\\','/').strip('/').lower()

def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:f.write(data)

def save_json(path,obj):save(path,(json.dumps(obj,indent=2,allow_nan=False)+'\n').encode())

def exact(f,n):
    b=f.read(n);need(len(b)==n,'TRUNCATED');return b

def string(f):
    b=bytearray()
    for _ in range(4096):
        c=exact(f,1)
        if c==b'\0':return b.decode('utf-8')
        b.extend(c)
    raise ValueError('STRING_CAP')

def table(f,length):
    # Pure helper adapted from deployed_surface_inventory_ev112.py:51-73.
    props={}; entries={}
    for _ in range(100002):
        raw=string(f);mime,original,reserved,stamp,size=struct.unpack('<5I',exact(f,20))
        if not raw:
            if mime==0x56657273:
                for _ in range(1024):
                    key=string(f)
                    if not key:break
                    need(key not in props,'DUP_PROPERTY');props[key]=string(f)
                else:raise ValueError('PROPERTY_CAP')
                continue
            need(not any((mime,original,reserved,stamp,size)),'SENTINEL');break
        key=norm(raw)
        need(not raw.startswith(('/', '\\')) and ':' not in raw and all(p not in ('','.','..') for p in key.split('/')),'PATH')
        need(key not in entries,'DUP_ENTRY');entries[key]={'mime':mime,'size':size}
    else:raise ValueError('ENTRY_CAP')
    offset=f.tell()
    for entry in entries.values():
        entry['offset']=offset;offset+=entry['size'];need(offset<=length,'PAYLOAD_RANGE')
    return props,entries

def identity(p):
    s=p.stat();return (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)

def snapshot(out):
    out.mkdir(parents=True,exist_ok=False);started=time.monotonic();anchors={}
    for name,(rel,expected) in PINS.items():
        p=HISTORY/rel;before=identity(p);need(p.stat().st_size<=16*1024*1024,'ANCHOR_CAP')
        raw=p.read_bytes();need(hashlib.sha256(raw).hexdigest()==expected,'HISTORICAL_PIN:'+name)
        save(out/'backup'/name,raw);need(digest(out/'backup'/name)==expected and identity(p)==before,'BACKUP')
        anchors[name]={'source':str(p),'sha256':expected,'bytes':len(raw)}
    catalog=json.loads((out/'backup/catalog.json').read_bytes())
    old={v['name']:v for v in json.loads((out/'backup/old-models.json').read_bytes())}
    children=[v for v in json.loads((out/'backup/old-bindings.json').read_bytes()) if '/streambed/proxy/' in v['name']]
    roots=[v for v in catalog if v['group'] not in ('custom_pilot','custom_pond')]
    need(len(roots)==88 and len(children)==6,'UNIVERSE')
    rows=[]
    for v in roots:
        o=old[v['name']];rows.append({**v,'root_index':v['index'],'role':'root','package':Path(o['package']).name,'entry':o['entry'],'old_sha256':o['sha256']})
    for v in sorted(children,key=lambda v:v['name']):
        rows.append({'name':v['name'],'root_index':None,'role':'proxy','instances':0,'group':'proxy','package':v['package'],'entry':v['entry'],'old_sha256':v['sha256']})
    need(len({v['name'] for v in rows})==94,'DUP_MODEL')
    packages=[]
    for package in sorted({v['package'] for v in rows}):
        p=ADDONS/package;before=identity(p);sha=digest(p)
        need(before[2]<=2*1024**3,'PBO_CAP')
        with p.open('rb') as f:
            s=os.fstat(f.fileno());need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)==before,'HANDLE_ID')
            props,entries=table(f,before[2]);prefix=norm(props['prefix'])
            for i,row in enumerate(rows):
                if row['package']!=package:continue
                key=norm(row['entry']);need(prefix+'/'+key==row['name'],'PREFIX_BINDING');e=entries[key]
                need(e['mime']==0 and 8<=e['size']<=MAX_PAYLOAD,'PAYLOAD_ENCODING_SIZE')
                f.seek(e['offset']);raw=exact(f,e['size']);need(raw[:4]==b'ODOL','MAGIC')
                target='payloads/'+str(i)+'.p3d';save(out/target,raw)
                row.update(export_id=i,payload=target,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),version=struct.unpack_from('<I',raw,4)[0])
                row['matches_old_payload']=row['sha256']==row['old_sha256']
                need(digest(out/target)==row['sha256'],'PAYLOAD_BACKUP')
        need(identity(p)==before and digest(p)==sha,'PACKAGE_CHANGED')
        packages.append({'path':str(p),'sha256':sha,'bytes':before[2],'prefix':prefix})
    reader={}
    for path,sha in json.loads((out/'backup/reader-pins.json').read_bytes())['reader'].items():
        p=Path(path);need(digest(p)==sha,'READER_PIN');target='reader/'+p.name;save(out/target,p.read_bytes())
        need(digest(out/target)==sha and digest(p)==sha,'READER_BACKUP');reader[target]=sha
    result={'schema':1,'epoch':'installed-2026-11-12','status':'CURRENT_PAYLOADS_SNAPSHOTTED',
      'roots':88,'models':rows,'packages':packages,'anchors':anchors,'reader':reader,
      'seconds':time.monotonic()-started,'limits':{'payload_bytes':MAX_PAYLOAD,'models':256},
      'claims':{'historical_payload_equivalence':False,'native_acceptance':False}}
    save_json(out/'manifest.json',result)
    print(json.dumps({'status':result['status'],'models':len(rows),'changed':sum(not v['matches_old_payload'] for v in rows),'seconds':result['seconds']}))

if __name__=='__main__':snapshot(Path(sys.argv[1]))
