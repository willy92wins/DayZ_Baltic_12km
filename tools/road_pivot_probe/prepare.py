"""Bind the independent saved B0/B2 data and author only disposable probe inputs."""
from pathlib import Path
import hashlib
import json
import struct
import uuid

from shapely import wkt
from shapely.geometry import Point

BASE = Path('E:/DayZ-Baltic-Build/baltic-resume-20261111')
OLD = Path('E:/DayZ-Baltic-Build/shape-repair-20261025')
HERE = Path(__file__).resolve().parent
HYPOTHESES = ('raw_row','raw_column','origin_row','origin_column')
PREFIX = 'dz/structures/roads/'


def need(value, reason):
    if not value:
        raise ValueError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(path, value):
    with path.open('x',encoding='utf-8') as stream:
        json.dump(value,stream,indent=2)


def f32(x):
    return struct.unpack('<f',struct.pack('<f',x))[0]


def prepare(dest):
    pins=[]
    def read(path, expected):
        data=path.read_bytes()
        need(len(data)<=8388608 and sha(data)==expected,'PIN:'+str(path))
        pins.append({'path':str(path),'bytes':len(data),'sha256':expected})
        return json.loads(data)
    recipe=read(OLD/'road-b2-recipe-inputs-r1-20261029/recipe.json','af3ee39595c6b0f96d799a54de95833151eb97df99e50bb5e33ffb2332c8c210')
    faces=read(OLD/'road-b2-recipe-20261029/world-faces-private.json','48666b12612d382dedfd81ae584181ff7468d2227805a029423d117146525037')
    need(len(faces)==24,'B2_COVERAGE')
    scene={h:[wkt.loads(next(v['footprint_wkt'] for v in faces if
             (v['instance'],v['role'],v['hypothesis'])==(row['name'],'Roadway',h)))
             for row in recipe['instances']] for h in HYPOTHESES}
    objects=[]; expected=[]; queries=[]; checks=[]
    for index, row in enumerate(recipe['instances']):
        model=read(Path(row['faces']),row['sha256'])
        local={}; predicted={h:{} for h in HYPOTHESES}
        bank={}
        for lod in model['lods']:
            for face in lod['faces']:
                for p in face['xyz']:
                    local[tuple(p)]=None
            for h in HYPOTHESES:
                candidates=[v for v in faces if (v['instance'],v['role'],v['hypothesis'])==(row['name'],lod['role'],h)]
                need(len(candidates)==1,'B2_ROW')
                other=candidates[0]
                need(len(other['faces'])==len(lod['faces']),'B2_FACES')
                for a,b in zip(lod['faces'],other['faces']):
                    need(a['face']==b['face'] and len(a['xyz'])==len(b['xyz']),'B2_FACE_ORDER')
                    for lp,wp in zip(a['xyz'],b['xyz']):
                        key=tuple(lp)
                        need(key not in predicted[h] or predicted[h][key]==wp,'INCONSISTENT_VERTEX')
                        predicted[h][key]=wp
                if lod['role']=='Roadway':
                    need({p[1] for face in other['faces'] for p in face['xyz']}=={200.0},'NONPLANAR_PROFILE')
                    bank[h]=(wkt.loads(other['footprint_wkt']),other['faces'])
        keys=sorted(local)
        shape=PREFIX+model['model'].lower()
        origin=[[f32(p[j]+model['bounding_center'][j]) for j in range(3)] for p in keys]
        objects.append({'m_Shape':shape,'m_Raw':[list(p) for p in keys],'m_Origin':origin})
        expected.append({'shape':shape,'source_id':19394564+index,
                         'world':{h:[predicted[h][p] for p in keys] for h in HYPOTHESES},
                         'local_faces':row['faces'],'model_sha256':model['sha256']})
        for h in HYPOTHESES:
            polygon,rawfaces=bank[h]
            proposed=[]
            for face in rawfaces:
                xyz=face['xyz']
                proposed.append(('face',face['face'],sum(p[0] for p in xyz)/len(xyz),sum(p[2] for p in xyz)/len(xyz)))
            x0,z0,x1,z1=polygon.bounds
            proposed.extend(('outside',i,x,z) for i,(x,z) in enumerate([(x0-1,z0-1),(x0-1,z1+1),(x1+1,z0-1),(x1+1,z1+1)]))
            for kind,faceid,x,z in proposed:
                x,z=f32(x),f32(z);point=Point(x,z)
                need(all(poly.boundary.distance(point)>.03 for polys in scene.values() for poly in polys),'AMBIGUOUS_PROBE_BOUNDARY')
                occupancy={test:[j for j,poly in enumerate(polys) if poly.contains(point)] for test,polys in scene.items()}
                need(all(len(v)<=1 for v in occupancy.values()),'AMBIGUOUS_INSTANCE_OVERLAP')
                query_id=len(queries)
                queries.append({'m_Index':query_id,'m_Position':[x,0,z]})
                checks.append({'query':query_id,'object':index,'origin_hypothesis':h,'kind':kind,'face':faceid,
                               'inside':{test:poly.contains(point) for test,(poly,_) in bank.items()},
                               'expected':{test:(v[0] if v else -1) for test,v in occupancy.items()},'height':200.0})
    need(len(objects)==3 and 0<len(queries)<=1024,'SCOPE')
    # Every pair must have at least one different expected occupancy: a common
    # positive surface alone could not distinguish an origin or handedness.
    for i,a in enumerate(HYPOTHESES):
        for b in HYPOTHESES[i+1:]:
            need(any(v['expected'][a]!=v['expected'][b] for v in checks),'NO_CONTACT_DISCRIMINATOR')
    dest.mkdir(exist_ok=False)
    arms=[]
    mission_source=(HERE/'init.c').read_bytes()
    for arm in ('control','candidate'):
        nonce=str(uuid.uuid4())
        folder=dest/arm;folder.mkdir()
        input_data={'m_Nonce':nonce,'m_Arm':arm,'m_World':'baltic_trial','m_Objects':objects,'m_Queries':queries}
        save(folder/'pivot-input.json',input_data)
        with (folder/'init.c').open('xb') as stream:stream.write(mission_source)
        arms.append({'arm':arm,'nonce':nonce,'mission_source':str(folder),
                     'input_sha256':sha((folder/'pivot-input.json').read_bytes()),'init_sha256':sha(mission_source)})
    contract={'schema':'baltic-road-pivot-v1','status':'PREPARED_NOT_EXECUTED','world':'baltic_trial',
              'tolerance_m':.03,'hypotheses':HYPOTHESES,'inputs':pins,'objects':expected,'queries':checks,'arms':arms,
              'limits':['No runtime acceptance without exact deployed package and captured native evidence.',
                        'View/Geom raycasts are not Roadway identity; use native GetSurface object handle.']}
    save(dest/'contract.json',contract)
    print(json.dumps({'status':contract['status'],'queries':len(queries),'vertices':[len(o['m_Raw']) for o in objects]}))


if __name__=='__main__':
    (BASE/'runtime-pivot-20261112').mkdir(exist_ok=True)
    prepare(BASE/'runtime-pivot-20261112/prepared')
