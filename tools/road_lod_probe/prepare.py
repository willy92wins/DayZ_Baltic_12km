"""Bind saved face indices to native LOD queries; no fresh ODOL extraction."""
from pathlib import Path
import hashlib,json,struct,time,types,uuid

BASE=Path('E:/DayZ-Baltic-Build/baltic-resume-20261111')
OLD=Path('E:/DayZ-Baltic-Build/shape-repair-20261025')
ROOT=BASE/'runtime-lod-20261112'
HERE=Path(__file__).resolve().parent
H=('raw_row','raw_column','origin_row','origin_column')
def need(value,reason):
    if not value:raise ValueError(reason)
def sha(b):return hashlib.sha256(b).hexdigest()
def save(p,v):
    with p.open('x',encoding='utf-8') as f:json.dump(v,f,indent=2)
def f32(v):return struct.unpack('<f',struct.pack('<f',v))[0]

def main():
    helper=BASE/'oprw32-consumer-execution/execution-source/consume.py';raw=helper.read_bytes()
    need(sha(raw)=='eb1f1e41fbd0047ec2563429bdb88dbc482274db0c515bab2803a83d962abb8c','READER_PIN')
    m=types.ModuleType('reader');exec(compile(raw,str(helper),'exec'),m.__dict__)
    deadline=time.monotonic()+90;pins=[]
    def read(p,expected):
        n=p.stat().st_size;need(n<=8388608,'JSON_CAP')
        row={'path':str(p),'bytes':n,'sha256':expected}
        value=json.loads(m.read_pin(row,deadline,n));pins.append(row);return value
    recipe=read(OLD/'road-b2-recipe-inputs-r1-20261029/recipe.json','af3ee39595c6b0f96d799a54de95833151eb97df99e50bb5e33ffb2332c8c210')
    faces=read(OLD/'road-b2-recipe-20261029/world-faces-private.json','48666b12612d382dedfd81ae584181ff7468d2227805a029423d117146525037')
    prior=read(BASE/'runtime-pivot-20261112/runtime/receipt.json','6d50ccd361a4f479f685ed5217b0f57e5b8869f8d5bf3675c4dc37b2d96d4fa4')
    capture=read(BASE/'runtime-pivot-20261112/runtime/candidate-capture.json','0d04aff1d4183d39cc6f61092550f4234e8ecdc068ffc80ddfb1f4acba440ac0')
    need(prior['status']=='PAIR_CAPTURED' and capture['m_Status']=='CAPTURED','PRIOR_GATE')
    objects=[];specs=[];face_count=0
    for instance in recipe['instances']:
        local=read(Path(instance['faces']),instance['sha256'])
        selected=[r for r in local['lods'] if r['role']=='Roadway'];need(len(selected)==1,'LOCAL_LOD')
        lod=selected[0];byid={r['face']:r for r in lod['faces']};need(len(byid)==len(lod['faces']),'FACE_ID')
        points={};world={h:{} for h in H};face_count+=len(byid)
        for face in lod['faces']:
            need(len(face['xyz'])==len(face['vertex_indices']),'VERTEX_ARITY')
            for index,p in zip(face['vertex_indices'],face['xyz']):
                need(type(index) is int and 0<=index<256 and (index not in points or points[index]==p),'INDEX_LOCAL')
                points[index]=p
        for h in H:
            selected=[r for r in faces if (r['instance'],r['role'],r['hypothesis'])==(instance['name'],'Roadway',h)]
            need(len(selected)==1,'WORLD_LOD')
            remote={r['face']:r for r in selected[0]['faces']};need(set(remote)==set(byid),'FACE_SET')
            for face_id,face in byid.items():
                need(len(face['vertex_indices'])==len(remote[face_id]['xyz']),'WORLD_VERTEX_ARITY')
                for index,p in zip(face['vertex_indices'],remote[face_id]['xyz']):
                    need(index not in world[h] or world[h][index]==p,'INDEX_WORLD')
                    world[h][index]=p
        indices=sorted(points);need(0<len(indices)<=256,'POINT_COUNT')
        shape='dz/structures/roads/'+local['model'].lower()
        native=[o for o in capture['m_Objects'] if o['m_Shape']==shape];need(len(native)==1,'PRIOR_OBJECT')
        objects.append({'shape':shape,'indices':indices,'local':{'raw':[points[i] for i in indices],
                        'origin':[[f32(points[i][j]+local['bounding_center'][j]) for j in range(3)] for i in indices]},
                        'world':{h:[world[h][i] for i in indices] for h in H},'transform':native[0]['m_Transform'],
                        'source_lod':lod['lod'],'model_sha256':local['sha256'],'faces':len(byid),
                        'index_source':{'kind':'B0_saved_ODOL_face_vertex_indices','faces_path':instance['faces'],
                                        'faces_sha256':instance['sha256'],'model_sha256':local['sha256']}})
        specs.append({'m_Shape':shape,'m_Indices':indices})
    need(len(objects)==3 and face_count==20 and sum(len(o['indices']) for o in objects)==26,'COVERAGE')
    nonce=str(uuid.uuid4());ROOT.mkdir();dest=ROOT/'prepared';dest.mkdir()
    source=(HERE/'init.c').read_bytes()
    with (dest/'init.c').open('xb') as f:f.write(source)
    save(dest/'lod-input.json',{'m_Nonce':nonce,'m_World':'baltic_trial','m_Objects':specs})
    package=prior['arms'][1]
    need(package['package_sha256']=='52af727ce488e656c33a41672a3ac009fc5ea6caba6f0980e6e3e53b638a3c20','PACKAGE')
    save(dest/'contract.json',{'schema':'baltic-native-lod-v1','status':'PREPARED_NOT_RUN','nonce':nonce,'world':'baltic_trial',
                             'hypotheses':H,'tolerance_m':.03,'objects':objects,'inputs':pins,
                             'init_sha256':sha(source),'input_sha256':sha((dest/'lod-input.json').read_bytes()),
                             'package_sha256':package['package_sha256'],'prior_receipt_sha256':pins[2]['sha256']})
    print(json.dumps({'status':'PREPARED_NOT_RUN','vertices':26,'faces':20,'nonce':nonce}))

if __name__=='__main__':main()
