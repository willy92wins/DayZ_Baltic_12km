from pathlib import Path
from fractions import Fraction as F
import copy,sys,unittest
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from common import FRAMES,Scene
from profiles import boundary,grid_profile,other_profiles,proposed_probe,point,surface_overlap
from consume import compare,edges_expected,grid_expected,other_expected,probe_expected,independent_hull,verify,placed_other,continuations,exact_joint,selection_coverage,segment_constraints
from rays import hull_interval,separated_with_margin,prepare,inspect

def data():
    v=np.array([[36,3,54],[42,3,54],[42,3,48],[36,3,48]],float)
    bed=np.zeros((2,4,3));bed[0,:3]=v[[0,1,2]];bed[1,:3]=v[[0,2,3]]
    target={'bed':bed,'bed_n':np.array([3,3],np.uint8),'bed_source_ids':np.array([[0,0],[1,0]]),'source_category':np.array(['CAP_START','BODY'])}
    h=np.full((20,20),2.75);fp={'plane':np.full((19,19),np.nan),'field':np.full((19,19,4),np.nan)}
    return target,h,fp

def chunk(v,identity=99,role=0,world=True):
    vertices=np.asarray(v,float)
    return {'vertices':vertices,'n':np.full(len(vertices),4),'face':np.arange(len(vertices)),
      'role':np.full(len(vertices),role),'row':identity,'id':identity,'model':77,'kind':'Visual','lod':0,
      'world':world,'center':np.zeros(3),'matrix':np.array([1,0,0,0,1,0,0,0,1,0,0,0],float)}

def ray_fixture():
    d,h,fp=data();edge=next(e for e in boundary(d) if e['a'][0]==e['b'][0]==42)
    probe=proposed_probe(edge,grid_profile(edge,h,fp),d,h,fp)
    bed=chunk(d['bed'],0,1);bed['n'][:]=3;bed['id']=19394363;bed['model']=3579
    return d,h,fp,edge,probe,bed

