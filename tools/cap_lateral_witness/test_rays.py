from pathlib import Path
import sys,unittest,copy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ray_geometry import *
from source import Source,choose_target,instance_candidates,CAP_IDS,FRAMES
from consume import validate_cases
from evaluate import evaluate
from review_checks import target_guards,water_column,refine_case

WALL=np.array([[1.,-2.,-2.],[1.,4.,-2.],[1.,1.,4.]])
class PredicateTests(unittest.TestCase):
    def both(self,o,t,q,kind,wanted):
        for fn in (plane_halfspaces,barycentric_segment):self.assertEqual(fn(point(o),point(t),q),(kind,wanted))
    def test_vertical_wall(self):self.both((0,1,0),(2,1,0),WALL,'POINT',(F(1,2),F(1,2)))
    def test_behind_target(self):self.both((0,1,0),(2,1,0),WALL+[2,0,0],None,None)
    def test_behind_eye(self):self.both((0,1,0),(2,1,0),WALL-[2,0,0],None,None)
    def test_offset_from_axis(self):self.both((0,1,8),(2,1,8),WALL,None,None)
    def test_rotated_winding(self):self.both((0,1,0),(2,1,0),WALL[::-1],'POINT',(F(1,2),F(1,2)))
    def test_edge_contact(self):self.both((0,-2,-2),(2,-2,-2),WALL,'POINT',(F(1,2),F(1,2)))
    def test_oblique_ray(self):self.both((0,0,0),(4,4,0),WALL,'POINT',(F(1,4),F(1,4)))
    def test_coplanar_interval(self):self.both((-1,0,0),(3,0,0),[[0,0,0],[2,0,0],[0,0,2]],'COPLANAR',(F(1,4),F(3,4)))
    def test_parallel_disjoint(self):self.both((-1,1,0),(3,1,0),[[0,0,0],[2,0,0],[0,0,2]],None,None)
    def test_coplanar_outside(self):self.both((3,0,0),(4,0,0),[[0,0,0],[2,0,0],[0,0,2]],None,None)
    def test_degenerate_is_inconclusive(self):self.both((0,1,0),(2,1,0),[[1,1,0],[1,1,0],[1,1,0]],'DEGENERATE_POTENTIAL',None)
    def test_own_endpoint_only_exempt(self):
        keys=[[0,10,0,5,0]];o=point((0,1,0));t=point((1,1,0));mesh=np.array([WALL])
        for independent in (False,True):
            r=inspect_mesh(o,t,mesh,keys,[0,10,0,5],independent);self.assertFalse(r['hits']);self.assertEqual(len(r['own_endpoint']),1)
    def test_own_coplanar_overlap_blocks(self):
        mesh=np.array([[[0,0,0],[2,0,0],[0,0,2]]],float)
        for exact in (False,True):
            r=inspect_mesh(point((0,0,0)),point((1,0,0)),mesh,[[0,10,0,5,0]],[0,10,0,5],exact);self.assertEqual(len(r['hits']),1);self.assertFalse(r['own_endpoint'])
    def test_other_face_endpoint_blocks(self):
        for exact in (False,True):
            r=inspect_mesh(point((0,1,0)),point((1,1,0)),np.array([WALL]),[[0,10,0,6,0]],[0,10,0,5],exact);self.assertEqual(len(r['hits']),1)
    def test_roadway_not_own_visual(self):
        for exact in (False,True):
            r=inspect_mesh(point((0,1,0)),point((1,1,0)),np.array([WALL]),[[1,10,0,5,0]],[0,10,0,5],exact);self.assertEqual(r['hits'][0]['key'][0],1)
    def test_nan_rejected(self):
        q=np.array([WALL]);q[0,0,0]=np.nan
        with self.assertRaisesRegex(ValueError,'MESH_INPUT'):inspect_mesh(point((0,1,0)),point((2,1,0)),q,[[0,0,0,0,0]])
    def test_rounding_does_not_shrink_bbox(self):
        o=(F(1)-F(1,2**60),F(0),F(0));t=(F(2),F(0),F(0));q=np.array([[[1,0,0],[1,1,0],[1,0,1]]],float)
        for exact in (False,True):self.assertEqual(candidate_faces(q,o,t,exact),[0])
    def test_integer_instance_bounds_are_outward(self):
        bounds=np.array([[[0,-1,-1],[1,1,1]],[[3,-1,-1],[4,1,1]]]);o=(F(1)-F(1,2**60),F(0),F(0));t=(F(2),F(0),F(0))
        for exact in (False,True):self.assertEqual(instance_candidates(bounds,o,t,exact).tolist(),[0,1])
    def test_other_terrain_diagonal_is_higher(self):
        h=np.array([[0.,6.],[0.,0.]]);self.assertEqual(height_values(h,F(3),F(12279)),[F(0),F(3)])
    def test_terrain_profile_continuous_candidates(self):
        h=np.zeros((3,3));o=point((1,1,12281));t=point((10,-1,12281));tri,keys=terrain_triangles(h,o,t)
        a=inspect_mesh(o,t,tri,keys);b=inspect_mesh(o,t,tri,keys,independent=True);self.assertEqual(a,b);self.assertTrue(a['hits']);self.assertTrue(all(r['interval']==[[1,2],[1,2]] for r in a['hits']))
    def test_rational_roundtrip_and_bad_denominator(self):
        p=(F(1,3),F(-7,11),F(5));self.assertEqual(unpack_point(pack_point(p)),p)
        with self.assertRaises(ValueError):unpacked([1,0])

