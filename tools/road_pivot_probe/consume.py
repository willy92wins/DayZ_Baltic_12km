"""Judge native observations against pinned, pre-existing B2 predictions.

No nearest-fit selection, no source producer import, no acceptance from startup.
The CLI requires a separately recorded launch/package receipt as well as captures.
"""
from pathlib import Path
import hashlib
import json
import math
import sys


def need(value, reason):
    if not value:
        raise ValueError(reason)


def finite(value):
    return type(value) in (int,float) and math.isfinite(value)


def close(a,b,tolerance):
    return isinstance(a,list) and len(a)==len(b) and all(finite(x) and abs(x-y)<=tolerance for x,y in zip(a,b))


def points_close(a,b,tolerance):
    return isinstance(a,list) and len(a)==len(b) and all(close(x,y,tolerance) for x,y in zip(a,b))


def check_capture(doc, arm, contract, input_data):
    need(doc['m_Status']=='CAPTURED' and doc['m_Error']=='','CAPTURE_INCOMPLETE')
    need(doc['m_Nonce']==arm['nonce'] and doc['m_Arm']==arm['arm'] and doc['m_World']==contract['world'],'CAPTURE_BINDING')
    need(finite(doc['m_Started']) and finite(doc['m_Finished']) and 0<=doc['m_Finished']-doc['m_Started']<=60000,'CAPTURE_TIME')
    need(doc['m_BankRadius']==250 and doc['m_BankCentre']==[200,100,300],'BANK_SCOPE')
    players=doc['m_Players']
    need(players and all(close(p,p,0) and len(p)==3 for p in players),'PLAYERS')
    need(any(sum((p[i]-[200,3,300][i])**2 for i in range(3))<=10000 for p in players),'STREAMING')
    need(len(doc['m_Objects'])<=1024,'INVENTORY_CAP')
    bindings={}
    shapes=[o['shape'] for o in contract['objects']]
    for obj in doc['m_Objects']:
        need(len(obj['m_Transform'])==12 and all(map(finite,obj['m_Transform'])) and close(obj['m_Position'],obj['m_Position'],0) and len(obj['m_Position'])==3,'OBJECT_FINITE')
        index=obj['m_BoundIndex']
        need(type(index) is int and -1<=index<3,'OBJECT_BINDING')
        if index>=0:
            need(index not in bindings and obj['m_Shape']==shapes[index],'OBJECT_BINDING')
            bindings[index]=obj
        else:
            need(obj['m_Shape'] not in shapes,'UNBOUND_TARGET')
    need(set(bindings)==(set() if arm['arm']=='control' else {0,1,2}),'OBJECT_SET')
    tol=contract['tolerance_m']
    api_matches={h:True for h in contract['hypotheses']}
    for index,obj in bindings.items():
        count=len(input_data['m_Objects'][index]['m_Raw'])
        for family in ('Raw','Origin'):
            a,b=obj['m_'+family+'World'],obj['m_'+family+'GameWorld']
            need(len(a)==count and points_close(a,b,tol),'NATIVE_APIS_DISAGREE')
        for h in api_matches:
            family='Origin' if h.startswith('origin') else 'Raw'
            api_matches[h] &= points_close(obj['m_'+family+'World'],contract['objects'][index]['world'][h],tol)
    wanted={(q['query'],d) for q in contract['queries'] for d in (0,1,2)}
    samples={}
    for row in doc['m_Surfaces']:
        key=(row['m_Query'],row['m_Direction'])
        need(key in wanted and key not in samples,'SAMPLE_SET')
        # Native JsonFileLoader writes Enforce bool as integer 0/1 (observed
        # control capture); reject all other integers, floats and strings.
        ok=row['m_Ok']
        need((type(ok) is bool or type(ok) is int and ok in (0,1)) and all(finite(row[n]) for n in ('m_Height','m_NormalX','m_NormalZ','m_Terrain','m_RoadY')),'SURFACE_FINITE')
        bound=row['m_BoundIndex']
        need(type(bound) is int and -1<=bound<3,'SURFACE_BINDING')
        if bound>=0:
            need(row['m_Ok'] and bound in bindings and row['m_Shape']==shapes[bound] and row['m_NativeID']==bindings[bound]['m_NativeID'],'SURFACE_BINDING')
        else:
            need(isinstance(row['m_Shape'],str),'SURFACE_SHAPE')
        samples[key]=row
    need(set(samples)==wanted,'SAMPLE_SET')
    if arm['arm']=='control':
        need(all(r['m_BoundIndex']==-1 for r in samples.values()),'CONTROL_CONTACT')
        need(all(r['m_Shape'] not in shapes for r in samples.values()),'CONTROL_TARGET_SURFACE')
    surface_matches={h:True for h in contract['hypotheses']}
    mismatch_counts={h:0 for h in contract['hypotheses']}
    if arm['arm']=='candidate':
        for h in surface_matches:
            for query in contract['queries']:
                for direction in (0,2):
                    row=samples[query['query'],direction]
                    target=query['expected'][h]
                    if target>=0:
                        vertices=contract['objects'][target]['world'][h]
                        spans=[max(v[j] for v in vertices)-min(v[j] for v in vertices) for j in (0,2)]
                        drift=abs(row['m_NormalX'])*spans[0]+abs(row['m_NormalZ'])*spans[1]
                        match=row['m_Ok'] and row['m_BoundIndex']==target and abs(row['m_Height']-query['height'])<=tol and drift<=tol
                    else:
                        match=row['m_BoundIndex']==-1 and row['m_Shape'] not in shapes
                    if not match:
                        surface_matches[h]=False
                        mismatch_counts[h]+=1
    return {'samples':samples,'api_matches':api_matches,'surface_matches':surface_matches,
            'surface_mismatches':mismatch_counts,'native_ids':[bindings[i]['m_NativeID'] for i in sorted(bindings)],
            'unbound_contacts':sum(bool(r['m_Shape']) and r['m_BoundIndex']==-1 for r in samples.values())}


