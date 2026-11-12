"""Recompute classification; use barycentric plane evaluation for target height."""
from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import *
def cell_height(h,t,cell,triangles):
    x,y,z=t;r,c=cell
    verts=[(F(c*6),F.from_float(float(h[r,c])),F(12282-r*6)),(F(c*6+6),F.from_float(float(h[r,c+1])),F(12282-r*6)),(F(c*6+6),F.from_float(float(h[r+1,c+1])),F(12276-r*6)),(F(c*6),F.from_float(float(h[r+1,c])),F(12276-r*6))]
    values=[]
    for tri in triangles:
        a,b,d=[verts[i] for i in tri];ab=(b[0]-a[0],b[2]-a[2]);ad=(d[0]-a[0],d[2]-a[2]);p=(x-a[0],z-a[2]);det=ab[0]*ad[1]-ab[1]*ad[0];u=(p[0]*ad[1]-p[1]*ad[0])/det;v=(ab[0]*p[1]-ab[1]*p[0])/det
        if min(u,v)>=0 and u+v<=1:values.append(a[1]+u*(b[1]-a[1])+v*(d[1]-a[1]))
    need(values,'NO_TERRAIN_TRIANGLE');return max(values)
NW=((0,1,2),(0,2,3));NE=((0,1,3),(1,2,3))
def independent_height(h,t,cells):
    cell=((12282-t[2])//6,t[0]//6);need(cell in cells,'TARGET_CELL');return cell_height(h,t,cell,NW if cells[cell]==['NW_SE'] else NW+NE)
def expected_row(b,g,p,h,cells):
    key=(b['cap'],b['probe'],b['frame']);target=point(p['target']['point']);eye=point(p['origin']);height_value=independent_height(h,target,cells);clearance=target[1]-height_value;allowed={cell:set((0,1)) if families==['NW_SE'] else set(range(4)) for cell,families in cells.items()};kept=[];excluded=[]
    for hit in b['terrain_hits']:
        kr,kc,tri=hit['key'];need((kr,kc) in allowed and tri in range(4),'CONSUMER_HIT_KEY');(kept if tri in allowed[(kr,kc)] else excluded).append(hit)
    need(len(b['own_endpoint'])==1 and b['own_endpoint'][0]['key'][:4]==p['target_identity'] and b['own_endpoint'][0]['interval']==[[1,1],[1,1]],'CONSUMER_ENDPOINT')
    facts={'TARGET_NOT_ABOVE_RETAINED_TERRAIN':clearance<=0,'EYE_BELOW_OR_ON_TARGET_PLANE':q(g['upward_plane_side'])<=0,'EYE_IN_BOX':bool(b['origin_inside_conservative_boxes']),'VISUAL_HIT':bool(b['visual_hits']),'TERRAIN_HIT':bool(kept),'WATER_AT_OR_ABOVE_TARGET':bool(b['water_at_or_above_target']),'NOMINAL_SEA':min(eye[1],target[1])<=F(3,4),'WATER_AT_OR_ABOVE_EYE':bool(g['water_at_or_above_eye'])};reasons=[name for name,flag in facts.items() if flag]
    return {'cap':key[0],'probe':key[1],'frame':key[2],'status':'BLOCKED_OR_INCONCLUSIVE' if reasons else 'CONDITIONAL_SOURCE_SEGMENT_FREE','reasons':reasons,'target_clearance_m':packed(clearance),'retained_terrain_hits':kept,'excluded_terrain_hits':excluded,'promoted':not reasons and g['status']!='CONSERVATIVE_SOURCE_SEGMENT_FREE'}
def validate_row(row,b,g,p,h,cells):need(row==expected_row(b,g,p,h,cells),'CASE_MISMATCH')
def main(dest=None):
    start=time.monotonic();doc,guards,cells,probes,h=load();out=ROOT/'product-r0';check_backup(out);saved=read(out/'bound-rays.json');domain(saved['cases']);need(saved['schema']=='baltic-cap-terrain-binding-v1' and saved['status']=='PRODUCED_NOT_CONSUMED' and saved['input_pins']=={str(p):v for p,v in PINS.items()} and saved['limits']==LIMITS,'PRODUCT_HEADER')
    originals={(r['cap'],r['probe'],r['frame']):r for r in doc['cases']};guardrows={(r['cap'],r['probe'],r['frame']):r for r in guards['cases']}
    for row in saved['cases']:
        key=(row['cap'],row['probe'],row['frame']);validate_row(row,originals[key],guardrows[key],probes[key[:2]],h,cells)
    need(saved['caps']==summary(saved['cases']),'CAP_SUMMARY')
    for p,v in PINS.items():need(sha(p)==v,'INPUT_CHANGED')
    result={'status':'CONDITIONAL_CAP_TERRAIN_BINDING_CONSUMED','product_sha256':sha(out/'bound-rays.json'),'caps':saved['caps'],'cases':128,'promoted_cases':sum(r['promoted'] for r in saved['cases']),'excluded_terrain_hits':sum(len(r['excluded_terrain_hits']) for r in saved['cases']),'limits':LIMITS,'seconds':time.monotonic()-start};dump(dest or ROOT/'consumed-r0.json',result);print(json.dumps(result))
if __name__=='__main__':main(Path(sys.argv[1]) if len(sys.argv)>1 else None)
