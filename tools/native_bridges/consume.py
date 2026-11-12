"""Native observations versus already-consumed, fixed source bridge meshes."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *

def judge(c,d):
    need(c['schema']=='baltic-native-bridges-v1' and c['hypotheses']==H and c['tolerance_m']==.03 and c['rotation_tolerance']==1e-5,'CONTRACT')
    expected=c['objects'];need(len(expected)==28 and [o['road_index'] for o in expected]==list(range(28)),'CONTRACT_COVERAGE')
    need(len({(o['shape'],tuple(o['transform'])) for o in expected})==28 and sum(o['faces'] for o in expected)==c['faces']==519,'CONTRACT_IDENTITIES')
    need(d['m_Status']=='CAPTURED' and d['m_Error']=='','CAPTURE_INCOMPLETE')
    need(d['m_Nonce']==c['nonce'] and d['m_World']==c['world'] and d['m_Radius']==100,'BINDING')
    start=d['m_Started'];adopted=d['m_Adopted'];end=d['m_Finished']
    need(finite(start) and finite(adopted) and finite(end) and 0<=start<=adopted<=start+240000 and adopted<=end<=adopted+225000,'TIME')
    rows=d['m_Objects'];need(len(rows)==28 and [r['m_RoadIndex'] for r in rows]==list(range(28)),'OBJECT_COVERAGE')
    need(all(type(r['m_NativeID']) is int for r in rows) and len({r['m_NativeID'] for r in rows})==28,'NATIVE_ID_UNIQUE')
    need(all(type(r['m_PlayerID']) is int for r in rows) and len({r['m_PlayerID'] for r in rows})==1,'OBSERVER_ID')
    matches={h:True for h in H};errors={h:0 for h in H};points_count=0;previous=adopted;per_model={}
    for obj,row in zip(expected,rows):
        need(row['m_Status']=='OBSERVED' and row['m_Shape']==obj['shape'],'ROW_STATUS')
        move=row['m_MoveTime'];capture=row['m_CaptureTime']
        need(finite(move) and finite(capture) and previous<=move<=capture-5000 and capture<=end,'ROW_TIME');previous=capture
        observer=row['m_Player'];need(close(observer,observer,0) and len(observer)==3 and math.dist(observer,obj['transform'][9:])<=100,'OBSERVER')
        need(type(row['m_FoundCount']) is int and 1<=row['m_FoundCount']<=4096 and row['m_CargoCount']==0,'INVENTORY')
        candidates=row['m_CandidatePoses'];need(1<=len(candidates)<=row['m_FoundCount'] and all(close(p,p,0) and len(p)==12 for p in candidates),'CANDIDATES')
        need(sum(pose(p,obj['transform']) for p in candidates)==row['m_Matches']==1 and pose(row['m_Transform'],obj['transform']),'POSE')
        need(row['m_PoseOrders']==pose_orders(row['m_Transform'],obj['transform']),'POSE_ORDER')
        need(close(row['m_BoundingCenter'],row['m_BoundingCenter'],0) and len(row['m_BoundingCenter'])==3,'CENTER_FINITE')
        names=row['m_LodNames'];index=row['m_RoadwayIndex']
        need(isinstance(names,list) and 0<len(names)<=32 and names.count('roadway')==1 and all(isinstance(n,str) for n in names),'LODS')
        need(type(index) is int and 0<=index<len(names) and names[index]=='roadway','LOD_IDENTITY')
        points=row['m_Points'];ids=[p['m_Index'] for p in points]
        need(all(type(i) is int for i in ids) and len(ids)==len(set(ids)) and set(ids)==set(obj['indices']),'VERTEX_SET')
        byid={p['m_Index']:p for p in points};ordered=[byid[i] for i in obj['indices']];points_count+=len(points)
        for p in ordered:
            need(all(close(p[k],p[k],0) and len(p[k])==3 for k in ('m_Local','m_World','m_GameWorld')),'VERTEX_FINITE')
            need(close(p['m_World'],p['m_GameWorld'],.03),'NATIVE_APIS_DISAGREE')
        row_matches=[]
        for h in H:
            family=h.split('_')[0]
            need(len(obj['local'][family])==len(obj['world'][h])==len(ordered),'EXPECTED_COVERAGE')
            deviation=max(abs(p['m_World'][axis]-v[axis]) for p,v in zip(ordered,obj['world'][h]) for axis in range(3))
            ok=deviation<=.03 and all(close(p['m_Local'],v,.03) for p,v in zip(ordered,obj['local'][family]))
            matches[h]&=ok;errors[h]=max(errors[h],deviation)
            if ok:row_matches.append(h)
        per_model.setdefault(obj['shape'],[]).append({'road_index':obj['road_index'],'matches':row_matches,'pose_orders':row['m_PoseOrders']})
    need(points_count==c['vertices'],'VERTEX_COVERAGE')
    selected=[h for h in H if matches[h]]
    return {'status':'BRIDGE_ROADWAY_NATIVE_FRAME_VERIFIED' if len(selected)==1 else 'INCONCLUSIVE_NATIVE_FRAME',
      'selected':selected[0] if len(selected)==1 else None,'matches':selected,'max_world_errors_m':errors,
      'per_model':per_model,'objects':28,'vertices':points_count,'faces':519,'physical_acceptance':False,'map_repaired':False}

def main(receipt):
    r=read(receipt);need(r['status']=='CAPTURED_AND_RETIRED' and r['no_file_patching'] is True,'RUNTIME')
    dep=read(check(r['deployment']));c=read(check(dep['contract']));d=read(check(r['capture']))
    for p in dep['deployed']+[dep['bridge']]+c['inputs']:check(p)
    launch=read(check(r['launch']));closed=read(check(r['close']))
    need(launch['launch']['status']=='succeeded' and launch['launch']['run_id']==closed['run_id']==r['run_id'] and closed['run_retired'] is True,'LIFECYCLE')
    need(launch['args']['mission']==c['mission'] and launch['args']['no_file_patching'] is True and launch['args']['extra_mods']==['@BalticBridgeLod20261112'],'LAUNCH_SCOPE')
    files={Path(p['path']).name:p for p in dep['deployed']}
    need(files['init.c']['sha256']==c['init_sha256'] and files['bridge-input.json']['sha256']==c['input_sha256'],'INSTRUMENT')
    verify_contract(c,read(check(files['bridge-input.json'])))
    need(len(r['rpts'])==2 and {p['role'] for p in r['rpts']}=={'server','client'},'RPT_ROLES')
    for report in r['rpts']:
        path=check(report['pin']);need(path.stat().st_size<=64*1024**2,'RPT_CAP')
        lines=path.read_text(encoding='utf-8',errors='replace').splitlines()
        commands=[line.lower() for line in lines if line.startswith('==') and '-mod=' in line.lower()]
        need(len(commands)==1 and '@balticbridgelod20261112' in commands[0] and '-filepatching' not in commands[0],'RPT_COMMAND')
        need(any('Termination successfully' in line for line in lines),'RPT_TERMINATION')
    result=judge(c,d);dump(receipt.with_name('consumed.json'),result);print(json.dumps(result))

def verify_contract(c,inp):
    """Rebind the prepared expectation to consumed byte-pinned source products."""
    import numpy as np
    m=read(ROAD/'manifest.json',MANIFEST_SHA);p=read(ROAD/'parsed.json',m['outputs']['parsed.json']['sha256'])
    need(c['world']=='baltictrial' and inp['m_World']==c['world'] and inp['m_Nonce']==c['nonce'],'INPUT_BINDING')
    need(len(c['objects'])==len(inp['m_Objects'])==len(m['surfaces'])==28,'INPUT_COUNT')
    for i,(obj,spec,surface,road) in enumerate(zip(c['objects'],inp['m_Objects'],m['surfaces'],p['roads'])):
        need(obj['road_index']==spec['m_RoadIndex']==i and obj['shape']==spec['m_Shape']==surface['model']==road['model'],'SOURCE_IDENTITY')
        need(obj['object_id']==surface['object_id'] and obj['pose_row']==surface['pose_row'],'SOURCE_POSE_ID')
        need(obj['transform']==spec['m_Transform']==road['matrix'] and obj['center']==surface['center'],'SOURCE_POSE')
        path=Path(surface['local_input']);check({'path':str(path),**m['inputs'][str(path)]})
        with np.load(path,allow_pickle=False) as z:
            indices=sorted(set(int(v) for face,n in zip(z['faces'],z['n']) for v in face[:int(n)]))
            need(indices==obj['indices']==spec['m_Indices'] and len(z['faces'])==obj['faces']==surface['faces'],'SOURCE_TOPOLOGY')
            need(obj['local']['raw']==z['vertices'][indices].tolist(),'SOURCE_LOCAL')
            shifted=(z['vertices'][indices]+surface['center']).astype('<f4').astype('<f8').tolist()
            need(obj['local']['center']==shifted,'SOURCE_CENTER')
        path=ROAD/surface['output'];check({'path':str(path),**m['outputs'][surface['output']]})
        with np.load(path,allow_pickle=False) as z:
            for j,h in enumerate(H):need(obj['world'][h]==z['vertices'][j,indices,:].tolist(),'SOURCE_WORLD')

if __name__=='__main__':main(Path(sys.argv[1]))
