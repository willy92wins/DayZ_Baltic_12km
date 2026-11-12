"""Fixed-profile WRP position delta and streamed, byte-preserving PBO patch."""
from pathlib import Path
import hashlib,struct
from core import need,sha,pin
START=16829521;COUNT=2578398;STRIDE=64
WORLD=Path('E:/DayZ-Baltic-Build/shape-repair-20261025/package-kit7-fc-world-20261026/compiled/narva_trial/baltic_trial.wrp')
WORLD_SHA='0da63d3f258923e784a62bcb59bb1d7f2ab99866816f530bfe73cd4211b23254'
WORLD_PBO=Path('C:/Program Files (x86)/Steam/steamapps/common/DayZ/!Workshop/@BalticBridgeLod20261112/Addons/narva_trial.pbo')
WORLD_PBO_SHA='10e09e3fbec79e786db65e5e9f5bd9e4f5ed7d7efc8121cbbab87c4bf266f9bc'

def copy_file(p,q):
    q.parent.mkdir(parents=True,exist_ok=True)
    with Path(p).open('rb') as f,q.open('xb') as g:
        while block:=f.read(4*1024**2):g.write(block)
    need(sha(p)==sha(q),'COPY_HASH');return pin(q)
def segment_hash(p,offset,size,algorithm='sha256'):
    h=hashlib.new(algorithm)
    with Path(p).open('rb') as f:
        f.seek(offset)
        while size:
            b=f.read(min(size,4*1024**2));need(b,'SEGMENT_EOF');h.update(b);size-=len(b)
    return h.digest()
def pbo_header(path):
    size=Path(path).stat().st_size;need(size>42,'PBO_SIZE')
    with Path(path).open('rb') as f:
        def string():
            raw=bytearray()
            while len(raw)<1024:
                b=f.read(1);need(b,'PBO_EOF')
                if b==b'\0':return raw.decode('ascii')
                raw+=b
            raise ValueError('PBO_STRING')
        table=[];props={};header=False;seen=set()
        while True:
            name=string();data=f.read(20);need(len(data)==20,'PBO_RECORD');mime,original,reserved,timestamp,n=struct.unpack('<5I',data)
            if not name:
                if mime==0x56657273:
                    need(not header and not table and not any((original,reserved,timestamp,n)),'PBO_HEADER');header=True
                    while True:
                        key=string()
                        if not key:break
                        need(key not in props and len(props)<16,'PBO_PROPERTY');props[key]=string()
                    continue
                need(header and not any((mime,original,reserved,timestamp,n)),'PBO_TERMINATOR');break
            key=name.replace('\\','/');need(header and mime==0 and reserved==0 and original in (0,n),'PBO_ENCODING');need(not key.startswith('/') and ':' not in key and all(v not in ('','.','..') for v in key.split('/')),'PBO_PATH');need(key.lower() not in seen and len(table)<20000,'PBO_DOMAIN');seen.add(key.lower());table.append((key,n))
        offset=f.tell();entries={}
        for key,n in table:entries[key]={'offset':offset,'bytes':n};offset+=n
        need(offset+21==size,'PBO_LENGTH');f.seek(offset);footer=f.read(21);need(footer[0]==0 and footer[1:]==segment_hash(path,0,offset,'sha1'),'PBO_FOOTER')
    return props,entries
def sorted_patches(patches,length):
    rows=sorted(patches,key=lambda r:r['offset']);end=0
    for r in rows:
        a,b=bytes.fromhex(r['before']),bytes.fromhex(r['after']);need(len(a)==len(b)>0 and a!=b,'PATCH_SIZE');need(end<=r['offset'] and r['offset']+len(a)<=length,'PATCH_RANGE');end=r['offset']+len(a)
    return rows
def write_delta(source,dest,patches):
    rows=sorted_patches(patches,Path(source).stat().st_size)
    with Path(source).open('rb') as f:
        for r in rows:f.seek(r['offset']);need(f.read(len(bytes.fromhex(r['before'])))==bytes.fromhex(r['before']),'PATCH_SOURCE')
    copy_file(source,dest)
    with dest.open('r+b') as f:
        for r in rows:f.seek(r['offset']);f.write(bytes.fromhex(r['after']))
def verify_delta(source,dest,patches):
    length=Path(source).stat().st_size;need(Path(dest).stat().st_size==length,'DELTA_LENGTH');rows=sorted_patches(patches,length)
    with Path(source).open('rb') as a,Path(dest).open('rb') as b:
        cursor=0
        for r in rows+[{'offset':length,'before':'','after':''}]:
            left=r['offset']-cursor
            while left:
                size=min(left,4*1024**2);x,y=a.read(size),b.read(size);need(len(x)==size and x==y,'DELTA_COMPLEMENT');left-=size
            before,after=bytes.fromhex(r['before']),bytes.fromhex(r['after']);need(a.read(len(before))==before and b.read(len(after))==after,'DELTA_VALUE');cursor=r['offset']+len(before)
    return len(rows)
def pose_patches(world,changes,ids,models,matrices,byid):
    result=[]
    with Path(world).open('rb') as f:
        for change in changes:
            index=[i for i in range(len(ids)) if int(ids[i])==change['id']];need(len(index)==1,'WRP_ID');row=index[0];offset=START+row*STRIDE;f.seek(offset);record=struct.unpack('<II12fII',f.read(64));old=list(record[2:14]);new=change['after']
            need(record[0]==change['id'] and record[1]==int(models[row])==byid[change['id']]['index'] and old==matrices[row].tolist(),'WRP_ROW_BINDING');need(old[9:]==change['before'] and old[9]==new[0] and old[11]==new[2] and old[10]!=new[1],'Y_ONLY_POSE')
            result.append({'id':change['id'],'row':row,'offset':offset+48,'before':struct.pack('<f',old[10]).hex(),'after':struct.pack('<f',new[1]).hex()})
    need(len(result)==2 and len({r['id'] for r in result})==2,'POSE_DELTA_CENSUS');return result