class DomainTests(unittest.TestCase):
    def rows(self):return [{'cap':c,'probe':i,'frame':f} for c in CAP_IDS for i in range(8) for f in FRAMES]
    def test_complete_domain(self):validate_cases(self.rows())
    def test_cap_omitted(self):
        with self.assertRaises(ValueError):validate_cases([r for r in self.rows() if r['cap']!=CAP_IDS[0]])
    def test_duplicate_case(self):
        rows=self.rows();rows[-1]=rows[0]
        with self.assertRaises(ValueError):validate_cases(rows)
    def test_unknown_frame(self):
        rows=self.rows();rows[0]['frame']='wrong'
        with self.assertRaises(ValueError):validate_cases(rows)
    def test_target_outside_source_face_rejected(self):
        cap={'face_ids':np.array([1]),'vertices':np.array([[[0,1,0],[1,1,0],[0,1,1]]])};proof={'free_in_all_frames_fragments':[{'key':[1,0,0,0,0,0],'polygons':[[[4,4],[5,4],[4,5]]]}]}
        with self.assertRaisesRegex(ValueError,'TARGET_STRICT_INTERIOR'):choose_target(cap,proof)
    def test_all_frames_keep_vertical_faces(self):
        s=Source.__new__(Source);v=np.array([[[0,0,0],[0,1,0],[0,0,1],[0,0,0]]],float)
        s.raw=[dict(row=0,id=1,kind='Visual',lod=0,v=v,n=np.array([3]),face=np.array([0]),role=np.array([0]),world=False,center=[1.,2.,3.],matrix=[0.,0.,1.,0.,1.,0.,-1.,0.,0.,10.,20.,30.])]
        s.bounds=np.array([[[-100,-100,-100],[100,100,100]]]);wants=[((10,20,30),(9,20,30)),((7,22,31),(6,22,31)),((10,20,30),(11,20,30)),((13,22,29),(14,22,29))]
        for frame,(first,third) in zip(FRAMES,wants):
            a=s.placed_all(frame);b=s.placed_all(frame,True);self.assertTrue(np.array_equal(a['tri'],b['tri']));self.assertEqual(a['tri'].shape,(1,3,3));self.assertEqual(tuple(a['tri'][0,0]),first);self.assertEqual(tuple(a['tri'][0,2]),third)
        s.bounds[:]=0
        with self.assertRaisesRegex(ValueError,'PLACED_OUTSIDE_SCENE_BOUNDS'):s.placed_all('raw_row')
    def test_warped_quad_both_diagonals(self):
        s=Source.__new__(Source);v=np.array([[[0,0,0],[1,0,0],[1,1,1],[0,0,1]]],float)
        s.raw=[dict(row=0,id=1,kind='Visual',lod=0,v=v,n=np.array([4]),face=np.array([0]),role=np.array([2]),world=True)]
        s.bounds=np.array([[[-1,-1,-1],[2,2,2]]]);q=s.placed_all('raw_row');self.assertEqual(q['tri'].shape,(4,3,3));self.assertEqual([k[-1] for k in q['key']],[0,1,2,3])

