"""Byte roundtrip of the complete table plus an earlier 17818-pose reference."""
from pathlib import Path
import hashlib,json,struct,sys,time,zipfile
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build import need,sha,write_json,PINS,ROOT

def load_arrays(out,manifest):
    arrays={};total=0
    for key in ('ids','model','matrix','shape','reserved'):
        name=key+'.npy';p=out/name;pin=manifest['outputs'][name];total+=pin['bytes']
        need(p.stat().st_size==pin['bytes'] and sha(p)==pin['sha256'],'ARRAY_PIN')
        need(total<=192*1024**2,'ARRAY_CAP');arrays[key]=np.load(p,mmap_mode='r',allow_pickle=False)
    n=manifest['count'];need(0<n<=3000000,'COUNT_CAP')
    for key,arr in arrays.items():
        need(arr.shape==((n,12) if key=='matrix' else (n,)) and arr.dtype==np.dtype('<f4' if key=='matrix' else '<u4'),'ARRAY_SCHEMA')
    return arrays

def verify_content(arrays,catalog,model_blob,expected_region_hash):
    ids=arrays['ids'];models=arrays['model'];matrix=arrays['matrix'];n=len(ids)
    need(np.all(ids>0) and len(np.unique(ids))==n,'IDS_UNIQUE')
    need(np.all(models<len(catalog)),'MODEL_RANGE');need(np.isfinite(matrix).all(),'MATRIX_FINITE')
    need(np.all(arrays['reserved']==0),'RESERVED')
    count=struct.unpack_from('<I',model_blob)[0];need(count==len(catalog),'MODEL_TABLE_COUNT')
    offset=4;names=[]
    for i in range(count):
        end=model_blob.index(b'\0',offset);names.append(model_blob[offset:end].decode('ascii').replace('\\','/').lower());offset=end+1
    need(offset==len(model_blob),'MODEL_TABLE_END')
    need([v['index'] for v in catalog]==list(range(count)) and names==[v['name'] for v in catalog],'MODEL_TABLE_NAMES')
    need(np.bincount(models,minlength=count).tolist()==[v['instances'] for v in catalog],'MODEL_COUNTS')
    # The independent encoder uses struct, not the producer's structured dtype.
    h=hashlib.sha256();record=struct.Struct('<II12fII');buffer=bytearray(65536*64)
    for begin in range(0,n,65536):
        end=min(begin+65536,n)
        for i in range(begin,end):
            record.pack_into(buffer,(i-begin)*64,int(ids[i]),int(models[i]),*matrix[i].tolist(),int(arrays['shape'][i]),int(arrays['reserved'][i]))
        h.update(memoryview(buffer)[:(end-begin)*64])
    need(h.hexdigest()==expected_region_hash,'REGION_ROUNDTRIP');return h.hexdigest()

def verify_reference(arrays,ref):
    order=np.argsort(arrays['ids']);ordered=arrays['ids'][order];wanted=ref['ids']
    need(len(np.unique(wanted))==len(wanted),'REFERENCE_DUPLICATE')
    positions=np.searchsorted(ordered,wanted);need(np.all(positions<len(ordered)),'REFERENCE_MISSING')
    selected=order[positions];need(np.array_equal(arrays['ids'][selected],wanted),'REFERENCE_IDS')
    need(np.array_equal(arrays['model'][selected],ref['model_index']),'REFERENCE_MODELS')
    need(arrays['matrix'][selected].tobytes()==ref['matrix'].tobytes(),'REFERENCE_MATRICES')
    return len(wanted)

def consume(out,receipt=None):
    started=time.monotonic();manifest=json.loads((out/'manifest.json').read_bytes())
    need(manifest['count']==2578398 and manifest['models']==5509 and manifest['object_range']==[16829521,181846993]
         and manifest['model_range']==[15122159,15353563],'PINNED_PROFILE')
    for name,(rel,size,digest) in PINS.items():
        p=out/'backup'/name;need(p.stat().st_size==size and sha(p)==digest,'BACKUP_PIN')
        need(sha(ROOT/rel)==digest,'SOURCE_CHANGED')
    arrays=load_arrays(out,manifest);catalog=json.loads((out/'backup/catalog.json').read_bytes())
    with (out/'backup/world.wrp').open('rb') as f:
        f.seek(15122159);model_blob=f.read(231404);f.seek(16829521);h=hashlib.sha256();left=165017472
        while left:
            data=f.read(min(left,8*1024**2));need(data,'SOURCE_TRUNCATED');h.update(data);left-=len(data)
    need(h.hexdigest()==manifest['region_sha256'],'REGION_PIN')
    verify_content(arrays,catalog,model_blob,h.hexdigest())
    with zipfile.ZipFile(out/'backup/reference.npz') as z:need(sum(v.file_size for v in z.infolist())<=4*1024**2,'REFERENCE_CAP')
    with np.load(out/'backup/reference.npz',allow_pickle=False) as z:ref={k:z[k] for k in ('ids','model_index','matrix')}
    need(ref['ids'].shape==(17818,) and ref['matrix'].shape==(17818,12) and ref['matrix'].dtype==np.dtype('<f4'),'REFERENCE_SCHEMA')
    matched=verify_reference(arrays,ref)
    result={'status':'ALL_POSES_ROUNDTRIP_VERIFIED','count':len(arrays['ids']),'models':len(catalog),'reference_exact':matched,
      'region_sha256':h.hexdigest(),'manifest_sha256':sha(out/'manifest.json'),'seconds':time.monotonic()-started,
      'native_acceptance':False,'world_frame_verified':False,'table_locator_independently_proved':False}
    write_json(receipt or out/'consumed.json',result);print(json.dumps(result))

if __name__=='__main__':consume(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else None)
