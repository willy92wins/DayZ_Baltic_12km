"""Native Roadway vertex observation versus independently saved B0/B2 faces."""
from pathlib import Path
import hashlib,json,math,sys

H=['raw_row','raw_column','origin_row','origin_column']
def need(value,reason):
    if not value:raise ValueError(reason)
def finite(x):return type(x) in (int,float) and math.isfinite(x)
def close(a,b,tol):return isinstance(a,list) and len(a)==len(b) and all(finite(x) and finite(y) and abs(x-y)<=tol for x,y in zip(a,b))
def vectors(a,b,tol):return isinstance(a,list) and len(a)==len(b) and all(close(x,y,tol) for x,y in zip(a,b))

def judge(c,doc):
    need(c['schema']=='baltic-native-lod-v1' and c['hypotheses']==H and c['tolerance_m']==.03,'CONTRACT')
    need(doc['m_Status']=='CAPTURED' and doc['m_Error']=='','CAPTURE_INCOMPLETE')
    need(doc['m_Nonce']==c['nonce'] and doc['m_World']==c['world'],'BINDING')
    need(finite(doc['m_Started']) and finite(doc['m_Finished']) and 0<=doc['m_Finished']-doc['m_Started']<=60000,'TIME')
    need(doc['m_BankRadius']==250 and doc['m_BankCentre']==[200,100,300],'BANK')
    players=doc['m_Players'];need(players and all(close(p,p,0) and len(p)==3 for p in players),'PLAYERS')
    need(any(sum((p[i]-[200,3,300][i])**2 for i in range(3))<=10000 for p in players),'STREAMING')
    shapes=[x['shape'] for x in c['objects']]
    need(len(shapes)==len(set(shapes))==3 and len(doc['m_Objects'])==3,'OBJECT_COUNT')
    need(3<=len(doc['m_BankShapes'])<=1024 and all(doc['m_BankShapes'].count(s)==1 for s in shapes),'INVENTORY')
    actual={x['m_Shape']:x for x in doc['m_Objects']};need(set(actual)==set(shapes),'OBJECT_SET')
    tol=c['tolerance_m'];world={h:True for h in H};local={h:True for h in ('raw','origin')};count=0
    for expected in c['objects']:
        obj=actual[expected['shape']]
        need(close(obj['m_Transform'],expected['transform'],tol),'POSE_CHANGED')
        need(close(obj['m_BoundingCenter'],obj['m_BoundingCenter'],0) and len(obj['m_BoundingCenter'])==3,'BOUNDING_FINITE')
        names=obj['m_LodNames'];index=obj['m_RoadwayIndex']
        need(0<len(names)<=32 and all(isinstance(n,str) for n in names) and names.count('roadway')==1,'LOD_NAMES')
        need(type(index) is int and 0<=index<len(names) and names[index]=='roadway','LOD_IDENTITY')
        points=obj['m_Points'];ids=[p['m_Index'] for p in points]
        need(all(type(i) is int for i in ids) and len(ids)==len(set(ids)) and set(ids)==set(expected['indices']),'VERTEX_SET')
        byid={p['m_Index']:p for p in points};ordered=[byid[i] for i in expected['indices']];count+=len(ordered)
        positions=[p['m_Local'] for p in ordered];world_positions=[p['m_World'] for p in ordered]
        need(all(close(p,p,0) and len(p)==3 for p in positions+world_positions),'VERTEX_FINITE')
        need(vectors(world_positions,[p['m_GameWorld'] for p in ordered],tol),'NATIVE_APIS_DISAGREE')
        for family in local:local[family] &= vectors(positions,expected['local'][family],tol)
        for h in world:world[h] &= vectors(world_positions,expected['world'][h],tol)
    selected=[h for h in H if world[h] and local[h.split('_')[0]]]
    return {'status':'ROADWAY_NATIVE_FRAME_VERIFIED' if len(selected)==1 else 'INCONCLUSIVE_NATIVE_LOD_FRAME',
            'selected':selected[0] if len(selected)==1 else None,'matches':selected,'local_matches':local,
            'world_matches':world,'vertices':count,'objects':3,
            'limits':['Only native Roadway coordinates of the pinned models and poses.',
                      'A local mismatch alone means index interpretation or an unmodeled convention; no nearest remapping.',
                      'No physical surface, visual appearance, driving or access acceptance.']}

def read_pin(row):
    p=Path(row['path']);need(p.stat().st_size==row['bytes'] and row['bytes']<=8388608,'PIN_SIZE')
    b=p.read_bytes();need(hashlib.sha256(b).hexdigest()==row['sha256'],'PIN');return json.loads(b)

def main(path):
    rec=json.loads(path.read_bytes());need(rec['status']=='CAPTURED_AND_RETIRED' and rec['no_file_patching'] is True,'RUNTIME')
    c=read_pin(rec['contract']);doc=read_pin(rec['capture']);inp=read_pin(rec['input'])
    need(rec['init_before_sha256']==rec['init_after_sha256']==c['init_sha256'],'INSTRUMENT')
    need(rec['package_before_sha256']==rec['package_after_sha256']==c['package_sha256'],'PACKAGE')
    need(rec['input']['sha256']==c['input_sha256'] and inp['m_Nonce']==c['nonce'],'INPUT')
    launch=read_pin(rec['launch']);close_result=read_pin(rec['close'])
    need(launch['launch']['status']=='succeeded' and launch['launch']['run_id']==close_result['run_id']==rec['run_id'] and close_result['run_retired'] is True,'LIFECYCLE')
    result=judge(c,doc)
    with path.with_name('consumed.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
    print(json.dumps(result))

if __name__=='__main__':main(Path(sys.argv[1]))