class ReviewGuardTests(unittest.TestCase):
    def test_stream_pool_all_frames_and_bounds(self):
        s=Source.__new__(Source);v=np.array([[[0,0,0],[0,1,0],[0,0,1],[0,0,0]]],float)
        s.raw=[dict(row=0,id=1,kind='Visual',lod=0,v=v,n=np.array([3]),face=np.array([0]),role=np.array([2]),world=False,center=[1.,2.,3.],matrix=[0.,0.,1.,0.,1.,0.,-1.,0.,0.,10.,20.,30.])]
        s.bounds=np.array([[[-100,-100,-100],[100,100,100]]]);wants=[(10,20,30),(7,22,31),(10,20,30),(13,22,29)]
        for frame,want in zip(FRAMES,wants):
            pool=s.review_water_pool(frame);self.assertEqual(tuple(pool['tri'][0,0]),want);self.assertEqual(pool['checked_vertices'],3);self.assertTrue(np.array_equal(pool['tri'],s.placed_all(frame,True)['tri']))
        s.raw[0]['role'][:]=0;self.assertEqual(s.review_water_pool('raw_row')['tri'].shape,(0,3,3))
        s.bounds[:]=0
        with self.assertRaisesRegex(ValueError,'PLACED_OUTSIDE_SCENE_BOUNDS'):s.review_water_pool('raw_row')
    def test_stream_checks_roadway_but_retains_only_visual_water(self):
        s=Source.__new__(Source);v=np.array([[[0,0,0],[1,0,0],[1,1,1],[0,0,1]]],float)
        s.raw=[dict(row=0,id=1,kind='Visual',lod=0,v=v,n=np.array([4]),face=np.array([0]),role=np.array([2]),world=True)]
        s.bounds=np.array([[[-1,-1,-1],[2,2,2]]]);p=s.review_water_pool('raw_row');self.assertEqual(len(p['key']),4);self.assertEqual(p['checked_vertices'],4)
        s.raw[0]['kind']='Roadway';self.assertEqual(len(s.review_water_pool('raw_row')['key']),0);s.bounds[:]=0
        with self.assertRaisesRegex(ValueError,'PLACED_OUTSIDE_SCENE_BOUNDS'):s.review_water_pool('raw_row')
    def base(self):return {'cap':1,'probe':0,'frame':'raw_row','own_endpoint':[{}],'status':'CONSERVATIVE_SOURCE_SEGMENT_FREE','target_above_both':True,'origin_inside_conservative_boxes':[],'visual_hits':[],'terrain_hits':[],'water_at_or_above_target':[],'nominal_sea_blocks':False}
    def target(self,y=2):
        c={'region':[[0,-1e9,12276],[6,1e9,12282]],'face_ids':np.array([1]),'vertices':np.array([[[0,1,12282],[6,1,12282],[0,1,12276]]],float)}
        p={'target':{'point':pack_point(point((1,1,12281))),'face':1,'part_key':[1,1,12281,0,0,0]},'origin':pack_point(point((1,y,12281))),'target_height_values':[packed(F(999,1000))]};return c,p
    def test_backface_downgrades_free(self):
        c,p=self.target(0);g=target_guards(c,p);r=refine_case(self.base(),g,[]);self.assertEqual(r['status'],'BLOCKED_OR_INCONCLUSIVE');self.assertIn('EYE_BELOW_OR_ON_TARGET_PLANE',r['reasons'])
    def test_margin_is_exact_not_render_tolerance(self):
        c,p=self.target();g=target_guards(c,p);self.assertEqual(g['target_clearance_min_m'],[1,1000]);self.assertTrue(g['eye_above_target_plane'])
    def test_target_column_region_checked(self):
        c,p=self.target();c['region'][1][0]=0
        with self.assertRaisesRegex(ValueError,'TARGET_OUTSIDE_CENSUS'):target_guards(c,p)
    def test_native_cell_identity_checked(self):
        c,p=self.target();p['target']['part_key'][3]=1
        with self.assertRaisesRegex(ValueError,'TARGET_CELL_ID'):target_guards(c,p)
    def test_missing_endpoint_rejected(self):
        b=self.base();b['own_endpoint']=[]
        with self.assertRaisesRegex(ValueError,'OWN_ENDPOINT'):refine_case(b,{},[])
    def test_eye_box_and_sea_reasons(self):
        b=self.base();b['origin_inside_conservative_boxes']=[1];b['nominal_sea_blocks']=True;g=target_guards(*self.target());r=refine_case(b,g,[]);self.assertEqual(r['reasons'],['EYE_IN_BOX','NOMINAL_SEA'])
    def test_degenerate_visual_blocks(self):
        b=self.base();b['visual_hits']=[{'kind':'DEGENERATE_POTENTIAL'}];r=refine_case(b,target_guards(*self.target()),[]);self.assertIn('VISUAL_HIT',r['reasons']);self.assertEqual(r['status'],'BLOCKED_OR_INCONCLUSIVE')
    def test_water_above_eye_guard(self):
        pool={'tri':np.array([[[-1,2,-1],[2,2,-1],[-1,2,2]]],float),'key':[[0,20,0,0,0]],'role':np.array([2])};hits=water_column(pool,point((0,1,0)));self.assertTrue(hits);self.assertFalse(water_column(pool,point((0,3,0))));r=refine_case(self.base(),target_guards(*self.target()),hits);self.assertIn('WATER_AT_OR_ABOVE_EYE',r['reasons'])
    def test_selected_nonwater_rejected(self):
        s=Source.__new__(Source);s.rows={0};s.probes=[];s.poses={'model':np.array([0])};s.scene={'models':[{'group':'other','parts':[{'storage':'selected'}]}]};s.verify=lambda:None
        with self.assertRaisesRegex(ValueError,'SELECTED_WATER_SEMANTICS'):s.extend_eye_columns()

