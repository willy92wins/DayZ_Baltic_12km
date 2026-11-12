"""Reconsume archived native evidence after the independent Claude review."""
from pathlib import Path
import sys,math
WORK=Path(__file__).resolve().parents[2];sys.path.insert(0,str(Path(__file__).resolve().parent))
import consume as contact,traversal,bind_slopes
from core import *
import geometry as g,native
UNIT=BASE/'q11-native-slopes-20261112';OUT=UNIT/'integration'

def diagonal_samples(c,d,h,cells):
    rows=[];per_cell={}
    for spec,row in zip(c['probes']*2,d['m_Probes']):
        x,z=spec['point'][0],spec['point'][2];r=math.floor((12282-z)/6);col=math.floor(x/6)
        p=(F(x),F(z));values={}
        for i,t in enumerate(g.triangles(h,r,col)):
            if g.inside(p,g.polygon(t)):values.setdefault(i//2,[]).append(g.plane(t,True)(p))
        need(set(values)=={0,1} and all(len(set(v))==1 for v in values.values()),'HEIGHT_POINT_DOMAIN')
        nw=float(values[0][0]);ne=float(values[1][0]);y=row['m_TerrainY'];rn=abs(y-nw);re=abs(y-ne)
        need(rn<=.001,'CURRENT_NATIVE_NW_SE_RESIDUAL')
        key=(r,col);bucket=per_cell.setdefault(key,{'r':r,'c':col,'previous_compatible':cells.get(key,[]),'nw_max':0.,'ne_max':0.,'samples':0})
        bucket['nw_max']=max(bucket['nw_max'],rn);bucket['ne_max']=max(bucket['ne_max'],re);bucket['samples']+=1
        rows.append({'index':row['m_Index'],'pass':row['m_Pass'],'r':r,'c':col,'nw_residual':rn,'ne_residual':re})
    # Do not discard ambiguous alternatives merely because the global family fits.
    return {'status':'CURRENT_NATIVE_SAMPLES_MATCH_NW_SE','max_residual_m':max(r['nw_residual'] for r in rows),'cells':list(per_cell.values()),'rows':rows,'limits':'Finite corroboration. Prior ambiguous cells remain conservative; neither this nor seven interior probes proves extrema at edges.'}

def main():
    dep=read(UNIT/'native-r2/deployment.json');c=read(native.check(dep['contract']))
    for r in c['inputs']:
        if Path(r['path']).name not in ('init.c','prepare_retry.py'):native.check(r)
    # Deployed temporary folders are now retired; archived runtime receipts bind them.
    receipt=read(UNIT/'native-r2/runtime/receipt.json')
    need(receipt['deployment']==pin(UNIT/'native-r2/deployment.json'),'DEPLOYMENT_RECEIPT')
    for r in receipt['copies']:native.check(r['copy'])
    tr=read(UNIT/'traversal-r1/receipt.json')
    for r in tr['copies']:native.check(r['copy'])
    runtime=read(native.check(tr['runtime']));need(runtime['close']['run_retired'] is True and runtime['release']['released'] is True and runtime['final']['self']['state']=='none','LIFECYCLE')
    objects,_=native.expected();need(c['objects']==objects,'SOURCE_REBIND')
    d=read(UNIT/'native-r2/runtime/capture.json');placement=native.judge(c,d);contacts=contact.contacts(c,d)
    discovery=read(UNIT/'discovery.json');native.check(next(r for r in c['inputs'] if Path(r['path'])==UNIT/'discovery.json'))
    hpin=next(r for r in discovery['inputs'] if Path(r['path']).name=='heights.npz');native.check(hpin)
    need(hpin['sha256']=='16873c39505aff39533584d329256f6bf7625e27d2ab73da6dbd567c8c929911','HEIGHTS')
    h=loadz(hpin['path'])['heights'];old=BASE/'native-terrain-samples-20261112/runtime/consumed-r1.json'
    need(sha(old)=='a464c6254f912b3dab9512126d7bd31308de8f9b899cb822800fb2c91a1d8539','PRIOR_NATIVE')
    cells={(r['r'],r['c']):r['compatible'] for r in read(old)['cells']};diagonal=diagonal_samples(c,d,h,cells)
    bounds=[]
    for row in discovery['rows']:
        b=bind_slopes.measure(row['tri_after'],h,cells)
        bounds.append({'id':row['id'],'face':row['row'],'category':row['category'],'flagged':row['normal_dot']<.95,'slope_before_deg':row['slope_before_deg'],'slope_after_deg':row['slope_after_deg'],'both_diagonal_max':row['max_b_minus_h'],**b})
    need(len(bounds)==1280,'CHANGED_FACE_CENSUS')
    flagged=[r for r in bounds if r['flagged']];unflagged=[r for r in bounds if not r['flagged']]
    remaining=[r for r in bounds if F(*r['high'])>0];need(len(flagged)==16 and all(F(*r['high'])<=0 for r in flagged),'FLAGGED_BURIAL')
    summary={'status':'ALL_CHANGED_SLOPES_MEASURED_BODY_TRAVERSAL_OPEN' if remaining else 'ALL_CHANGED_SLOPES_CONDITIONALLY_BURIED',
             'faces':1280,'flagged':16,'unflagged':1264,'unflagged_both_diagonal_max_m':max(float(F(*r['both_diagonal_max'])) for r in unflagged),
             'unflagged_source_positive':sum(F(*r['both_diagonal_max'])>0 for r in unflagged),'remaining_positive':len(remaining),
             'remaining_max_b_minus_h_m':max((float(F(*r['high'])) for r in remaining),default=0),
             'remaining_max_slope_deg':max((r['slope_after_deg'] for r in remaining),default=0),
             'by_object':[{ 'id':i,'faces':sum(r['id']==i for r in remaining)} for i in sorted({r['id'] for r in remaining})],
             'flagged_max_b_minus_h_m':max(float(F(*r['high'])) for r in flagged),
             'measurement_sources':'Initial both-diagonal discovery reused 995 prior cap bounds and independently measured 285 body faces; this integration recomputes retained-diagonal bounds for all 1280 faces.'}
    tc=read(native.check(tr['contract']));traversal.bind_routes(tc,discovery);blocks=[]
    for r in tr['copies']:
        p=Path(r['copy']['path'])
        if p.suffix!='.jsonl':continue
        with p.open('r',encoding='utf-8') as f:lines=[json.loads(line) for line in f]
        blocks.append((lines[0],lines[1:]))
    walked=traversal.judge(tc,runtime,blocks,native.check(tr['server_log']).read_text(encoding='utf-8'))
    result={'status':'Q11_PLACEMENT_AND_FLAGGED_LOCAL_TRAVERSAL_VERIFIED_BODY_SCOPE_OPEN','placement':placement,'contacts':{k:v for k,v in contacts.items() if k!='rows'},'diagonal':{k:v for k,v in diagonal.items() if k!='rows'},'slopes':summary,'traversal':{k:v for k,v in walked.items() if k!='rows'},
            'source_chain':{name:pin(ROOT/name) for name in ('consumed-r1.json','compiled/consumed-r1.json','package/consumed-r0.json')},
            'inputs':[pin(UNIT/'native-r2/runtime/receipt.json'),pin(UNIT/'traversal-r1/receipt.json'),pin(UNIT/'discovery.json'),pin(old),hpin],
            'limits':['Four cap placements and 16 flagged local transects passed; 224 additional exposed body faces are not covered by those transects.','Geometry raycasts do not enumerate Roadway support; numerical burial is a separate gate.','No global Q11/Q15, human visual acceptance or C1 closure.']}
    dump(OUT/'all-face-bounds.json',bounds);dump(OUT/'remaining-body-faces.json',remaining);dump(OUT/'native-diagonals.json',diagonal);dump(OUT/'consumed.json',result)
    print(json.dumps({'status':result['status'],'slopes':summary,'diagonal':result['diagonal'],'contacts':result['contacts']}),flush=True)
if __name__=='__main__':main()
