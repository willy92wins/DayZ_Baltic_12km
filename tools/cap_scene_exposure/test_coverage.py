from pathlib import Path
import copy,hashlib,sys,tempfile,unittest
import json
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from shapely.geometry import Polygon
from inputs import Inputs,geom,FRAMES,LIMITS,candidate_rows,exact_xz_orientation
from coverage import F,subtract,all_free,measures,compare,profile,positive_parts,reconcile_zero_area

def pool(tris,keys=None,kinds=None,roles=None):
    a=np.asarray(tris,dtype=float).reshape(-1,3,3);n=len(a)
    return {'tri':a,'key':keys or [[20+i,0,0,0] for i in range(n)],'kind':np.array(kinds or [0]*n),'role':np.array(roles or [0]*n),'lo':a[:,:,[0,2]].min(1),'hi':a[:,:,[0,2]].max(1)}
def target():
    q=np.array([[0.,1.,0.],[2.,1.,0.],[0.,1.,2.]])
    return {'id':10,'lod':0},(1,0,0,0,0,0),q
def run_both(qpool):
    cap,key,q=target();bp=geom.plane(q);bp.source_triangle=q;br=geom.plane(q,True);br.source_triangle=q
    poly=[(F(0),F(0)),(F(1),F(0)),(F(1),F(1)),(F(0),F(1))]
    a,free=measures(cap,key,Polygon(poly),bp,qpool);b,rfree=measures(cap,key,poly,br,qpool,True);compare(a,b);return b