class Tests(unittest.TestCase):
    def test_complete_boundary_not_diagonal(self):
        d,h,fp=data();a=boundary(d);self.assertEqual(len(a),4);compare(a,edges_expected(d))
        self.assertEqual({x['category'] for x in a},{'CAP_START','BODY'})

    def test_manifold_duplicate_rejected(self):
        d,_,_=data();d['bed']=np.concatenate([d['bed']]*3);d['bed_source_ids']=np.tile(d['bed_source_ids'],(3,1))
        with self.assertRaisesRegex(ValueError,'NONMANIFOLD'):boundary(d)

    def test_grid_and_continuous_linear_height(self):
        d,h,fp=data();x,z=np.meshgrid(np.arange(20)*6,114-np.arange(20)*6);h[:]=.1*x+.2*z
        edge={'a':[35,20,55],'b':[49,23,41]};a=grid_profile(edge,h,fp);b=grid_expected(edge,h,fp);compare(a,b,'grid')
        self.assertGreater(len(a),2);self.assertEqual(a[0]['t'][0],[0,1]);self.assertEqual(a[-1]['t'][1],[1,1])
        self.assertAlmostEqual(float(F(*a[0]['terrain'][0])),14.5)

    def test_gridline_keeps_both_water_fields(self):
        _,h,fp=data();fp['plane'][:]=3;fp['field'][:]=3;fp['field'][:,6,:]=4
        edge={'a':[36,5,49],'b':[36,5,53]};a=grid_profile(edge,h,fp);compare(a,grid_expected(edge,h,fp),'grid')
        self.assertTrue(any(len(x['nominal_water'])==2 for x in a))

    def test_profiles_triangle_exact_intersection(self):
        edge={'a':[-1,4,1],'b':[5,4,1]};tri=np.array([[0,2,0],[4,2,0],[0,2,4]],float)
        from consume import overlap
        a=surface_overlap(edge,tri);compare(a,overlap(edge,tri));self.assertEqual(a['t'],[[1,6],[2,3]]);self.assertEqual(a['b_minus_surface'],[[2,1],[2,1]])

    def test_side_occluder_and_clear_segment(self):
        tri=[[1,0,0],[1,2,0],[1,0,2]];o=point([0,.5,.5]);p=point([2,.5,.5])
        self.assertEqual(hull_interval(o,p,tri),('TRIANGLE',(F(1,2),F(1,2))))
        self.assertEqual(hull_interval(o,p,tri),independent_hull(o,p,tri))
        q=point([0,3,3]);r=point([2,3,3]);self.assertEqual(hull_interval(q,r,tri),(None,None));self.assertTrue(separated_with_margin(q,r,tri))

    def test_coplanar_segment_triangle(self):
        tri=[[0,0,0],[4,0,0],[0,0,4]];o=point([-1,0,1]);p=point([5,0,1])
        self.assertEqual(hull_interval(o,p,tri),('TRIANGLE',(F(1,6),F(2,3))))
        self.assertEqual(hull_interval(o,p,tri),independent_hull(o,p,tri))

    def test_segment_inside_nonplanar_quad_hull(self):
        quad=[[0,0,0],[4,0,0],[0,4,0],[0,0,4]];o=point([.2,.2,.2]);p=point([.3,.3,.3])
        self.assertEqual(hull_interval(o,p,quad),('QUAD_CONVEX_HULL',(F(0),F(1))))
        self.assertEqual(hull_interval(o,p,quad),independent_hull(o,p,quad))

    def test_planar_quad_and_degenerate(self):
        quad=[[0,0,0],[4,0,0],[4,0,4],[0,0,4]];o=point([2,-1,2]);p=point([2,1,2])
        self.assertEqual(hull_interval(o,p,quad),independent_hull(o,p,quad))
        self.assertEqual(hull_interval(o,p,[[0,0,0]]*3)[0],'DEGENERATE_POTENTIAL')

    def test_probe_inside_face_and_outward(self):
        d,h,fp=data()
        for e in boundary(d):
            grid=grid_profile(e,h,fp);p=proposed_probe(e,grid,d,h,fp);compare(p,probe_expected(e,grid,d,h,fp),'probe')
            self.assertEqual(p['target_above_source_terrain'],[1,4])

    def test_missing_changed_id_and_nan(self):
        d,h,fp=data();value=boundary(d)
        for mut in ('omit','duplicate','category','nan'):
            got=copy.deepcopy(value)
            if mut=='omit':got.pop()
            if mut=='duplicate':got[0]=copy.deepcopy(got[1])
            if mut=='category':got[0]['category']='BODY' if got[0]['category']=='CAP_START' else 'CAP_START'
            if mut=='nan':got[0]['a'][0]=float('nan')
            with self.subTest(mut=mut),self.assertRaises(ValueError):compare(got,edges_expected(d))

    def test_water_roadway_is_separate(self):
        edge={'a':[.2,3,.2],'b':[.8,3,.2]};v=np.zeros((1,4,3));v[0,:3]=[[0,2,0],[1,2,0],[0,2,1]]
        visual={'vertices':v,'role':np.array([2]),'n':np.array([3]),'row':2,'id':12,'model':5,'face':np.array([0]),'kind':'Visual'}
        road={**visual,'vertices':v.copy(),'kind':'Roadway'};road['vertices'][:,:,1]+=.5
        a=other_profiles(edge,[visual,road],0);compare(a,other_expected(edge,[visual,road],0));self.assertNotEqual(a[0]['surface_y'],a[1]['surface_y'])

    def test_inspect_offaxis_occluder_origin_outside(self):
        d,h,fp,e,p,bed=ray_fixture()
        obstacle=chunk([[[-157,2.8,50],[-157,3.8,50],[-157,3.8,52],[-157,2.8,52]]],world=False)
        obstacle['matrix'][9]=200
        scene=SimpleNamespace(raw=[bed,obstacle]);placed=Scene.placed(scene,'raw_row')
        self.assertGreater(obstacle['matrix'][9],44)
        self.assertEqual(inspect(p,e,prepare([bed]),0,h,fp)['status'],'CONSERVATIVE_SOURCE_SEGMENT_FREE')
        result=inspect(p,e,prepare(placed),0,h,fp)
        self.assertEqual(result['status'],'BLOCKED_OR_INCONCLUSIVE_SOURCE_SEGMENT')
        self.assertEqual([x['instance'] for x in result['hits']],[99])
        compare(result,inspect(p,e,prepare(placed_other(scene,'raw_row','Visual')),0,h,fp,independent_hull))
        # Same receiver model: only the receiving face is excluded, not its sibling.
        sibling=copy.deepcopy(placed[1]);sibling['row']=0;sibling['id']=bed['id'];sibling['face'][:]=5
        self.assertEqual(inspect(p,e,prepare([bed,sibling]),0,h,fp)['hits'][0]['face'],5)

    def test_inspect_ground_nominal_water_and_visual_water(self):
        _,h,fp,e,p,bed=ray_fixture()
        for kind in ('terrain','nominal','visual'):
            ground=h.copy();field=copy.deepcopy(fp);chunks=[bed]
            if kind=='terrain':ground[:]=4
            if kind=='nominal':field['plane'][:]=4;field['field'][:]=4
            if kind=='visual':
                water=chunk([[[40,3,49],[45,3,49],[40,3,54],[0,0,0]]],88,2);water['n'][:]=3;chunks.append(water)
            result=inspect(p,e,prepare(chunks),0,ground,field)
            flag={'terrain':'source_terrain_blocks','nominal':'source_nominal_water_blocks','visual':'visual_water_at_or_above_target'}[kind]
            with self.subTest(kind=kind):
                self.assertTrue(result[flag]);self.assertEqual(result['status'],'BLOCKED_OR_INCONCLUSIVE_SOURCE_SEGMENT')
                for k,v in segment_constraints(p,chunks,ground,field).items():compare(result[k],v,'SEGMENT:'+k)

    def test_inspect_origin_full_aabb_is_inconclusive(self):
        _,h,fp,e,p,bed=ray_fixture()
        # The ray misses these two faces, but its origin is inside their model box.
        box=chunk([[[40,3,50],[44,3,50],[44,4,50],[40,4,50]],[[40,3,52],[44,3,52],[44,4,52],[40,4,52]]])
        result=inspect(p,e,prepare([bed,box]),0,h,fp)
        self.assertFalse(result['hits']);self.assertEqual(result['origin_inside_conservative_model_boxes'],[99])
        self.assertEqual(result['status'],'BLOCKED_OR_INCONCLUSIVE_SOURCE_SEGMENT')

    def test_manual_rotation_translation_center_and_no_double_pose(self):
        local=chunk([[[1,2,3]]*4],world=False);local['center']=np.array([4,5,6]);local['matrix']=np.array([0,0,1,0,1,0,-1,0,0,100,10,200])
        scene=SimpleNamespace(raw=[local]);expected={'raw_row':[97,12,201],'raw_column':[103,12,199],'center_row':[91,17,205],'center_column':[109,17,195]}
        for frame,want in expected.items():
            self.assertEqual(Scene.placed(scene,frame)[0]['vertices'][0,0].tolist(),want)
            self.assertEqual(placed_other(scene,frame,'Visual')[0]['vertices'][0,0].tolist(),want)
        local['world']=True
        self.assertEqual(Scene.placed(scene,'center_column')[0]['vertices'][0,0].tolist(),[1,2,3])

    def test_continuation_union_gaps_duplicates_and_boundary_side(self):
        s={'instance':9,'model':3,'kind':'Visual','face':0,'role':'other_bed','same_height_all_along':True,'t':[[0,1],[1,2]],'b_minus_surface':[[0,1],[0,1]]}
        other={**s,'face':1,'t':[[1,2],[1,1]]}
        self.assertEqual(continuations([s,other])[0]['faces'],[0,1])
        self.assertEqual(continuations([s,{**other,'t':[[3,4],[1,1]]}]),[])
        with self.assertRaisesRegex(ValueError,'DUPLICATE_SURFACE'):continuations([s,s])
        edge={'a':[0,0,0],'b':[0,0,1]};tri=[[0,0,0],[0,0,1],[1,0,0]]
        neighbor=chunk([[[0,0,0],[0,0,1],[-1,0,0],[0,0,0]]],9,1);neighbor['n'][:]=3
        cont={**continuations([{**s,'t':[[0,1],[1,1]]}])[0]}
        self.assertTrue(exact_joint(edge,tri,cont,[neighbor]))
        neighbor['vertices'][0,2,0]=1
        self.assertFalse(exact_joint(edge,tri,cont,[neighbor]))

    def test_positive_endpoint_without_midpoint_probe_fails(self):
        e={'id':'1:0','grid':[{'b_minus_h':[[-2,1],[1,1]]}],'probe':None}
        with self.assertRaisesRegex(ValueError,'POSITIVE_EDGE'):selection_coverage([e])

    def test_verify_full_fixture_and_mutants(self):
        d,h,fp,_,_,bed=ray_fixture();scene=SimpleNamespace(target=d,h=h,fp=fp,raw=[bed],target_row=0,inputs={},
          region=[[34,-1e9,46],[44,1e9,56]],bounds=np.array([[[36,3,48],[42,3,54]]]),
          poses={'ids':np.array([19394363]),'model':np.array([3579])})
        edges=[]
        for e in boundary(d):
            grid=grid_profile(e,h,fp);probe=proposed_probe(e,grid,d,h,fp)
            edges.append({**e,'grid':grid,'probe':probe,'frames':{f:{'other_surfaces':[],'ray':inspect(probe,e,prepare([bed]),0,h,fp)} for f in FRAMES}})
        value={'target_id':19394363,'target_row':0,'region':scene.region,'candidates':[{'row':0,'id':19394363,'model':3579}],
          'edges':edges,'inputs':{},'claims':{'full_target_boundary':True,'native_frame':False,'visibility':False,'water_volume':False,'map_repaired':False}}
        # Only the frozen external receipt is stubbed; fixture geometry is analytic.
        with patch('consume.index_contract',return_value={'fixture':True}):
            result=verify(value,scene);self.assertEqual(len(result['free_exterior_in_all_frames']),4)
            for mut in ('missing_instance','same_count_wrong_id','false_ray','false_grid'):
                changed=copy.deepcopy(value)
                if mut=='missing_instance':changed['candidates']=[]
                if mut=='same_count_wrong_id':changed['candidates'][0]['id']+=1
                if mut=='false_ray':changed['edges'][0]['frames']['raw_row']['ray']['source_terrain_blocks']=True
                if mut=='false_grid':changed['edges'][0]['grid'][0]['terrain'][0]=[99,1]
                with self.subTest(mut=mut),self.assertRaises(ValueError):verify(changed,scene)

if __name__=='__main__':unittest.main()
