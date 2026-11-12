"""Additional identity and continuous-clearance evidence; no new native claim."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import *
from consume import cell_height,NW,NE,expected_row
GUARD_KEYS={'cap','probe','frame','status','reasons','upward_plane_side','eye_above_target_plane','target_clearance_min_m','water_at_or_above_eye'}
def prior_identity(b,g,p,h,cells,row):
    need(set(g)==GUARD_KEYS,'GUARD_SCHEMA');t=point(p['target']['point']);cell=((12282-t[2])//6,t[0]//6);both=cell_height(h,t,cell,NW+NE);above=t[1]>both
    need(p['target_above_both']==b['target_above_both']==above,'TARGET_BOTH_IDENTITY');need(q(g['target_clearance_min_m'])==t[1]-both,'OLD_MARGIN')
    eye=point(p['origin']);c0=max(0,math.floor(min(eye[0],t[0])/6)-1);c1=min(2046,math.floor(max(eye[0],t[0])/6));r0=max(0,math.floor((12282-max(eye[2],t[2]))/6)-1);r1=min(2046,math.floor((12282-min(eye[2],t[2]))/6))
    need(r0<=cell[0]<=r1 and c0<=cell[1]<=c1 and all(r0<=v['key'][0]<=r1 and c0<=v['key'][1]<=c1 for v in b['terrain_hits']),'HIT_OUTSIDE_RAY_CENSUS')
    facts={'TARGET_BETWEEN_DIAGONALS':not above,'EYE_BELOW_OR_ON_TARGET_PLANE':q(g['upward_plane_side'])<=0,'EYE_IN_BOX':bool(b['origin_inside_conservative_boxes']),'VISUAL_HIT':bool(b['visual_hits']),'TERRAIN_HIT':bool(b['terrain_hits']),'WATER_AT_OR_ABOVE_TARGET':bool(b['water_at_or_above_target']),'NOMINAL_SEA':b['nominal_sea_blocks'],'WATER_AT_OR_ABOVE_EYE':bool(g['water_at_or_above_eye'])};reasons=[k for k,v in facts.items() if v]
    need(g['reasons']==reasons and g['status']==('BLOCKED_OR_INCONCLUSIVE' if reasons else 'CONSERVATIVE_SOURCE_SEGMENT_FREE'),'PRIOR_REASONS')
    if row['promoted']:need(bool(reasons) and set(reasons)<={'TARGET_BETWEEN_DIAGONALS','TERRAIN_HIT'} and not row['retained_terrain_hits'],'PROMOTION_CAUSE')
def bind_indices(cell,h,record,contract_cell,capture,tol):
    need([float(h[cell[0],cell[1]]),float(h[cell[0],cell[1]+1]),float(h[cell[0]+1,cell[1]+1]),float(h[cell[0]+1,cell[1]])]==contract_cell['corners'],'NATIVE_CORNER_BINDING');res={'indices_0_1':[],'indices_2_3':[]}
    for sample in contract_cell['samples']:
        row=capture['m_Points'][sample['id']];x,z=map(F,sample['xz']);need(row['m_Id']==sample['id'] and F(row['m_X'])==x and F(row['m_Z'])==z,'NATIVE_SAMPLE_ID');t=(x,F(0),z);observed=F.from_float(float(row['m_First']))
        res['indices_0_1'].append(abs(observed-cell_height(h,t,cell,NW)));res['indices_2_3'].append(abs(observed-cell_height(h,t,cell,NE)))
    # Numeric index planes, independent of the native consumer's family labels.
    need(max(res['indices_0_1'])<=F.from_float(record['max_residual_m']['NW_SE'])<=F.from_float(tol) and max(res['indices_2_3'])>F.from_float(tol),'NUMERIC_DIAGONAL_BINDING')
    return {'cell':list(cell),'max_residual_0_1_m':float(max(res['indices_0_1'])),'max_residual_2_3_m':float(max(res['indices_2_3'])),'reported_native_residuals_m':record['max_residual_m'],'samples':len(contract_cell['samples'])}
def segment_profile(eye,target,h,cells,native_rows):
    d=tuple(b-a for a,b in zip(eye,target));breaks={F(0),F(1)}
    for axis in (0,2):
        if not d[axis]:continue
        for k in range(math.ceil(min(eye[axis],target[axis])/6),math.floor(max(eye[axis],target[axis])/6)+1):
            t=(6*k-eye[axis])/d[axis]
            if 0<t<1:breaks.add(t)
    grid=sorted(breaks);rows=[]
    for lo,hi in zip(grid,grid[1:]):
        mid=(lo+hi)/2;pos=tuple(a+mid*v for a,v in zip(eye,d));r=math.floor((12282-pos[2])/6);c=math.floor(pos[0]/6);cell=(r,c);need(cell in cells,'TRAVERSED_CELL');cuts={lo,hi}
        for a,b in (((eye[0]+eye[2]-12282)/6+r-c,(d[0]+d[2])/6),((eye[0]+12282-eye[2])/6-c-r-1,(d[0]-d[2])/6)):
            if b and lo<(-a/b)<hi:cuts.add(-a/b)
        tri=NW if cells[cell]==['NW_SE'] else NW+NE;gaps=[]
        for t in sorted(cuts):
            pos=tuple(a+t*v for a,v in zip(eye,d));gaps.append(pos[1]-cell_height(h,pos,cell,tri))
        rows.append({'cell':[r,c],'t':[packed(lo),packed(hi)],'min_vertical_gap_m':packed(min(gaps)),'native_sample_max_residual_m':native_rows[cell]['max_residual_m']['NW_SE'],'retains_both':cells[cell]!=['NW_SE']})
    need(rows,'EMPTY_PROFILE');return {'minimum_gap_m':packed(min(q(r['min_vertical_gap_m']) for r in rows)),'segments':rows}
def main():
    doc,guard,cells,probes,h=load();out=ROOT/'product-r0';check_backup(out);product=read(out/'bound-rays.json');native=read(list(PINS)[3]);contract=read(list(PINS)[4]);capture=read(list(PINS)[5]);original={(b['cap'],b['probe'],b['frame']):b for b in doc['cases']};guards={(b['cap'],b['probe'],b['frame']):b for b in guard['cases']};excluded=set();promoted=set()
    kernel=BASE/'cap-lateral-witness-20261112/source-r0/ray_geometry.py';need(sha(kernel)=='ac81cabd2d1d432155070d6021907560ee7560c23a2fa7d04b7bfae42260edb2','TRIANGLE_KERNEL')
    for row in product['cases']:
        key=(row['cap'],row['probe'],row['frame']);b=original[key];g=guards[key];p=probes[key[:2]];need(row==expected_row(b,g,p,h,cells),'CASE_MISMATCH');prior_identity(b,g,p,h,cells,row)
        excluded.update(tuple(hit['key'][:2]) for hit in row['excluded_terrain_hits'])
        if row['promoted']:promoted.add(key[:2])
    native_rows={(r['r'],r['c']):r for r in native['cells']};contract_rows={(r['r'],r['c']):r for r in contract['cells']};bindings=[bind_indices(cell,h,native_rows[cell],contract_rows[cell],capture,contract['tolerance_m']) for cell in sorted(excluded)]
    profiles=[]
    for key in sorted(promoted):
        p=probes[key];profile=segment_profile(point(p['origin']),point(p['target']['point']),h,cells,native_rows);need(q(profile['minimum_gap_m'])>0,'PROMOTED_TERRAIN_CLEARANCE');profiles.append({'cap':key[0],'probe':key[1],**profile})
    caps=[]
    for row in product['caps']:
        identity=row['id'];prior=[r['free_probes_all_frames'] for r in guard['caps'] if r['id']==identity];need(len(prior)==1,'PRIOR_CAP');caps.append({**row,'prior_free':prior[0],'conditional_only':sorted(set(row['free_probes_all_frames'])-set(prior[0]))})
    for p,v in PINS.items():need(sha(p)==v,'INPUT_CHANGED')
    result={'status':'CONDITIONAL_CAP_BINDING_REVIEW_INTEGRATED','product_sha256':sha(out/'bound-rays.json'),'caps':caps,'promoted_rays':len(promoted),'promoted_cases':sum(r['promoted'] for r in product['cases']),'numeric_diagonal_bindings':bindings,'continuous_profiles':profiles,'kernel_pin':{'path':str(kernel),'sha256':sha(kernel)},'limits':LIMITS+['Roadway hits remain separate, not Visual occluders.','Cont65 witnesses exist only under the sampled-family model; clearance is SOURCE geometry, not a native minimum guarantee.','Consumer shares source binding and scalar guards; height formula and interval traversal have separate implementations.']};dump(ROOT/'review-guards.json',result);print(json.dumps({'status':result['status'],'caps':caps,'promoted_rays':len(promoted),'minimum_gaps_m':[float(q(p['minimum_gap_m'])) for p in profiles]}))
if __name__=='__main__':main()