class SceneTests(unittest.TestCase):
    def scene(self,water=False):
        from types import SimpleNamespace
        origin=point((0,1,12280));target=point((2,1,12280));tri=np.array([[[1,0,12279],[1,3,12279],[1,1,12282]]],float)
        if water:tri=np.array([[[1,2,12279],[4,2,12279],[1,2,12282]]],float)
        pool={'tri':tri,'key':[[0 if water else 1,999,0,0,0]],'role':np.array([2 if water else 1]),'row':np.array([0]),'boxes':{}}
        probes=[{'cap':c,'index':i,'origin':pack_point(origin),'target':{'point':pack_point(target)},'rows':[0],'target_identity':[0,c,0,1],'target_above_both':True} for c in CAP_IDS for i in range(8)]
        return SimpleNamespace(h=np.zeros((2048,2)),probes=probes,placed_all=lambda *args:pool)
    def test_roadway_crossing_does_not_occlude_visual(self):
        r=evaluate(self.scene(),True);self.assertTrue(all(c['free_probes_all_frames']==list(range(8)) for c in r['caps']));self.assertTrue(all(c['roadway_hits'] for c in r['cases']))
    def test_water_above_target_blocks_without_crossing_lateral_ray(self):
        r=evaluate(self.scene(True),True);self.assertTrue(all(not c['free_probes_all_frames'] for c in r['caps']));self.assertTrue(all(c['water_at_or_above_target'] and not c['visual_hits'] for c in r['cases']))
    def test_target_below_alternate_terrain_blocks(self):
        s=self.scene()
        for p in s.probes:p['target_above_both']=False
        r=evaluate(s,True);self.assertTrue(all(not c['free_probes_all_frames'] for c in r['caps']))

if __name__=='__main__':unittest.main()
