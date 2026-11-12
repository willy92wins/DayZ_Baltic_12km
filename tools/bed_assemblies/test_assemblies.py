from pathlib import Path
from fractions import Fraction as F
from types import SimpleNamespace
from unittest.mock import patch
import copy,sys,unittest
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from deps import profiles as p,rays,boundary_check as check,FRAMES
from data import Source
from geometry import boundary_from,boundary_expected,positive_intervals,intervals_expected,probe,segment_region,prepare_surfaces,surfaces_expected,refine,validate_probe,report_summary
from consume import verify,candidates_expected
from adjacency import squared_distance,all_piece_edges,nearest

def fixture():
    targets=[];raw=[]
    for row,x in enumerate((36,42)):
        points=np.array([[x,3,54],[x+6,3,54],[x+6,3,48],[x,3,48]],float);bed=np.zeros((2,4,3));bed[:,:3]=points[[[0,1,2],[0,2,3]]]
        data={'bed':bed,'bed_source_ids':np.array([[0,0],[1,0]]),'source_category':np.array(['CAP_START','BODY'] if row==0 else ['BODY','CAP_END'])}
        targets.append({'id':10+row,'model':row,'row':row,'data':data,'station':[row*6,(row+1)*6]})
        ch={'id':10+row,'model':row,'row':row,'kind':'Visual','world':True,'vertices':bed,'n':np.full(2,3),'face':np.arange(2),'role':np.ones(2,dtype=int)}
        raw.extend([ch,{**ch,'kind':'Roadway'}])
    s=SimpleNamespace(site='fixture',targets=targets,raw=raw,spec={'ids':[10,11],'faces':4,'boundary':6},inputs={},
      h=np.full((20,20),2.75),fp={'plane':np.full((19,19),np.nan),'field':np.full((19,19,4),np.nan)},
      bounds=np.array([[[36,3,48],[42,3,54]],[[42,3,48],[48,3,54]]]),region=[[34,-1e9,46],[50,1e9,56]],
      poses={'ids':np.array([10,11]),'model':np.array([0,1])},rows=np.array([0,1]))
    s.metadata=lambda:Source.metadata(s);s.dependencies=lambda:{}
    return s

def product(s):
    edges,joints=boundary_from(s);target={t['id']:t['data'] for t in s.targets};rows=[];registry={};census={}
    for e in edges:
        grid=p.grid_profile(e,s.h,s.fp);prs=[]
        for i,lo,hi in positive_intervals(grid):
            pr=probe(e,i,lo,hi,target[e['instance']]['bed'][e['array_face'],:3],s.h,s.fp)
            selected=Source.query(s,segment_region(pr),s.rows);pr.update(candidate_rows=selected.tolist(),candidate_ids=s.poses['ids'][selected].tolist(),frames={});prs.append(pr)
        rows.append({**e,'grid':grid,'probes':prs,'frames':{}})
    for f in FRAMES:
        visual=check.placed_other(s,f,'Visual');road=check.placed_other(s,f,'Roadway');prepared={ch['row']:(ch,lo,hi) for ch,lo,hi in rays.prepare(visual)}
        for e in rows:
            e['frames'][f]={'other_surfaces':p.other_profiles(e,visual+road,e['row'])}
            for pr in e['probes']:
                selected=[prepared[i] for i in pr['candidate_rows']];chunks=[c for c,_,_ in selected];ray=rays.inspect(pr,e,selected,e['row'],s.h,s.fp)
                pr['frames'][f]={'ray':ray,'refined':refine(pr,ray,chunks,s.spec['ids'],registry,census)}
    return {'site':'fixture','status':'ASSEMBLED_BED_BOUNDARY_SOURCE_WRITTEN','targets':s.metadata(),'region':s.region,
      'candidates':[{'row':int(i),'id':int(s.poses['ids'][i]),'model':int(s.poses['model'][i])} for i in s.rows],'joints':joints,'edges':rows,'origin_certificates':registry,'origin_vertex_census':census,
      'inputs':{},'dependencies':{},'summary':report_summary(rows),'claims':{'complete_site_boundary':True,'native_frame':False,'render_visibility':False,'water_volume':False,'human_defect_localized':False,'map_repaired':False}}