def judge(contract, inputs, captures):
    need(contract['schema']=='baltic-road-pivot-v1' and contract['tolerance_m']==.03,'CONTRACT')
    need(contract['hypotheses']==['raw_row','raw_column','origin_row','origin_column'],'HYPOTHESES')
    need([a['arm'] for a in contract['arms']]==['control','candidate'],'ARMS')
    need(len(inputs)==len(captures)==2,'PAIR')
    results=[check_capture(doc,arm,contract,inp) for doc,arm,inp in zip(captures,contract['arms'],inputs)]
    need(len(results)==2,'PAIR')
    need(all(abs(results[0]['samples'][key]['m_Terrain']-row['m_Terrain'])<=.0001 for key,row in results[1]['samples'].items()),'PAIR_TERRAIN')
    candidates=[h for h in contract['hypotheses'] if results[1]['api_matches'][h] and results[1]['surface_matches'][h]]
    result={'status':'RIGID_ROADWAY_FRAME_VERIFIED' if len(candidates)==1 else 'INCONCLUSIVE_RIGID_HYPOTHESES',
            'selected':candidates[0] if len(candidates)==1 else None,'matches':candidates,
            'api_matches':results[1]['api_matches'],'surface_matches':results[1]['surface_matches'],
            'surface_mismatches':results[1]['surface_mismatches'],'native_ids':results[1]['native_ids'],
            'unbound_contacts':[r['unbound_contacts'] for r in results],
            'queries':len(contract['queries']),'identity':'unique model in verified 0/3 world plus native object-handle equality',
            'limits':['GetID values are recorded; equality to source WRP IDs is not assumed.',
                      'ABOVE from Y=-10 is diagnostic; rigid plane judged UNDER250 and ABOVE199.',
                      'Visual mesh appearance, driving, support, accesses, navmesh and multiplayer not accepted.']}
    return result


def read_pin(row):
    path=Path(row['path'])
    need(path.stat().st_size==row['bytes'] and row['bytes']<=8388608,'PIN_SIZE')
    data=path.read_bytes()
    need(hashlib.sha256(data).hexdigest()==row['sha256'],'PIN')
    return json.loads(data)


def main(receipt_path):
    # Receipt is authored from observed lifecycle results, not by the mission.
    rec=json.loads(receipt_path.read_bytes())
    need(rec['status']=='PAIR_CAPTURED' and rec['no_file_patching'] is True,'LAUNCH_CONTRACT')
    need(len(set(a['run_id'] for a in rec['arms']))==2,'RUN_SET')
    contract=read_pin(rec['contract'])
    packaged=read_pin(rec['packages'])
    check_receipts(rec,contract,packaged)
    inputs=[read_pin(a['input']) for a in rec['arms']]
    captures=[read_pin(a['capture']) for a in rec['arms']]
    for arm,inp,expected in zip(rec['arms'],inputs,contract['arms']):
        need(arm['arm']==expected['arm'] and arm['input']['sha256']==expected['input_sha256'],'INPUT_BINDING')
        need(inp['m_Nonce']==expected['nonce'],'NONCE')
    result=judge(contract,inputs,captures)
    path=receipt_path.with_name('consumed.json')
    with path.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
    print(json.dumps(result))


def check_receipts(rec,contract,packaged):
    need(packaged['status']=='PACKAGED_PAIR_VERIFIED' and len(rec['arms'])==len(packaged['arms'])==len(contract['arms'])==2,'PACKAGED_PAIR')
    for arm,expected,package in zip(rec['arms'],contract['arms'],packaged['arms']):
        need(arm['arm']==expected['arm']==package['arm'],'ARM_BINDING')
        need(arm['retired'] is True and arm['deployed_before_sha256']==arm['package_sha256']==arm['deployed_after_sha256']==package['package']['sha256'],'DEPLOYMENT')
        need(arm['mission_init_before_sha256']==arm['mission_init_after_sha256']==expected['init_sha256'],'INSTRUMENT_BINDING')


if __name__=='__main__':main(Path(sys.argv[1]))
