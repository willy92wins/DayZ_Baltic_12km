"""Bounded binary offsets for this four-LOD MLOD family; never reserializes tags."""
import struct
import numpy as np
from domain import need

def parse(data):
    need(12<=len(data)<=40*1024**2,'MLOD_SIZE');pos=0
    def take(size):
        nonlocal pos
        need(0<=size<=len(data)-pos,'MLOD_TRUNCATED');p=pos;pos+=size;return p
    def uint():return struct.unpack_from('<I',data,take(4))[0]
    def magic(value):need(data[take(4):pos]==value,'MLOD_MAGIC')
    def string():
        nonlocal pos
        end=data.find(b'\0',pos,min(len(data),pos+4096));need(end>=pos,'MLOD_STRING')
        value=bytes(data[pos:end]).decode('utf-8');pos=end+1;return value
    magic(b'MLOD');need(uint()==257 and uint()==4,'MLOD_HEADER');lods=[]
    for li in range(4):
        start=pos;magic(b'P3DM');major,minor=uint(),uint();npnt,nn,nf=uint(),uint(),uint();flags=uint()
        need(npnt<=10000 and nn<=13000 and nf<=13000,'LOD_CAP')
        po=take(npnt*16);no=take(nn*12)
        points=np.ndarray((npnt,4),dtype='<f4',buffer=data,offset=po)[:,:3].astype(float)
        normals=np.ndarray((nn,3),dtype='<f4',buffer=data,offset=no).astype(float)
        need(np.isfinite(points).all() and np.isfinite(normals).all(),'NONFINITE');faces=[]
        for fi in range(nf):
            count=uint();need(count==3,'TRIANGLE_ONLY');offset=take(64)
            ids=[];nis=[]
            for j in range(3):
                ix,ni=struct.unpack_from('<II',data,offset+16*j);need(ix<npnt and ni<nn,'FACE_INDEX');ids.append(ix);nis.append(ni)
            ff=uint();tex=string();mat=string();faces.append({'p':ids,'n':nis,'tex':tex,'mat':mat})
        magic(b'TAGG');tags=[]
        for _ in range(1600):
            active=data[take(1)];name=string();size=uint();payload=take(size);tags.append((name,payload,size,active))
            if name=='#EndOfFile#':need(size==0,'END_TAG');break
        else:raise ValueError('TAG_COUNT')
        res=struct.unpack_from('<f',data,take(4))[0]
        expected=(0,1e13,1e15,3e15)[li];need(abs(res-expected)<=abs(expected)*1e-7,'LOD_ORDER')
        lods.append({'points':points,'normals':normals,'faces':faces,'tags':tags,'point_offset':po,'normal_offset':no,'resolution':res,'start':start,'end':pos})
    need(pos==len(data),'TRAILING_BYTES');return lods

def patch_field(output,offset,values):
    raw=struct.pack('<'+'f'*len(values),*values)
    need(all(float(x)==float(y) for x,y in zip(values,struct.unpack('<'+'f'*len(values),raw))),'F32_POINT_LOSS')
    output[offset:offset+len(raw)]=raw
