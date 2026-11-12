from pathlib import Path
import sys,unittest,copy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
from analyze import positive,seam,vertex_trace,analyze
from consume import interval,check_trace,validate,frac

def fixture(height=2.):
    h=np.full((3,3),height);p=np.array([[1.,np.nan],[1.,np.nan]]);f=np.repeat(np.nan_to_num(p)[:,:,None],4,axis=2)
    s={'key':np.empty((0,2),dtype=np.int64),'p':np.empty((0,2,2)),'cell':np.empty((0,2),dtype=np.int64),'tri':np.array([],dtype=np.int64)}
    contacts=[]
    for row,z in [(0,9),(1,3)]:
        step={'t':.5,'left_cell':[row,0],'right_cell':[row,1],'left_triangle':0,'right_triangle':1,'water':[1.,.75],'difference':[height-1,height-.75]}
        contacts.append({'chain':row,'edge':0,'a':[3,z],'b':[9,z],'steps':[step]})
    return s,h,p,f,contacts

def shore_fixture():
    # Hand-stated two incident faces. The shared edge goes north -> south;
    # its roots are t=28/41 and 8/21, so the common wet interval is [28/41,1].
    h=np.full((5,5),3.);h[2,2]=1.1;h[1,2]=2.4;h[2,1]=h[2,3]=h[3,2]=.8
    p=np.full((4,4),np.nan);p[1:3,1:3]=[[1.,2.],[2.,2.]];f=np.repeat(np.nan_to_num(p)[:,:,None],4,axis=2)
    for cell,corner in [((1,1),3),((1,2),2),((2,1),1),((2,2),0)]:f[cell][corner]=1.75
    s={'cell':np.array([[1,1],[1,2]]),'tri':np.array([0,1]),'key':np.array([[187,162],[187,188]]),
       'p':np.array([[[12.,18.-6*28/41],[6.+6*40/53,18.-6*40/53]],[[12.,18.-6*8/21],[13.5,16.5]]])}
    return s,h,p,f,[]