class Tests(unittest.TestCase):
    def test_complete_assembly_removes_only_internal_joint(self):
        s=fixture();edges,joints=boundary_from(s);self.assertEqual(len(edges),6);self.assertEqual(len(joints),1)
        self.assertEqual(joints[0]['owners'],[[10,0,1],[11,1,2]])
        self.assertEqual((edges,joints),boundary_expected(s));self.assertEqual({e['category'] for e in edges},{'BODY','CAP_START','CAP_END'})

    def test_duplicate_overlaid_piece_rejected(self):
        s=fixture();s.targets[1]['data']=copy.deepcopy(s.targets[0]['data'])
        with self.assertRaises(ValueError):boundary_from(s)
        with self.assertRaises(ValueError):boundary_expected(s)

    def test_nonmanifold_and_vertical_cap_rejected(self):
        s=fixture();s.targets.append(copy.deepcopy(s.targets[0]))
        with self.assertRaises(ValueError):boundary_from(s)
        s=fixture();s.targets[0]['data']['bed'][0,:3,0]=36
        with self.assertRaises(ValueError):boundary_from(s)

    def test_short_positive_piece_not_missed_by_negative_midpoint(self):
        grid=[{'t':[[0,1],[1,1]],'b_minus_h':[[-2,1],[1,10]]}]
        self.assertEqual(positive_intervals(grid),[(0,F(20,21),F(1))]);self.assertEqual(positive_intervals(grid),intervals_expected(grid))
        for gaps,want in [([[0,1],[0,1]],[]),([[1,1],[-1,1]],[(0,F(0),F(1,2))]),([[0,1],[1,1]],[(0,F(0),F(1))])]:
            grid[0]['b_minus_h']=gaps;self.assertEqual(positive_intervals(grid),want)

    def test_query_keeps_high_water_and_off_origin_geometry(self):
        s=fixture();e=next(e for e in boundary_from(s)[0] if e['a'][0]==e['b'][0]==48);grid=p.grid_profile(e,s.h,s.fp)
        part,lo,hi=positive_intervals(grid)[0];pr=probe(e,part,lo,hi,s.targets[1]['data']['bed'][e['array_face'],:3],s.h,s.fp);q=segment_region(pr)
        s.bounds=np.array([[[47,100,48],[51,101,54]],[[48,2,49],[50,4,53]],[[100,0,0],[101,1,1]]])
        self.assertEqual(Source.query(s,q).tolist(),[0,1]);self.assertEqual(candidates_expected(s,q).tolist(),[0,1])

    def test_probe_inset_perpendicular_outward(self):
        s=fixture();e=boundary_from(s)[0][0];grid=p.grid_profile(e,s.h,s.fp);part,lo,hi=positive_intervals(grid)[0];tri=s.targets[0]['data']['bed'][e['array_face'],:3]
        pr=probe(e,part,lo,hi,tri,s.h,s.fp);validate_probe(pr,e,tri);bad=copy.deepcopy(pr);bad['target'][0][0]+=1
        with self.assertRaises(ValueError):validate_probe(bad,e,tri)

    def test_prepared_surface_profiles_and_distinct_water(self):
        s=fixture();e=boundary_from(s)[0][0];chunks=s.raw
        want=p.other_profiles(e,chunks,e['row']);check.compare(want,surfaces_expected(e,prepare_surfaces(chunks)))
        water=copy.deepcopy(chunks[0]);water['role'][:]=2;water['vertices'][:,:,1]=4
        road={**water,'kind':'Roadway','vertices':water['vertices'].copy()};road['vertices'][:,:,1]=5
        result=surfaces_expected(e,prepare_surfaces([water,road]));self.assertNotEqual(result[0]['surface_y'],result[-1]['surface_y'])

    def test_refine_full_hull_and_duplicate_census(self):
        pts=np.array([[0,0,0],[1,0,0],[0,1,0],[0,0,1]],float);v=np.zeros((4,4,3));v[:,:3]=pts[[[0,2,3],[0,1,2],[0,1,3],[1,2,3]]]
        ch={'id':10,'world':True,'vertices':v,'n':np.full(4,3),'face':np.arange(4)};pr={'id':'fixture/g0','origin':[[4,5]]*3}
        ray={'origin_inside_conservative_model_boxes':[10],'hits':[],'source_terrain_blocks':False,'source_nominal_water_blocks':False,'visual_water_at_or_above_target':False}
        registry={};census={};got=refine(pr,ray,[ch],[10],registry,census);self.assertEqual(got['status'],'CONSERVATIVE_SOURCE_SEGMENT_FREE')
        check.compare(got,refine(pr,ray,[ch],[10],registry,census,True,set()))
        bad=copy.deepcopy(census);bad['10'][-1]=bad['10'][0]
        with self.assertRaises(ValueError):refine(pr,ray,[ch],[10],registry,bad,True,set())
        ray['hits']=[{'blocker':1}];self.assertEqual(refine(pr,ray,[ch],[10],{}, {})['status'],'BLOCKED_OR_INCONCLUSIVE_SOURCE_SEGMENT')

    def test_full_consumer_positive_and_identity_mutants(self):
        s=fixture();v=product(s)
        with patch('consume.check.index_contract',return_value={'fixture':True}):
            result=verify(v,s);self.assertEqual(result['boundary_edges'],6);self.assertGreaterEqual(len(result['free_in_all_frames']),6)
            for kind in ('piece','candidate','edge','joint','positive','profile','false_ray','promotion'):
                changed=copy.deepcopy(v)
                if kind=='piece':changed['targets'][0]['id']=99
                if kind=='candidate':changed['candidates'][0]['id']=99
                if kind=='edge':changed['edges'][0]=copy.deepcopy(changed['edges'][1])
                if kind=='joint':changed['joints']=[]
                if kind=='positive':changed['edges'][0]['probes']=[]
                if kind=='profile':changed['edges'][0]['grid'][0]['terrain'][0]=[99,1]
                if kind=='false_ray':changed['edges'][0]['probes'][0]['frames']['raw_row']['ray']['source_terrain_blocks']=True
                if kind=='promotion':changed['claims']['map_repaired']=True
                with self.subTest(kind=kind),self.assertRaises(ValueError):verify(changed,s)

    def test_full_certificate_mutants_and_registry_coverage(self):
        s=fixture();ch=s.raw[0];extra=np.array([[[30,10,100],[31,10,100],[36,3,48],[0,0,0]]],float)
        ch['vertices']=np.concatenate([ch['vertices'],extra]);ch['n']=np.array([3,3,3]);ch['face']=np.array([0,1,2]);ch['role']=np.array([1,1,0]);s.bounds[0]=[[30,3,48],[42,10,100]]
        value=product(s);self.assertTrue(value['origin_certificates'])
        key=next(k for k,v in value['origin_certificates'].items() if v['certificate']['separated'])
        with patch('consume.check.index_contract',return_value={'fixture':True}):
            verify(value,s)
            for kind in ('gap','normal','separated','extra','missing','census'):
                bad=copy.deepcopy(value)
                if kind in ('gap','normal'):
                    at=bad['origin_certificates'][key]['certificate'][kind]
                    if kind=='normal':at=at[0]
                    at[0]+=1
                if kind=='separated':bad['origin_certificates'][key]['certificate']['separated']=False
                if kind=='extra':bad['origin_certificates']['unused']=copy.deepcopy(bad['origin_certificates'][key])
                if kind=='missing':del bad['origin_certificates'][key]
                if kind=='census':bad['origin_vertex_census']['999']=[[999,0,0]]
                with self.subTest(kind=kind),self.assertRaises(ValueError):verify(bad,s)

    def test_full_high_water_and_surface_omission(self):
        s=fixture();v=np.array([[[20,100,30],[80,100,30],[20,100,90],[0,0,0]]],float)
        water={'id':20,'row':2,'model':2,'kind':'Visual','world':True,'vertices':v,'n':np.array([3]),'face':np.array([0]),'role':np.array([2])}
        s.raw.append(water);s.bounds=np.concatenate([s.bounds,np.array([[[20,100,30],[80,100,90]]])]);s.rows=np.arange(3)
        s.poses={'ids':np.array([10,11,20]),'model':np.arange(3)};value=product(s)
        with patch('consume.check.index_contract',return_value={'fixture':True}):
            self.assertEqual(verify(value,s)['free_in_all_frames'],[])
            for kind in ('candidate','surface','water_flag'):
                bad=copy.deepcopy(value);pr=bad['edges'][0]['probes'][0]
                if kind=='candidate':pr['candidate_rows'].remove(2);pr['candidate_ids'].remove(20)
                if kind=='surface':bad['edges'][0]['frames']['raw_row']['other_surfaces']=[]
                if kind=='water_flag':pr['frames']['raw_row']['ray']['visual_water_at_or_above_target']=False
                with self.subTest(kind=kind),self.assertRaises(ValueError):verify(bad,s)

    def test_subnanometre_profile_mutation_rejected(self):
        s=fixture();value=product(s);old=F(*value['edges'][0]['grid'][0]['b_minus_h'][0]);value['edges'][0]['grid'][0]['b_minus_h'][0]=p.packed(old+F(1,10**9))
        with self.assertRaises(ValueError):verify(value,s)

    def test_segment_distance_crossing_skew_parallel_and_ulp_gap(self):
        cases=[(([0,0,0],[2,0,0],[1,-1,0],[1,1,0]),F(0)),
          (([0,0,0],[2,0,0],[1,-1,3],[1,1,3]),F(9)),
          (([0,0,0],[2,0,0],[0,2,0],[2,2,0]),F(4)),
          (([0,0,0],[1,0,0],[1+1/1024,0,0],[2,0,0]),F(1,1024**2))]
        for args,want in cases:
            with self.subTest(args=args):self.assertEqual(squared_distance(*args)[0],want)

    def test_nearest_other_piece_ignores_own_and_reports_endpoints(self):
        s=fixture();e=next(e for e in boundary_from(s)[0] if e['a'][0]==e['b'][0]==36);result=nearest(e,all_piece_edges(s))
        self.assertEqual(result['squared_distance'],[36,1]);self.assertTrue(all(x['owners'][0][0]==11 for x in result['nearest_edges']))

if __name__=='__main__':unittest.main()
