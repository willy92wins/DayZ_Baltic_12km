"""Export only the object table of one pinned compiled WRP; no generic locator."""
from pathlib import Path
import hashlib,json,struct,sys,time
import numpy as np

ROOT=Path('E:/DayZ-Baltic-Build/shape-repair-20261025')
COUNT=2578398;START=16829521;END=181846993;MODEL_START=15122159;MODEL_BYTES=231404
PINS={
 'world.wrp':('package-kit7-fc-world-20261026/compiled/narva_trial/baltic_trial.wrp',223102089,'0da63d3f258923e784a62bcb59bb1d7f2ab99866816f530bfe73cd4211b23254'),
 'catalog.json':('geometry-payload-discovery-resolved-20261028/all-models.json',760622,'ae1a5ff7559435c804836b519b308555396732c94125acbd2e32b0937e543eea'),
 'table-report.json':('collision-scene-b2a-r1-20261028/report.json',3602,'ea708b068ee5053c215ed0d80225f3efccb5b3cf13e2c7efceac256cbe29be45'),
 'reference.npz':('deployed-surface-prototypes-20261028/instances.npz',229845,'6c0ae3b5b9dc9bbcbb9333bd8c6877ac0ed914a3508ea543d0af5f01829f6e37')}
DTYPE=np.dtype([('ids','<u4'),('model','<u4'),('matrix','<f4',(12,)),('shape','<u4'),('reserved','<u4')])

def need(ok,why):
    if not ok:raise ValueError(why)

def sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def write_json(path,value):
    with path.open('x',encoding='utf-8') as f:json.dump(value,f,indent=2,allow_nan=False)

def read_pin(path,size,expected):
    before=path.stat();need(before.st_size==size<=256*1024**2,'INPUT_SIZE')
    raw=path.read_bytes();after=path.stat()
    need((before.st_ino,before.st_size,before.st_mtime_ns)==(after.st_ino,after.st_size,after.st_mtime_ns),'INPUT_CHANGED')
    need(len(raw)==size and hashlib.sha256(raw).hexdigest()==expected,'INPUT_PIN');return raw

def extract_table(raw,start,end,count):
    need(0<=start<=end<=len(raw) and end-start==count*64,'TABLE_RANGE')
    rows=np.frombuffer(raw,dtype=DTYPE,count=count,offset=start)
    need(np.all(rows['ids']>0) and len(np.unique(rows['ids']))==count,'IDS')
    need(np.isfinite(rows['matrix']).all() and np.all(rows['reserved']==0),'MATRIX_OR_RESERVED')
    return rows

def check_catalog(rows,catalog,model_blob):
    need([c['index'] for c in catalog]==list(range(len(catalog))),'CATALOG_INDEX')
    need(len({c['name'] for c in catalog})==len(catalog),'CATALOG_NAMES')
    expected=struct.pack('<I',len(catalog))+b''.join(c['name'].replace('/','\\').encode('ascii')+b'\0' for c in catalog)
    need(model_blob==expected,'MODEL_TABLE_NAMES')
    need(np.all(rows['model']<len(catalog)),'MODEL_INDEX')
    need(np.bincount(rows['model'],minlength=len(catalog)).tolist()==[c['instances'] for c in catalog],'MODEL_COUNTS')

def build(out):
    start_time=time.monotonic();out.mkdir(parents=True,exist_ok=False);backup=out/'backup';backup.mkdir();anchors={}
    for name,(rel,size,expected) in PINS.items():
        source=ROOT/rel;raw=read_pin(source,size,expected)
        with (backup/name).open('xb') as f:f.write(raw)
        need(sha(backup/name)==expected and sha(source)==expected,'BACKUP_VERIFY')
        anchors[name]={'source':str(source),'bytes':size,'sha256':expected}
        del raw
    catalog=json.loads((backup/'catalog.json').read_bytes());report=json.loads((backup/'table-report.json').read_bytes())
    need(report['reader']['table']==[START,END] and report['reader']['stride']==64 and report['scene_instances']==COUNT and report['scene_models']==5509,'HISTORICAL_TABLE_BINDING')
    raw=read_pin(backup/'world.wrp',*PINS['world.wrp'][1:]);need(raw[:8]==b'OPRW'+struct.pack('<I',32),'WRP_PROFILE')
    rows=extract_table(raw,START,END,COUNT);check_catalog(rows,catalog,raw[MODEL_START:MODEL_START+MODEL_BYTES])
    outputs={}
    for field in DTYPE.names:
        name=field+'.npy'
        with (out/name).open('xb') as f:np.save(f,rows[field],allow_pickle=False)
        outputs[name]={'bytes':(out/name).stat().st_size,'sha256':sha(out/name)}
    need(sum(v['bytes'] for v in outputs.values())<=192*1024**2,'OUTPUT_CAP')
    manifest={'schema':1,'status':'PINNED_COMPILED_POSES_EXPORTED','count':COUNT,'models':5509,
      'object_range':[START,END],'model_range':[MODEL_START,MODEL_START+MODEL_BYTES],
      'region_sha256':hashlib.sha256(memoryview(raw)[START:END]).hexdigest(),'anchors':anchors,'outputs':outputs,
      'seconds':time.monotonic()-start_time,'native_acceptance':False,
      'limits':['Fixed region of one pinned historical WRP, not a general OPRW decoder.','Matrices are compiled bytes; frame/pivot interpretation and current asset placement not certified.']}
    write_json(out/'manifest.json',manifest)
    print(json.dumps({k:manifest[k] for k in ('status','count','models','seconds')}))

if __name__=='__main__':build(Path(sys.argv[1]))
