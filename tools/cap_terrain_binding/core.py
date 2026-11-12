"""Conditional SOURCE ray classification using locally discriminated terrain cells."""
from pathlib import Path
from fractions import Fraction as F
import hashlib,json,math,zipfile
import numpy as np
BASE=Path('E:/DayZ-Baltic-Build/baltic-resume-20261111');ROOT=BASE/'cap-terrain-binding-20261112'
CAPS=(19394363,19394388,19394389,19394397);FRAMES=('raw_row','center_row','raw_column','center_column')
PINS={
 BASE/'cap-lateral-witness-20261112/product-r0/rays.json':'db2aef11a38c644702c6adac4aa54500469dec54a73a7aa7c863fce7e8ab600c',
 BASE/'cap-lateral-witness-20261112/consumed-r0.json':'f5213982e66e6b135107fa99bbc52000a9d3633ad1839e130c7f296982ed014c',
 BASE/'cap-lateral-witness-20261112/consumed-r1.json':'11004cc250159e1d88ed5e0a6e66664cd8c6fc73fb6a538401915b2f38b083db',
 BASE/'native-terrain-samples-20261112/runtime/consumed-r1.json':'a464c6254f912b3dab9512126d7bd31308de8f9b899cb822800fb2c91a1d8539',
 BASE/'native-terrain-samples-20261112/prepared/contract.json':'f1cb7cd7ad2744b6baa72864726404b3a7a5707008b4af595c62ba7bd4952121',
 BASE/'native-terrain-samples-20261112/runtime/capture.json':'7fd004a923d3f8fc099d5ac171f7619d9f37e7b7024094b4630c2646de218c11',
 BASE/'scene-composition-20261112/product-r1/backup/terrain/heights.npz':'16873c39505aff39533584d329256f6bf7625e27d2ab73da6dbd567c8c929911'}
LIMITS=['Conditional SOURCE geometry under the sampled terrain family, not rendered or physical native visibility.','118 locally unique NW_SE cells use that family; all 22 ambiguous cells retain both diagonals as a conservative terrain envelope.','Four Visual pose hypotheses, all selected LODs and water surfaces retain prior conservative semantics.','No capture, geometry, target, observer or map change. Finite SurfaceY samples do not prove the complete engine function.']
def need(ok,why):
    if not ok:raise ValueError(why)
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_bytes())
def dump(p,v):
    with Path(p).open('x',encoding='utf-8') as f:json.dump(v,f,indent=2,allow_nan=False)
def q(v):
    need(isinstance(v,list) and len(v)==2 and all(type(x) is int for x in v) and v[1]>0,'RATIONAL');r=F(*v);need([r.numerator,r.denominator]==v,'RATIONAL_CANONICAL');return r
def point(p):need(len(p)==3,'POINT');return tuple(q(x) for x in p)
def packed(v):return [v.numerator,v.denominator]
def domain(rows):
    keys=[(r['cap'],r['probe'],r['frame']) for r in rows];need(len(keys)==len(set(keys))==128 and set(keys)=={(c,i,f) for c in CAPS for i in range(8) for f in FRAMES},'CASE_DOMAIN')
def load():
    for p,h in PINS.items():need(sha(p)==h,'INPUT_PIN:'+str(p))
    doc,base,guard,native,contract,capture=[read(p) for p in list(PINS)[:6]]
    need(base['status']=='SOURCE_CAP_LATERAL_SEGMENTS_CONSUMED' and base['product_sha256']==PINS[next(iter(PINS))] and guard['status']=='SOURCE_CAP_LATERAL_REVIEW_GUARDS_VERIFIED','BASE_RECEIPTS')
    need(native['status']=='NATIVE_TERRAIN_SAMPLE_FAMILY_VERIFIED' and native['selected']=='NW_SE' and native['points']==len(capture['m_Points'])==933,'NATIVE_RECEIPT')
    cells={(c['r'],c['c']):c['compatible'] for c in native['cells']};need(len(cells)==len(native['cells'])==140 and set(cells)=={(c['r'],c['c']) for c in contract['cells']},'CELL_DOMAIN')
    need(all('NW_SE' in f and set(f)<={'NW_SE','NE_SW','BILINEAR'} and len(f)==len(set(f)) for f in cells.values()) and sum(f==['NW_SE'] for f in cells.values())==118,'CELL_FAMILIES')
    domain(doc['cases']);domain(guard['cases']);probes={(p['cap'],p['index']):p for p in doc['probes']};need(len(probes)==len(doc['probes'])==32,'PROBE_DOMAIN')
    with np.load(list(PINS)[-1],allow_pickle=False) as z:h=z['heights']
    need(h.shape==(2048,2048) and np.isfinite(h).all(),'HEIGHT_FIELD')
    for probe in probes.values():
        eye=point(probe['origin']);target=point(probe['target']['point']);xs=[eye[0],target[0]];zs=[eye[2],target[2]]
        for r in range(max(0,math.floor((12282-max(zs))/6)-1),min(2046,math.floor((12282-min(zs))/6))+1):
            for c in range(max(0,math.floor(min(xs)/6)-1),min(2046,math.floor(max(xs)/6))+1):need((r,c) in cells,'RAY_CELL_OMITTED')
    return doc,guard,cells,probes,h
