"""Consume material review guards on the already independently verified cases."""
from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from source import *
from review_checks import *
from consume import validate_cases

def main(out,dest):
    start=time.monotonic();need(sha(ROOT/'consumed-r0.json')=='f5213982e66e6b135107fa99bbc52000a9d3633ad1839e130c7f296982ed014c' and sha(ROOT/'execution-r0.json')=='cbeee5effea67fea001117003a8c0916c93b2e1a7738a8a3dd22a451f398d9e8','BASE_RECEIPT_PINS');baseproof=read(ROOT/'consumed-r0.json');need(baseproof['status']=='SOURCE_CAP_LATERAL_SEGMENTS_CONSUMED' and baseproof['product_sha256']==sha(out/'rays.json')=='db2aef11a38c644702c6adac4aa54500469dec54a73a7aa7c863fce7e8ab600c','BASE_PROOF')
    execution=read(ROOT/'execution-r0.json');need(execution['status']=='SOURCE_CAP_LATERAL_SEGMENTS_CONSUMED' and execution['within_budget'] and not execution['source_changes'] and not execution['snapshot_changes'],'BASE_EXECUTION')
    for p,h in execution['executed_source_pins'].items():need(sha(p)==h,'BASE_SNAPSHOT_CHANGED')
    s=Source(True);s.backup_ok(out);doc=read(out/'rays.json');validate_cases(doc['cases']);need(doc['probes']==s.probes and doc['source_pins']==list(s.pins.values()) and doc['caps']==baseproof['caps'],'BASE_INPUTS')
    extra=s.extend_eye_columns();backup=ROOT/'review-input-backup';s.backup_ok(backup);cases=[];frame_checks=[]
    for frame in FRAMES:
        pool=s.review_water_pool(frame);frame_cases=[]
        for probe in s.probes:
            base=next(r for r in doc['cases'] if (r['cap'],r['probe'],r['frame'])==(probe['cap'],probe['index'],frame));cap=next(c for c in s.caps if c['id']==probe['cap']);guards=target_guards(cap,probe)
            frame_cases.append(refine_case(base,guards,water_column(pool,unpack_point(probe['origin']))))
        cases.extend(frame_cases);check={'frame':frame,'checked_vertices':pool['checked_vertices'],'water_triangles':len(pool['key']),'cases':frame_cases};frame_checks.append({k:v for k,v in check.items() if k!='cases'});dump(ROOT/('stream-guards-'+frame+'.json'),check)
        print(json.dumps({'frame':frame,'guarded_cases':len(cases),'checked_vertices':pool['checked_vertices'],'water_triangles':len(pool['key'])}),flush=True)
    caps=[]
    for identity in CAP_IDS:
        free=[i for i in range(8) if all(next(r for r in cases if (r['cap'],r['probe'],r['frame'])==(identity,i,f))['status']=='CONSERVATIVE_SOURCE_SEGMENT_FREE' for f in FRAMES)]
        caps.append({'id':identity,'free_probes_all_frames':free,'status':'CONSERVATIVE_SOURCE_LATERAL_WITNESS' if free else 'BLOCKED_OR_INCONCLUSIVE'})
    s.verify();result={'status':'SOURCE_CAP_LATERAL_REVIEW_GUARDS_VERIFIED','product_sha256':sha(out/'rays.json'),'base_consumer_sha256':sha(ROOT/'consumed-r0.json'),'instances':len(s.rows),'column_census':extra,'frame_checks':frame_checks,'cases':cases,'caps':caps,'limits':LIMITS+['Margins are exact on the placed SOURCE float coordinates, not rendering tolerances or proof of native visibility.','Scene bounds for unselected rows are inherited from the previously consumed scene index; loaded rows checked against placed vertices in all frames.','Independent segment predicates were consumed in the base receipt; target choice, terrain cell generation and decision logic are shared and separately guarded.'],'seconds':time.monotonic()-start};dump(dest,result);print(json.dumps({'status':result['status'],'seconds':result['seconds'],'instances':len(s.rows),'added_rows':len(extra['added_rows']),'caps':caps}))
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]))
