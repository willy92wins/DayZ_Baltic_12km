from pathlib import Path
import copy,sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from shapely.geometry import Polygon,LineString,mapping,box
from build import analyze,contact_graph
from consume import verify,rational_intervals,partition,independent_window
from common import same
from geometry import intervals_on_edge,bfs_partition,wet_polygon,face_edge_contacts
from contact_proof import interior_witness,source_witness,profile_accounting

def fixture():
    # Two disconnected reference ponds; a broad current water plane joins both.
    # GeoJSON roundtrip is intentional: the real input boundary uses lists.
    geoms=[box(36,12282-42,39,12282-36),box(41,12282-42,44,12282-36)]
    features=[{'type':'Feature','properties':{'class':'pond','osm_id':f'p{i}','level_m':2.0},'geometry':mapping(g)} for i,g in enumerate(geoms)]
    import json
    features=json.loads(json.dumps(features))
    h=np.full((20,20),3.);h[6:9,6:9]=1.
    p=np.full((19,19),2.);f=np.full((19,19,4),2.)
    return {'lakes':{'features':[]},'bodies':{'features':features},'streams':{'features':[]},'profiles':{},
      'terrain':{'heights':h},'footprint':{'plane':p,'field':f},
      'anomalies':{'shores':[{'id':'shore:analytic','vertices':[[6,6],[6,7]],'points':[[36.,12246.],[42.,12246.]],'visual_common_wet_interval':[0.,1.]}]}}

class ReferenceTests(unittest.TestCase):
    def test_hole_and_multiple_intervals(self):
        rings=[[[0,0],[10,0],[10,10],[0,10],[0,0]],[[3,2],[7,2],[7,8],[3,8],[3,2]]]
        edge=[[-5,5],[15,5]];expect=[[.25,.4],[.6,.75]]
        same(rational_intervals(rings,edge),expect)
        same(intervals_on_edge(Polygon(rings[0],rings[1:]),LineString(edge)),expect)
        same(rational_intervals(rings,list(reversed(edge))),expect)

    def test_oblique_and_boundary(self):
        rings=[[[0,0],[4,0],[0,4],[0,0]]]
        same(rational_intervals(rings,[[-1,1],[5,1]]),[[1/6,2/3]])
        same(rational_intervals(rings,[[-1,0],[5,0]]),[[1/6,5/6]])

    def test_point_contact_does_not_merge(self):
        parts=[('a',box(0,0,1,1),'a'),('b',box(1,1,2,2),'b'),('c',box(2,1,3,2),'c')]
        g=contact_graph(parts)
        self.assertEqual(g['components'],[['a'],['b','c']]);self.assertEqual(len(g['point_contacts']),1)

    def test_location_swap_same_count_rejected(self):
        d=fixture();v=analyze(d);verify(v,d)
        v['catalog'][0]['parts'][0]['bounds'],v['catalog'][1]['parts'][0]['bounds']=v['catalog'][1]['parts'][0]['bounds'],v['catalog'][0]['parts'][0]['bounds']
        with self.assertRaisesRegex(ValueError,'CATALOG'):verify(v,d)

    def test_projection_connection_is_separate_from_reference(self):
        d=fixture();v=analyze(d);verify(v,d)
        self.assertEqual(v['reference_graph_before_border']['components'],[['bodies:0/part:0'],['bodies:1/part:0']])
        self.assertTrue(any(len(g['reference_parts'])==2 for g in v['sites'][0]['window']['components']))

    def test_omission_duplicate_interval_and_false_promotion(self):
        d=fixture();v=analyze(d);verify(v,d)
        for kind in ('omit','duplicate','interval','promote'):
            q=copy.deepcopy(v)
            if kind=='omit':q['sites'][0]['reference_context'].pop()
            if kind=='duplicate':q['sites'].append(copy.deepcopy(q['sites'][0]))
            if kind=='interval':q['sites'][0]['reference_context'][0]['edge_intervals'][0][0]+=.01
            if kind=='promote':q['receptors_assigned']=True
            with self.subTest(kind=kind),self.assertRaises(ValueError):verify(q,d)

    def test_graph_partition_identity(self):
        ids=['a','b','c','d'];links=[('a','d'),('b','c')]
        self.assertEqual(bfs_partition(ids,links),partition(ids,links))
        self.assertNotEqual(partition(ids,links),partition(ids,[('a','b'),('c','d')]))

    def test_dry_projection_separation(self):
        d=fixture();d['terrain']['heights'][:,7]=3.
        v=analyze(d);verify(v,d)
        self.assertFalse(any(len(g['reference_parts'])==2 for g in v['sites'][0]['window']['components']))

    def test_wet_triangle_analytic(self):
        p=wet_polygon([[0,0],[6,0],[6,6]],[1,-1,-1])
        self.assertAlmostEqual(p.area,4.5)
        self.assertTrue(wet_polygon([[0,0],[6,0],[6,6]],[0,0,0]).is_empty)

    def test_nonfinite_rejected(self):
        d=fixture();v=analyze(d);verify(v,d);v['sites'][0]['context_radius_m']=float('nan')
        with self.assertRaises(ValueError):verify(v,d)

    def test_thin_sliver_is_not_robust_witness(self):
        rings=[[[0,0],[1e-12,0],[1e-12,1],[0,1],[0,0]]]
        got=interior_witness([5e-13,.5],rings)
        self.assertTrue(got['strict_inside_exact']);self.assertFalse(got['robust'])
        self.assertFalse(interior_witness([0,.5],rings)['strict_inside_exact'])

    def test_exact_source_witness_rejects_dry_point(self):
        d=fixture();self.assertTrue(source_witness([40,12281-36],'6:6:0',d)['robust'])
        d['terrain']['heights'][6:8,6:8]=3
        self.assertFalse(source_witness([40,12281-36],'6:6:0',d)['robust'])

    def test_profiles_selected_excluded_and_unmapped(self):
        d=fixture();d['profiles']={'s':np.zeros((2,6)),'r':np.zeros((2,6))}
        d['bodies']['features'].append({'properties':{'class':'river','id':'r'}})
        d['streams']['features']=[{'properties':{'class':'stream','id':'s','tier_m':1500}}]
        got=profile_accounting(d);self.assertEqual((got['selected_bindings'],got['excluded_tier_bindings']),(1,1))
        d['profiles']['unmapped']=np.zeros((2,6))
        with self.assertRaisesRegex(ValueError,'PROFILE_KEYS_UNACCOUNTED'):profile_accounting(d)

if __name__=='__main__':unittest.main()