class Tests(unittest.TestCase):
    def test_dry_transitions(self):
        args=fixture();data=analyze(*args);self.assertEqual(validate(data,*args)['roads'],2)
        self.assertEqual({r['category'] for r in data['roads']},{'DRY_POND_SEA_MASK_TRANSITION_SOURCE'})
    def test_wet_step_is_not_dry(self):
        args=fixture(.9);data=analyze(*args);validate(data,*args)
        self.assertEqual({r['category'] for r in data['roads']},{'UNRESOLVED_SOURCE_WATER_STEP'})
        data['roads'][0]['category']='DRY_POND_SEA_MASK_TRANSITION_SOURCE'
        with self.assertRaisesRegex(ValueError,'ROAD_CLASS'):validate(data,*args)
    def test_swap_locations_preserving_counts(self):
        args=fixture();data=analyze(*args);a,b=data['roads'];a['xz'],b['xz']=b['xz'],a['xz']
        with self.assertRaisesRegex(ValueError,'NUMERIC_MISMATCH'):validate(data,*args)
    def test_omission_and_duplicate(self):
        args=fixture();base=analyze(*args)
        for mode in ('omitted','duplicated'):
            data=copy.deepcopy(base)
            if mode=='omitted':data['roads'].pop()
            else:data['roads'][1]=copy.deepcopy(data['roads'][0])
            with self.subTest(mode=mode),self.assertRaisesRegex(ValueError,'IDENTITIES'):validate(data,*args)
    def test_wrong_cell_and_nan(self):
        args=fixture();base=analyze(*args)
        for mode in ('cell','nan'):
            data=copy.deepcopy(base)
            if mode=='cell':data['roads'][0]['sides'][0]['cell']=[1,0]
            else:data['roads'][0]['sides'][0]['water']=float('nan')
            with self.subTest(mode=mode),self.assertRaises(ValueError):validate(data,*args)
    def test_opened_divide(self):
        result=seam([1.1,2.4],[1.,2.],[[1.75,1.],[1.75,2.]])
        self.assertIsNone(result['base_wet_interval']);self.assertEqual(result['category'],'VISUAL_FIELD_OPENS_BASE_DRY_DIVIDE_WITH_SEAM')
        self.assertAlmostEqual(result['visual_common_wet_interval'][1],13/41,14)
        self.assertAlmostEqual(result['max_step_on_common_wet_m'],13/41,14)
    def test_already_wet_and_point_contact(self):
        self.assertIsNotNone(seam([0.,3.],[1.,2.],[[1.,1.],[2.,2.]])['base_wet_interval'])
        self.assertIsNone(positive([0.,0.]));self.assertEqual(positive([0.,1.]),[0.,1.])
        self.assertIsNone(interval([(frac(1),frac(-1)),(frac(-1),frac(1))]))
        with self.assertRaises(ValueError):positive([float('nan'),1.])
    def test_indirect_vertex_connection(self):
        h=np.full((5,5),3.);h[2,2]=1.1;h[1,2]=2.4;h[2,1]=h[2,3]=h[3,2]=.8
        p=np.full((4,4),np.nan);p[1:3,1:3]=[[1.,2.],[2.,2.]];f=np.repeat(np.nan_to_num(p)[:,:,None],4,axis=2)
        for cell,corner in [((1,1),3),((1,2),2),((2,1),1),((2,2),0)]:f[cell][corner]=1.75
        trace=vertex_trace((2,2),h,p,f);check_trace(trace,(2,2),h,p,f)
        self.assertEqual(trace['links'],[[0,2],[1,3],[2,3]])
        self.assertEqual(trace['components'],[[0,1,2,3]]*4);self.assertEqual(trace['predicted'],[1.75]*4)
        trace['links'].append([0,1])
        with self.assertRaisesRegex(ValueError,'TRACE_GRAPH'):check_trace(trace,(2,2),h,p,f)
    def test_complete_shore_consumer(self):
        args=shore_fixture();data=json.loads(json.dumps(analyze(*args)));result=validate(data,*args)
        self.assertEqual(result['shores'],1);self.assertEqual(result['formula_reproduced_endpoints'],2)
        row=data['shores'][0];self.assertEqual(row['key'],187)
        np.testing.assert_allclose(row['visual_common_wet_interval'],[28/41,1.],rtol=0,atol=1e-14)
        self.assertAlmostEqual(row['max_step_on_common_wet_m'],13/41,14)
        self.assertEqual(result['shore_categories'],{'VISUAL_FIELD_OPENS_BASE_DRY_DIVIDE_WITH_SEAM':1})
    def test_shore_tampering_and_coverage(self):
        args=shore_fixture();base=json.loads(json.dumps(analyze(*args)));validate(base,*args)
        for mode in ('points','fields','interval','omitted','duplicate'):
            data=copy.deepcopy(base);row=data['shores'][0]
            if mode=='points':row['points'].reverse()
            elif mode=='fields':row['fields'].reverse()
            elif mode=='interval':row['visual_common_wet_interval']=None
            elif mode=='omitted':data['shores'].clear()
            else:data['shores'].append(copy.deepcopy(row))
            reason={'points':'SHORE_POINTS','fields':'NUMERIC_MISMATCH','interval':'NUMERIC_MISMATCH','omitted':'IDENTITIES','duplicate':'IDENTITIES'}[mode]
            with self.subTest(mode=mode),self.assertRaisesRegex(ValueError,reason):validate(data,*args)
    def test_exact_level_vertex_and_zero_segment(self):
        args=list(fixture());s,h,p,f,c=args;h[0,0]=1.;h[0,1]=h[1,1]=.5
        s.update(cell=np.array([[0,0]]),tri=np.array([0]),key=np.array([[1,4]]),p=np.array([[[0.,12.],[0.,12.]]]))
        # At the one exact-level corner two distinct edges meet at a point;
        # this is retained, not accepted as a normal shoreline segment.
        data=analyze(s,h,p,f,[]);result=validate(data,s,h,p,f,[])
        self.assertEqual([result['equal_faces'],result['zero_segments']],[1,1]);self.assertTrue(all(r['zero_exact'] for r in data['ties']))
        data['ties'][0]['segment']=1
        with self.assertRaisesRegex(ValueError,'TIE_IDENTITY'):validate(data,s,h,p,f,[])

if __name__=='__main__':unittest.main()