def retained(hit,cells):
    k=hit['key'];need(len(k)==3 and all(type(v) is int for v in k) and k[2] in range(4) and tuple(k[:2]) in cells,'HIT_CELL_KEY')
    return not (cells[tuple(k[:2])]==['NW_SE'] and k[2]>=2)
def height(h,target,cells):
    x,y,z=target;r=math.floor((12282-z)/6);c=math.floor(x/6);need((r,c) in cells,'TARGET_CELL');u=x/6-c;v=(12282-z)/6-r
    a,b,e,d=[F.from_float(float(t)) for t in (h[r,c],h[r,c+1],h[r+1,c+1],h[r+1,c])]
    nw=a+(b-a)*u+(e-b)*v if v<=u else a+(e-d)*u+(d-a)*v
    ne=a+(b-a)*u+(d-a)*v if u+v<=1 else e+(d-e)*(1-u)+(b-e)*(1-v)
    return max(nw,ne) if cells[(r,c)]!=['NW_SE'] else nw
def classify(base,guard,probe,h,cells):
    target=point(probe['target']['point']);eye=point(probe['origin']);clearance=target[1]-height(h,target,cells)
    need(len(base['own_endpoint'])==1 and base['own_endpoint'][0]['key'][:4]==probe['target_identity'] and base['own_endpoint'][0]['interval']==[[1,1],[1,1]],'OWN_ENDPOINT')
    keep=[v for v in base['terrain_hits'] if retained(v,cells)];drop=[v for v in base['terrain_hits'] if not retained(v,cells)]
    side=q(guard['upward_plane_side']);need((side>0)==guard['eye_above_target_plane'],'TARGET_SIDE');need(base['nominal_sea_blocks']==(min(eye[1],target[1])<=F(3,4)),'SEA_GUARD')
    reasons=[]
    for fail,name in ((clearance<=0,'TARGET_NOT_ABOVE_RETAINED_TERRAIN'),(side<=0,'EYE_BELOW_OR_ON_TARGET_PLANE'),(bool(base['origin_inside_conservative_boxes']),'EYE_IN_BOX'),(bool(base['visual_hits']),'VISUAL_HIT'),(bool(keep),'TERRAIN_HIT'),(bool(base['water_at_or_above_target']),'WATER_AT_OR_ABOVE_TARGET'),(base['nominal_sea_blocks'],'NOMINAL_SEA'),(bool(guard['water_at_or_above_eye']),'WATER_AT_OR_ABOVE_EYE')):
        if fail:reasons.append(name)
    return {'cap':base['cap'],'probe':base['probe'],'frame':base['frame'],'status':'CONDITIONAL_SOURCE_SEGMENT_FREE' if not reasons else 'BLOCKED_OR_INCONCLUSIVE','reasons':reasons,'target_clearance_m':packed(clearance),'retained_terrain_hits':keep,'excluded_terrain_hits':drop,'promoted':not reasons and guard['status']!='CONSERVATIVE_SOURCE_SEGMENT_FREE'}
def summary(cases):
    return [{'id':c,'free_probes_all_frames':[i for i in range(8) if all(next(r for r in cases if (r['cap'],r['probe'],r['frame'])==(c,i,f))['status']=='CONDITIONAL_SOURCE_SEGMENT_FREE' for f in FRAMES)]} for c in CAPS]
def backup(out):
    rows=[]
    with zipfile.ZipFile(out/'backup.zip','x',compression=zipfile.ZIP_DEFLATED,compresslevel=1) as z:
        for i,(p,h) in enumerate(PINS.items()):
            need(sha(p)==h,'BACKUP_INPUT');name=f'{i:02d}/'+p.name;z.write(p,name);rows.append({'path':str(p),'sha256':h,'bytes':p.stat().st_size,'member':name})
    dump(out/'backup.json',{'archive_sha256':sha(out/'backup.zip'),'rows':rows});check_backup(out)
def check_backup(out):
    b=read(out/'backup.json');need(sha(out/'backup.zip')==b['archive_sha256'] and {r['path']:r['sha256'] for r in b['rows']}=={str(p):h for p,h in PINS.items()},'BACKUP_DOMAIN')
    with zipfile.ZipFile(out/'backup.zip') as z:
        need(len(z.infolist())==len(PINS),'BACKUP_MEMBERS')
        for r in b['rows']:
            with z.open(r['member']) as f:need(hashlib.file_digest(f,'sha256').hexdigest()==r['sha256'] and z.getinfo(r['member']).file_size==r['bytes'],'BACKUP_BYTES')