class CoverageTests(unittest.TestCase):
    def test_overhead_full_occluder(self):
        q=pool([[[0,2,0],[2,2,0],[0,2,2]]]);v=run_both(q);self.assertEqual(v['visual_free_area'],0)
    def test_partial_coverage(self):
        q=pool([[[.5,2,0],[1,2,0],[1,2,1]]]);v=run_both(q);self.assertEqual(v['visual_free_area'],F(3,4))
    def test_overlapping_occluders_union(self):
        q=pool([[[0,2,0],[1,2,0],[1,2,1]],[[0,2,0],[1,2,1],[0,2,1]],[[0,3,0],[1,3,0],[1,3,1]]]);v=run_both(q);self.assertEqual(v['visual_free_area'],0)
    def test_water_model_independent_of_scalar_field(self):
        q=pool([[[0,2,0],[2,2,0],[0,2,2]]],roles=[2]);v=run_both(q);self.assertEqual(v['covered_by_role']['2'],1)
    def test_coplanar_is_possible_cover(self):
        q=pool([[[0,1,0],[2,1,0],[0,1,2]]]);v=run_both(q);self.assertTrue(v['surfaces'][0]['coplanar']);self.assertEqual(v['visual_free_area'],0)
    def test_self_excluded_neighbor_included(self):
        tri=[[[0,1,0],[2,1,0],[0,1,2]]];v=run_both(pool(tri,keys=[[10,0,1,0]]));self.assertEqual(v['visual_free_area'],1)
        v=run_both(pool(tri,keys=[[10,0,2,0]]));self.assertEqual(v['visual_free_area'],0)
    def test_roadway_not_visual_occluder(self):
        v=run_both(pool([[[0,2,0],[2,2,0],[0,2,2]]],kinds=[1]));self.assertEqual(v['visual_free_area'],1);self.assertEqual(v['surfaces'][0]['area_overlap'],1)
    def test_height_crossing_inside_overlap(self):
        v=run_both(pool([[[0,0,0],[2,4,0],[0,0,2]]]));self.assertEqual(v['visual_free_area'],F(1,2))
    def test_missing_candidate_cache_rejected(self):
        p=pool([[[0,2,0],[2,2,0],[0,2,2]]]);p['lo'][:]=100
        with self.assertRaises(ValueError):run_both(p)
    def test_missing_profile_candidate_cache_rejected(self):
        p=pool([[[0,2,0],[2,2,0],[0,2,2]]]);p['lo'][:]=100;e=(1,(0.,1.,.5),(2.,1.,.5))
        with self.assertRaises(ValueError):compare(profile(e,p),profile(e,p,True))
    def test_vertical_boundary_fails_closed(self):
        p=pool([[[0,2,0],[2,2,0],[0,2,2]]]);e=(1,(0.,0.,0.),(0.,1.,0.))
        for exact in (False,True):
            with self.assertRaisesRegex(ValueError,'VERTICAL_BOUNDARY_EDGE'):profile(e,p,exact)
    def test_below_cap_is_free(self):
        v=run_both(pool([[[0,0,0],[2,0,0],[0,0,2]]]));self.assertEqual(v['visual_free_area'],1);self.assertEqual(v['surfaces'][0]['possible_cover_area'],0)
    def test_displaced_xz_has_no_contact(self):
        v=run_both(pool([[[3,2,0],[5,2,0],[3,2,2]]]));self.assertEqual(v['visual_free_area'],1);self.assertEqual(v['surfaces'],[])
    def test_missing_cap_rejected(self):
        import consume
        s=SimpleNamespace(pins={},backup_ok=lambda _:None)
        doc={'schema':'baltic-cap-coverage-v1','status':'PRODUCED_NOT_CONSUMED','limits':LIMITS,'source_pins':[],'caps':[{}, {}, {}]}
        with tempfile.TemporaryDirectory() as td,patch.object(consume,'Inputs',return_value=s):
            p=Path(td);(p/'coverage.json').write_text(json.dumps(doc))
            with self.assertRaisesRegex(ValueError,'DOCUMENT'):consume.main(p,p/'output.json')
    def test_full_boundary_profile(self):
        p=pool([[[0,2,0],[2,2,0],[0,2,2]]]);e=(1,(0.,1.,.5),(2.,1.,.5));a=profile(e,p);b=profile(e,p,True);compare(a,b)
        self.assertEqual(b['surfaces'][0]['t'],[0,F(3,4)]);self.assertEqual(b['surfaces'][0]['b_minus_surface'],[-1,-1])
    def test_subtract_area_conservation(self):
        p=[(F(0),F(0)),(F(1),F(0)),(F(1),F(1)),(F(0),F(1))];cut=[(F(0),F(0)),(F(1),F(0)),(F(0),F(1))]
        self.assertEqual(sum(geom.area(x) for x in subtract(p,cut)),F(1,2))
    def test_duplicate_clipped_vertex_does_not_duplicate_remainder(self):
        p=[(F(0),F(0)),(F(1),F(0)),(F(1),F(1)),(F(0),F(1))];cut=[(F(0),F(0)),(F(1),F(0)),(F(1),F(0)),(F(0),F(1))]
        self.assertEqual(sum(geom.area(x) for x in subtract(p,cut)),F(1,2))
    def test_nan_record_rejected(self):
        with self.assertRaises(ValueError):compare(float('nan'),F(1))
    def test_only_exact_zero_artifact_is_reconciled(self):
        cap,key,q=target();p=[(F(0),F(0)),(F(1),F(0)),(F(1),F(1)),(F(0),F(1))]
        bp=geom.plane(q,True);bp.source_triangle=q;source=pool([[[1,2,0],[2,2,0],[1,2,1]]]);expected,free=measures(cap,key,p,bp,source,True)
        saved={k:(float(v) if isinstance(v,F) else copy.deepcopy(v)) for k,v in expected.items()};saved['covered_by_role']={k:float(v) for k,v in saved['covered_by_role'].items()}
        saved['surfaces']=[{'key':[0,20,0,0,0],'role':0,'area_overlap':1e-13,'other_minus_b':[1.,1.],'possible_cover_area':1e-13,'coplanar':False}]
        self.assertEqual(len(reconcile_zero_area(saved,expected,cap,key,p,source)),1)
        source['tri'][0,0,0]-=2**-30
        with self.assertRaises(ValueError):reconcile_zero_area(saved,expected,cap,key,p,source)

