"""Full flagged faces under locally observed cells; retain both if ambiguous."""
from pathlib import Path
import sys,math
WORK=Path(__file__).resolve().parents[2];sys.path.insert(0,str(WORK/'tools/cap_surface_correction'))
from core import *
import geometry as g
UNIT=BASE/'q11-native-slopes-20261112'

def measure(tri,h,cells):
    p=g.polygon(tri);bp=g.plane(tri,True);expected=g.area(p)
    need(expected>0 and min(x[0] for x in p)>=0 and max(x[0] for x in p)<=6*(h.shape[1]-1) and max(x[1] for x in p)<=12282 and min(x[1] for x in p)>=12282-6*(h.shape[0]-1),'CELL_RANGE')
    totals=[F(0),F(0)];high=None;used=[]
    for r in range(math.floor((12282-max(x[1] for x in p))/6),min(h.shape[0]-2,math.floor((12282-min(x[1] for x in p))/6))+1):
        for c in range(math.floor(min(x[0] for x in p)/6),min(h.shape[1]-2,math.floor(max(x[0] for x in p)/6))+1):
            values=[];families=cells.get((r,c),[])
            for i,t in enumerate(g.triangles(h,r,c)):
                hit=g.intersections(p,g.polygon(t));size=g.area(hit)
                if not size:continue
                totals[i//2]+=size
                if families!=['NW_SE'] or i<2:
                    hp=g.plane(t,True);v=max(bp(q)-hp(q) for q in hit);values.append(v)
            if values:
                value=max(values);high=value if high is None else max(high,value)
                used.append({'r':r,'c':c,'retained':['NW_SE'] if families==['NW_SE'] else ['NW_SE','NE_SW'],'high':packed(value)})
    need(totals==[expected,expected] and high is not None,'AREA_COVERAGE')
    return {'high':packed(high),'area':packed(expected),'cells':used}

def main():
    old=BASE/'native-terrain-samples-20261112/runtime/consumed-r1.json'
    need(sha(old)=='a464c6254f912b3dab9512126d7bd31308de8f9b899cb822800fb2c91a1d8539','NATIVE_TERRAIN_PIN')
    import native
    dep=read(UNIT/'native-r2/deployment.json');nc=read(native.check(dep['contract']))
    native.check(next(r for r in nc['inputs'] if Path(r['path'])==UNIT/'discovery.json'))
    d=read(UNIT/'discovery.json');hpin=next(r for r in d['inputs'] if Path(r['path']).name=='heights.npz')
    need(hpin['sha256']=='16873c39505aff39533584d329256f6bf7625e27d2ab73da6dbd567c8c929911' and pin(hpin['path'])==hpin,'HEIGHT_PIN')
    h=loadz(hpin['path'])['heights'];native=read(old);cells={(x['r'],x['c']):x['compatible'] for x in native['cells']}
    rows=[]
    for row in d['rows']:
        if row['normal_dot']<.95:rows.append({'id':row['id'],'face':row['row'],**measure(row['tri_after'],h,cells)})
    need(len(rows)==16,'COUNT')
    result={'status':'FLAGGED_SLOPES_CONDITIONAL_SOURCE_BOUNDS','inputs':[pin(old),pin(UNIT/'discovery.json'),hpin,pin(Path(__file__))],
            'faces':len(rows),'max_b_minus_h_m':max(float(F(*r['high'])) for r in rows),'rows':rows,
            'limits':'Continuous SOURCE geometry conditioned on locally discriminated native terrain cells. Ambiguous/missing cells retain both diagonals. Finite native samples do not prove the universal engine interpolation function.'}
    dump(UNIT/'bound-slopes.json',result);print(json.dumps({k:v for k,v in result.items() if k not in ('inputs','rows')}),flush=True)
if __name__=='__main__':main()
