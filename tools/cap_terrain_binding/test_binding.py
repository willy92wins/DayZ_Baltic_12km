from pathlib import Path
import sys,unittest,copy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import *
from consume import independent_height,validate_row
from review_checks import prior_identity,bind_indices,segment_profile
class Tests(unittest.TestCase):
    def fixture(self,ambiguous=False):
        h=np.array([[0.,6.],[0.,0.]]);cells={(0,0):['NW_SE','BILINEAR'] if ambiguous else ['NW_SE']}
        p={'origin':[[4,1],[2,1],[12279,1]],'target':{'point':[[3,1],[1,1],[12279,1]]},'target_identity':[0,1,0,0]}
        b={'cap':1,'probe':0,'frame':'raw_row','own_endpoint':[{'key':[0,1,0,0,0],'interval':[[1,1],[1,1]]}],'terrain_hits':[{'key':[0,0,2],'kind':'POINT','interval':[[1,2],[1,2]]}],'origin_inside_conservative_boxes':[],'visual_hits':[],'water_at_or_above_target':[],'nominal_sea_blocks':False}
        g={'upward_plane_side':[1,1],'eye_above_target_plane':True,'water_at_or_above_eye':[],'status':'BLOCKED_OR_INCONCLUSIVE'};return b,g,p,h,cells
    def test_unique_cell_can_remove_only_alternate(self):
        r=classify(*self.fixture());self.assertEqual(r['status'],'CONDITIONAL_SOURCE_SEGMENT_FREE');self.assertTrue(r['promoted']);self.assertEqual(len(r['excluded_terrain_hits']),1)
    def test_ambiguous_cell_keeps_alternate_and_higher_target_surface(self):
        r=classify(*self.fixture(True));self.assertEqual(r['status'],'BLOCKED_OR_INCONCLUSIVE');self.assertEqual(r['target_clearance_m'],[-2,1]);self.assertEqual(len(r['retained_terrain_hits']),1)
    def test_nw_hit_always_remains(self):
        a=list(self.fixture());a[0]['terrain_hits'][0]['key'][2]=0;r=classify(*a);self.assertIn('TERRAIN_HIT',r['reasons']);self.assertFalse(r['promoted'])
    def test_missing_cell_rejected(self):
        a=list(self.fixture());a[0]['terrain_hits'][0]['key'][1]=1
        with self.assertRaisesRegex(ValueError,'HIT_CELL_KEY'):classify(*a)
    def test_bad_triangle_rejected(self):
        a=list(self.fixture());a[0]['terrain_hits'][0]['key'][2]=4
        with self.assertRaisesRegex(ValueError,'HIT_CELL_KEY'):classify(*a)
    def test_other_blockers_cannot_be_promoted(self):
        for name in ('visual_hits','origin_inside_conservative_boxes','water_at_or_above_target'):
            a=list(self.fixture());a[0][name]=[{}];self.assertEqual(classify(*a)['status'],'BLOCKED_OR_INCONCLUSIVE')
    def test_eye_water_cannot_be_promoted(self):
        a=list(self.fixture());a[1]['water_at_or_above_eye']=[{}];self.assertIn('WATER_AT_OR_ABOVE_EYE',classify(*a)['reasons'])
    def test_backface_cannot_be_promoted(self):
        a=list(self.fixture());a[1].update(upward_plane_side=[-1,1],eye_above_target_plane=False);self.assertIn('EYE_BELOW_OR_ON_TARGET_PLANE',classify(*a)['reasons'])
    def test_target_below_unique_height_stays_blocked(self):
        a=list(self.fixture());a[3][:]=2;self.assertIn('TARGET_NOT_ABOVE_RETAINED_TERRAIN',classify(*a)['reasons'])
    def test_nominal_sea_stays_blocked(self):
        a=list(self.fixture());a[2]['target']['point'][1]=[1,2];a[0]['nominal_sea_blocks']=True;self.assertIn('NOMINAL_SEA',classify(*a)['reasons'])
    def test_missing_endpoint_rejected(self):
        a=list(self.fixture());a[0]['own_endpoint']=[]
        with self.assertRaisesRegex(ValueError,'OWN_ENDPOINT'):classify(*a)
    def test_independent_plane_analytic_saddle(self):
        h=np.array([[0.,6.],[0.,0.]]);target=(F(3),F(1),F(12279))
        for families,want in ((['NW_SE'],F(0)),(['NW_SE','NE_SW'],F(3))):
            cells={(0,0):families};self.assertEqual(height(h,target,cells),want);self.assertEqual(independent_height(h,target,cells),want)
    def test_offdiagonal_analytic_heights(self):
        h=np.array([[0.,6.],[0.,0.]]);target=(F(9,2),F(1),F(24561,2))
        self.assertEqual(height(h,target,{(0,0):['NW_SE']}),F(3));self.assertEqual(independent_height(h,target,{(0,0):['NW_SE']}),F(3))
    def test_case_domain_omission_and_duplicate(self):
        rows=[{'cap':c,'probe':i,'frame':f} for c in CAPS for i in range(8) for f in FRAMES];domain(rows)
        with self.assertRaises(ValueError):domain(rows[:-1])
        rows[-1]=rows[0]
        with self.assertRaises(ValueError):domain(rows)
    def test_noncanonical_rational_rejected(self):
        with self.assertRaisesRegex(ValueError,'RATIONAL_CANONICAL'):q([2,2])
    def test_pinned_real_domain(self):
        doc,g,c,p,h=load();self.assertEqual((len(doc['cases']),len(c),len(p)),(128,140,32))
    def test_consumer_rejects_tampered_case(self):
        for mode in ('promoted','move_hit','clearance','ambiguous_exclusion'):
            a=self.fixture(mode=='ambiguous_exclusion');row=classify(*a)
            if mode=='promoted':row['promoted']=not row['promoted']
            elif mode=='move_hit':row['retained_terrain_hits']=row['excluded_terrain_hits'];row['excluded_terrain_hits']=[]
            elif mode=='clearance':row['target_clearance_m']=[999,1]
            else:row['excluded_terrain_hits']=row['retained_terrain_hits'];row['retained_terrain_hits']=[]
            with self.assertRaisesRegex(ValueError,'CASE_MISMATCH'):validate_row(row,*a)
    def guarded(self):
        b,g,p,h,cells=self.fixture();b['target_above_both']=p['target_above_both']=False;g.update(cap=1,probe=0,frame='raw_row',reasons=['TARGET_BETWEEN_DIAGONALS','TERRAIN_HIT'],target_clearance_min_m=[-2,1]);return b,g,p,h,cells
    def test_guard_identity_and_whitelist(self):
        a=self.guarded();prior_identity(*a,classify(*a));a[1]['unknown_guard']=False
        with self.assertRaisesRegex(ValueError,'GUARD_SCHEMA'):prior_identity(*a,classify(*a))
    def test_unknown_prior_reason_cannot_disappear(self):
        a=self.guarded();a[1]['reasons'].append('NEW_BLOCKER')
        with self.assertRaisesRegex(ValueError,'PRIOR_REASONS'):prior_identity(*a,classify(*a))
    def test_target_both_identity_cannot_drift(self):
        a=self.guarded();a[2]['target_above_both']=True
        with self.assertRaisesRegex(ValueError,'TARGET_BOTH_IDENTITY'):prior_identity(*a,classify(*a))
    def native(self):
        uv=((0,0),(1,0),(1,1),(0,1),(.25,.25),(.75,.25),(.25,.75),(.75,.75),(.5,.5));ys=(0,6,0,0,0,3,0,0,0);h=np.array([[0.,6.],[0.,0.]])
        contract={'corners':[0.,6.,0.,0.],'samples':[{'id':i,'xz':[u*6,12282-v*6]} for i,(u,v) in enumerate(uv)]};cap={'m_Points':[{'m_Id':i,'m_X':u*6,'m_Z':12282-v*6,'m_First':y} for i,((u,v),y) in enumerate(zip(uv,ys))]};record={'max_residual_m':{'NW_SE':0.,'NE_SW':3.}}
        return (0,0),h,record,contract,cap,.001
    def test_numeric_indices_bind_without_label_assumption(self):
        result=bind_indices(*self.native());self.assertEqual(result['max_residual_0_1_m'],0);self.assertEqual(result['max_residual_2_3_m'],3)
    def test_native_diagonal_labels_swapped_rejected(self):
        a=self.native()
        for r,y in zip(a[4]['m_Points'],(0,6,0,0,1.5,4.5,1.5,1.5,3)):r['m_First']=y
        with self.assertRaisesRegex(ValueError,'NUMERIC_DIAGONAL_BINDING'):bind_indices(*a)
    def test_continuous_profile_crosses_grid(self):
        cells={(0,0):['NW_SE'],(0,1):['NW_SE']};nr={k:{'max_residual_m':{'NW_SE':.0001}} for k in cells};p=segment_profile((F(1),F(2),F(12281)),(F(11),F(1),F(12281)),np.zeros((3,3)),cells,nr)
        self.assertEqual(q(p['minimum_gap_m']),1);self.assertEqual([r['cell'] for r in p['segments']],[[0,0],[0,1]])
    def test_profile_detects_peak_between_endpoints(self):
        cells={(0,0):['NW_SE'],(0,1):['NW_SE']};nr={k:{'max_residual_m':{'NW_SE':0.}} for k in cells};h=np.array([[0.,6.,0.],[0.,6.,0.],[0.,0.,0.]])
        p=segment_profile((F(1),F(2),F(12281)),(F(11),F(2),F(12281)),h,cells,nr);self.assertLess(q(p['minimum_gap_m']),0)
if __name__=='__main__':unittest.main()