class PlacementTests(unittest.TestCase):
    def test_integer_orientation_matches_fraction_reference(self):
        from fractions import Fraction
        for shift in (0.,1e4):
            for dz in (0.,2**-30,-2**-30):
                q=[[shift,0.,shift],[shift+1.,0.,shift+1.],[shift+2.,0.,shift+2.+dz]]
                a,b,c=[(Fraction(p[0]),Fraction(p[2])) for p in q];want=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);got=exact_xz_orientation(q)
                self.assertEqual((got>0)-(got<0),(want>0)-(want<0))
    def test_census_unbounded_in_y(self):
        bounds=np.array([[[0,12,0],[1,13,1]],[[0,2e9,0],[1,2e9+1,1]],[[0,-2e9,0],[1,-2e9+1,1]],[[5,12,0],[6,13,1]]],float)
        region=np.array([[0,0,0],[2,10,2]],float);self.assertEqual(candidate_rows(bounds,region).tolist(),[0,1,2])
    def source(self,quad=False):
        s=Inputs.__new__(Inputs);v=np.array([[[1.,2.,3.],[2.,2.,3.],[1.,2.,4.],[2.,3.,4.]]]);m=[0.,0.,1.,0.,1.,0.,-1.,0.,0.,10.,20.,30.]
        s.raw=[dict(row=0,id=1,model=0,kind='Visual',lod=0,v=v,n=np.array([4 if quad else 3]),face=np.array([0]),role=np.array([0]),world=False,center=[1.,2.,3.],matrix=m)];return s,{'rows':[0]}
    def test_all_four_frames_and_scalar_consumer(self):
        s,cap=self.source();wants=[(7.,22.,31.),(4.,24.,32.),(13.,22.,29.),(16.,24.,28.)]
        for f,want in zip(FRAMES,wants):
            a=s.placed(cap,f);b=s.placed(cap,f,True);self.assertTrue(np.array_equal(a['tri'],b['tri']));self.assertEqual(tuple(a['tri'][0,0]),want)
    def test_warped_quad_keeps_both_diagonals(self):
        s,cap=self.source(True);p=s.placed(cap,'raw_row');self.assertEqual(p['quads'],1);self.assertEqual(len(p['tri']),4);self.assertEqual([k[-1] for k in p['key']],[0,1,2,3])
    def test_world_no_second_pose(self):
        s,cap=self.source();s.raw[0]['world']=True;p=s.placed(cap,'center_column');self.assertEqual(tuple(p['tri'][0,0]),(1.,2.,3.))
    def test_vertical_surface_recorded(self):
        s,cap=self.source();s.raw[0]['world']=True;s.raw[0]['v'][0,:3]=[[0,0,0],[0,1,0],[0,0,1]];p=s.placed(cap,'raw_row');self.assertEqual(p['vertical'],1);self.assertEqual(len(p['tri']),0)
    def test_exact_degeneracy_does_not_use_float_determinant(self):
        s,cap=self.source();s.raw[0]['world']=True;s.raw[0]['v'][0,:3]=[[0,1,0],[1,1,0],[0,1,1e-13]]
        with patch('numpy.linalg.det',return_value=0.):
            self.assertEqual(len(s.placed(cap,'raw_row')['tri']),0)
            self.assertEqual(len(s.placed(cap,'raw_row',True)['tri']),1)
    def test_nan_source_rejected(self):
        s,cap=self.source();s.raw[0]['v'][0,0,1]=np.nan
        with self.assertRaises(ValueError):s.placed(cap,'raw_row')
    def test_hash_mutant(self):
        s=Inputs.__new__(Inputs);s.pins={}
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'data';p.write_bytes(b'b')
            with self.assertRaises(ValueError):s.seal(p,hashlib.sha256(b'a').hexdigest())

if __name__=='__main__':unittest.main()
