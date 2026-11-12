from pathlib import Path
import hashlib,math,struct,time,types
import numpy as np
DEP=Path('E:/DayZ-Baltic-Build/baltic-resume-20261111/oprw32-consumer-execution/execution-source')
PINS={'reader.py':'d6cb2d86186e2bd7eb2745949c698dd4ba30712969c2a0cbf3978ffbd1feb0fd','lzo_prefix.py':'7437fb39e53c5c0bc86e5740fd40ddcbc06dec76e9180b5b5f268cb820a4df86'}
FRAMES=('raw_row','center_row','raw_column','center_column')

def need(v,why):
    if not v:raise ValueError(why)

def load_reader():
    modules={}
    for filename in ('lzo_prefix.py','reader.py'):
        p=DEP/filename;b=p.read_bytes();need(hashlib.sha256(b).hexdigest()==PINS[filename],'DECODER_PIN')
        m=types.ModuleType(filename[:-3]);m.__file__=str(p)
        if filename=='reader.py':m.lzo=modules['lzo_prefix.py']
        exec(compile(b,str(p),'exec'),m.__dict__);modules[filename]=m
    return modules['reader.py']

def parse(raw,dims,deadline):
    decoder=load_reader();r=decoder.Reader(raw,deadline);tx,tz,nx,nz,cell=dims
    count=r.u32();need(count<=10000,'CLASS_CAP');classes=[]
    for _ in range(count):
        name=r.string().decode('ascii');model=decoder.path_name(r.string(),'.p3d');position=r.take('<3f');opaque=r.take('<II')
        need(name.startswith('Land_') and all(math.isfinite(v) for v in position),'CLASS_PROFILE')
        classes.append({'name':name,'model':model,'position':position,'opaque':opaque})
    class_end=r.pos
    offsets=r.tree(4,tx,tz);object_size=r.u32();map_offsets=r.tree(4,tx,tz);map_size=r.u32()
    need(object_size%64==0 and (offsets<=object_size).all() and (offsets%64==0).all(),'OBJECT_OFFSETS')
    need((map_offsets<=map_size).all(),'MAP_OFFSETS')
    r.block(tx*tz);r.block(nx*nz);max_id=r.u32();road_size=r.u32();road_start=r.pos
    roads=[];counts=[];rr=decoder.Reader(bytes(r.blob(road_size)),deadline)
    for cell_index in range(tx*tz):
        count=rr.u32();need(count<=256 and len(roads)+count<=100000,'ROAD_COUNT');counts.append(count)
        for slot in range(count):
            n=rr.take('<H');need(0<n<=16,'POINT_COUNT')
            points=[rr.take('<3f') for _ in range(n)];types_=list(rr.blob(n));opaque=rr.take('<II')
            model=decoder.path_name(rr.string(),'.p3d');matrix=rr.matrix()
            need(all(math.isfinite(x) for p in points for x in p),'ROAD_FINITE')
            roads.append({'cell':cell_index,'slot':slot,'points':points,'types':types_,'opaque':opaque,'model':model,'matrix':matrix})
    need(rr.pos==road_size and r.pos==len(raw),'PREFIX_END')
    return {'classes':classes,'class_end':class_end,'roads':roads,'counts':counts,'road_start':road_start,'road_bytes':road_size,
            'object_size':object_size,'map_size':map_size,'max_id':max_id}

def verify_serialized(value,raw):
    # Independent encoders: original regions must match byte for byte. The
    # intermediate quadtree/LZO traversal remains a reused, identified decoder.
    data=bytearray(struct.pack('<I',len(value['classes'])))
    for c in value['classes']:
        data+=c['name'].encode('ascii')+b'\0'+c['model'].replace('/','\\').encode('ascii')+b'\0'
        data+=struct.pack('<3fII',*c['position'],*c['opaque'])
    need(bytes(data)==raw[:value['class_end']],'CLASS_ROUNDTRIP')
    data=bytearray();at=0
    for cell,count in enumerate(value['counts']):
        data+=struct.pack('<I',count)
        for slot in range(count):
            need(at<len(value['roads']),'ROAD_MISSING');row=value['roads'][at];at+=1
            need(row['cell']==cell and row['slot']==slot,'ROAD_CELL')
            need(len(row['points'])==len(row['types']),'ROAD_ARITY')
            data+=struct.pack('<H',len(row['points']))
            for p in row['points']:data+=struct.pack('<3f',*p)
            data+=bytes(row['types'])+struct.pack('<II',*row['opaque'])
            data+=row['model'].replace('/','\\').encode('ascii')+b'\0'+struct.pack('<12f',*row['matrix'])
    need(at==len(value['roads']),'ROAD_EXTRA')
    need(bytes(data)==raw[value['road_start']:],'ROAD_ROUNDTRIP')

def bind(roads,catalog,models,matrices,ids):
    byname={m['name']:m['index'] for m in catalog};links=[];used=set()
    for road in roads:
        need(road['model'] in byname,'MODEL_NOT_FOUND');index=byname[road['model']]
        rows=np.flatnonzero(models==index);want=struct.pack('<12f',*road['matrix'])
        matches=[int(i) for i in rows if matrices[i].astype('<f4').tobytes()==want]
        need(len(matches)==1,'POSE_AMBIGUOUS_OR_MISSING');row=matches[0]
        need(row not in used,'ROAD_DUPLICATE_INSTANCE');used.add(row)
        links.append({'pose_row':row,'model_index':index,'object_id':int(ids[row])})
    return links

def world_points(vertices,center,matrix):
    v=np.asarray(vertices,dtype=np.float64);c=np.asarray(center,dtype=np.float64);m=np.asarray(matrix,dtype=np.float64)
    need(v.ndim==2 and v.shape[1]==3 and c.shape==(3,) and m.shape==(12,) and np.isfinite(v).all() and np.isfinite(c).all() and np.isfinite(m).all(),'TRANSFORM_INPUT')
    for a in (v,c,m):need(np.array_equal(a,a.astype('<f4').astype('<f8')),'NOT_LITERAL_FLOAT32')
    need(np.max(np.abs(v),initial=0)<=100000 and np.max(np.abs(c),initial=0)<=100000 and np.max(np.abs(m[:9]))<=16 and np.max(np.abs(m[9:]))<=1e6,'TRANSFORM_CAP')
    out=np.empty((4,len(v),3),np.float64)
    for k,frame in enumerate(FRAMES):
        for pi,p in enumerate(v):
            for j in range(3):
                coefficients=[float(m[j*3+i if 'column' in frame else i*3+j]) for i in range(3)]
                terms=[float(p[i])*coefficients[i] for i in range(3)]+[float(m[9+j])]
                if frame.startswith('center'):terms += [float(c[i])*coefficients[i] for i in range(3)]
                out[k,pi,j]=math.fsum(terms)
    return out

def verify_points(actual,vertices,center,matrix):
    from decimal import Decimal as D,localcontext
    need(actual.shape==(4,len(vertices),3) and np.isfinite(actual).all(),'WORLD_SCHEMA')
    with localcontext() as ctx:
        ctx.prec=384
        matrix=[D.from_float(float(x)) for x in matrix];center=[D.from_float(float(x)) for x in center]
        for k,frame in enumerate(FRAMES):
            for pi,p in enumerate(vertices):
                p=[D.from_float(float(x)) for x in p]
                if k in (1,3):p=[a+b for a,b in zip(p,center)]
                for axis in range(3):
                    z=matrix[9+axis]
                    for i in range(3):z+=p[i]*matrix[axis*3+i if k>=2 else i*3+axis]
                    need(float(z)==actual[k,pi,axis],'WORLD_COORDINATE')
