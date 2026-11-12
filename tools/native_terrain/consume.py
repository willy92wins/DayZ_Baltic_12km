"""Native SurfaceY measurements compared with independent analytic interpolation."""
from pathlib import Path
import sys,re
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
def verify_contract(c):
    expected,d=source_domain()
    need(c['schema']=='baltic-native-terrain-v1' and c['world']=='baltictrial' and c['tolerance_m']==TOL,'CONTRACT_HEADER')
    for k,v in expected.items():need(c[k]==v,'CONTRACT_SOURCE:'+k)
    for r in c['inputs']+c['packages']+c['original_packages']+c['runtime']:check(r)
    inp=read(ROOT/'prepared/terrain-input.json',c['input_sha256'])
    need(inp=={'m_Nonce':c['nonce'],'m_World':c['world'],'m_Points':c['points']},'INPUT_BINDING')
    need(sha(MISSION/'terrain-input.json')==c['input_sha256'] and sha(MISSION/'init.c')==c['init_sha256'],'DEPLOYED_MISSION')
def judge(c,d):
    need(d.get('m_Status')=='CAPTURED' and d.get('m_Error')=='','CAPTURE_STATUS')
    need(d.get('m_Nonce')==c['nonce'] and d.get('m_World')==c['world'],'CAPTURE_IDENTITY')
    times=[d.get(k) for k in ('m_Started','m_FirstStarted','m_FirstFinished','m_SecondStarted','m_Finished')]
    need(all(type(v) is int and v>=0 for v in times),'TIME_TYPE');a,b,e,f,g=times
    need(b-a>=5000 and e>=b and f-e>=5000 and g>=f and g-a<=60000,'CAPTURE_TIME')
    rows=d.get('m_Points');need(isinstance(rows,list) and len(rows)==len(c['points']),'POINT_COUNT')
    for wanted,row in zip(c['points'],rows):
        need(type(row.get('m_Id')) is int and row['m_Id']==wanted['m_Id'],'POINT_ID')
        need(all(finite(row.get(k)) and 0<=row[k]<=12282 and f32(row[k])==f32(wanted[k]) for k in ('m_X','m_Z')),'POINT_COORDINATES')
        need(finite(row.get('m_First')) and finite(row.get('m_Second')) and row['m_First']==row['m_Second'],'HEIGHT_STABILITY')
    heights=[row['m_First'] for row in rows];tol=c['tolerance_m'];corners=[];cells=[]
    for r in c['corners']:corners.append({'id':r['id'],'source':r['y'],'native':heights[r['id']],'residual_m':heights[r['id']]-r['y']})
    corner_max=max(abs(r['residual_m']) for r in corners)
    compatible=set(FAMILIES);all_max={f:0 for f in FAMILIES};evaluated=set();special_ids=set();extra_by_cell={}
    for p in c['specials']:
        if p['id'] in special_ids:continue
        special_ids.add(p['id']);r=math.floor((12282-p['z'])/6);col=math.floor(p['x']/6)
        extra_by_cell.setdefault((r,col),[]).append({'id':p['id'],'u':p['x']/6-col,'v':(12282-p['z'])/6-r})
    for cell in c['cells']:
        residuals={f:[] for f in FAMILIES}
        additional=extra_by_cell.pop((cell['r'],cell['c']),[])
        for s in cell['samples']+additional:
            evaluated.add(s['id'])
            expected=families(cell['corners'],s['u'],s['v'])
            for family,value in expected.items():residuals[family].append(heights[s['id']]-value)
        maxima={k:max(abs(x) for x in v) for k,v in residuals.items()};fits=[k for k in FAMILIES if maxima[k]<=tol];compatible.intersection_update(fits)
        for k in FAMILIES:all_max[k]=max(all_max[k],maxima[k])
        cells.append({'r':cell['r'],'c':cell['c'],'compatible':fits,'max_residual_m':maxima,'residuals_m':residuals,'additional_point_ids':[s['id'] for s in additional],'corner_saddle_m':cell['corners'][0]-cell['corners'][1]+cell['corners'][2]-cell['corners'][3]})
    need(not extra_by_cell and evaluated==set(range(len(rows))),'INTERPOLATION_POINT_DOMAIN')
    selected=next(iter(compatible)) if len(compatible)==1 and corner_max<=tol else None
    status='NATIVE_TERRAIN_SAMPLE_FAMILY_VERIFIED' if selected else 'INCONCLUSIVE_NATIVE_TERRAIN_SAMPLES'
    specials=[{**r,'native_y':heights[r['id']],'source_y_minus_native_m':r['source_y']-heights[r['id']]} for r in c['specials']]
    return {'status':status,'selected':selected,'compatible_global':[f for f in FAMILIES if f in compatible],'points':len(rows),'corner_max_residual_m':corner_max,'max_residual_m':all_max,'cells_unique':sum(len(r['compatible'])==1 for r in cells),'cells_excluding_each_family':{f:sum(r['max_residual_m'][f]>tol for r in cells) for f in FAMILIES},'corners':corners,'cells':cells,'specials':specials,'limits':['Finite SurfaceY samples on this deployed world; no universal engine interpolation proof.','One millimetre is the fixed comparison band, not a render or correction tolerance.','Special positions are rounded to float32; source Y belongs to original rational target, not a full cap surface evaluation at rounded XZ.','No native Visual, Roadway, water, collision, observer or human acceptance.']}
def main(dest=None):
    receipt=read(ROOT/'runtime/receipt.json');need(receipt['status']=='CAPTURED_AND_RETIRED','RUNTIME_STATUS')
    dep=read(check(receipt['deployment']));c=read(check(dep['contract']));verify_contract(c);runtime=read(check(receipt['tools']));args=runtime['args'];launch=runtime['launch'];closed=runtime['close']
    need(launch['status']=='succeeded' and launch['run_id']==closed['run_id']==receipt['run_id'] and launch['mode']=='server','RUNTIME_ID')
    need(args['mission']==c['mission'] and args['mode']=='server' and args['no_file_patching'] is True and args['extra_mods']==['@BalticBridgeLod20261112'] and args['build'] is False,'RUNTIME_ARGS')
    need(closed['graceful'] is True and closed['exit_metrics_valid'] is True and closed['run_retired'] is True and runtime['release']['released'] is True and runtime['final']['self']['state']=='none','RUNTIME_CLOSED')
    for row in dep['mission']:check(row)
    prelaunch=read(check(receipt['prelaunch']));need(prelaunch['contract']==dep['contract'] and runtime_aliases(c)==prelaunch['aliases'],'PRELAUNCH_BINDING')
    for record in receipt['copies'].values():need(record['source_mtime']>=runtime['launch_started_epoch'],'EVIDENCE_TIME')
    validate_rpt(check(receipt['rpt']).read_text(encoding='utf-8',errors='replace'),MISSION)
    script=check(receipt['script']).read_text(encoding='utf-8',errors='replace');need('BALTIC_TERRAIN_BEGIN '+c['nonce'] in script and 'BALTIC_TERRAIN_DONE '+c['nonce']+' CAPTURED' in script,'SCRIPT_COMPLETION')
    d=read(check(receipt['capture']));r=judge(c,d);r.update(contract=dep['contract'],capture=receipt['capture'],run_id=receipt['run_id']);dump(dest or ROOT/'runtime/consumed.json',r);print(json.dumps({k:v for k,v in r.items() if k not in ('corners','cells','specials','limits')}))
if __name__=='__main__':main(Path(sys.argv[1]) if len(sys.argv)>1 else None)
