"""Literal observations and adversarial changes, independent of input author."""
from pathlib import Path
import copy,math,types,unittest

consumer=types.ModuleType('consumer');p=Path(__file__).with_name('consume.py')
exec(compile(p.read_bytes(),str(p),'exec'),consumer.__dict__)
H=['raw_row','raw_column','origin_row','origin_column']

def fixture(family='origin'):
    objects=[];observed=[]
    for i,shape in enumerate(('a.p3d','b.p3d','c.p3d')):
        x=100*(i+1)
        if i==0:
            transform=[1,0,0,0,1,0,0,0,1,x,200,300]
            world={'raw_row':[[x,200,299],[x,200,301]],'raw_column':[[x,200,299],[x,200,301]],
                   'origin_row':[[x,200,301],[x,200,303]],'origin_column':[[x,200,301],[x,200,303]]}
        else:
            transform=[0,0,1,0,1,0,-1,0,0,x,200,300]
            world={'raw_row':[[x+1,200,300],[x-1,200,300]],'raw_column':[[x-1,200,300],[x+1,200,300]],
                   'origin_row':[[x-1,200,300],[x-3,200,300]],'origin_column':[[x+1,200,300],[x+3,200,300]]}
        local={'raw':[[0,0,-1],[0,0,1]],'origin':[[0,0,1],[0,0,3]]}
        objects.append({'shape':shape,'indices':[0,1],'local':local,'world':world,'transform':transform})
        points=[{'m_Index':j,'m_Local':copy.deepcopy(local[family][j]),'m_World':copy.deepcopy(world[family+'_row'][j]),
                 'm_GameWorld':copy.deepcopy(world[family+'_row'][j])} for j in (0,1)]
        observed.append({'m_Shape':shape,'m_NativeID':i+50,'m_LodNames':['0.000','roadway'],'m_RoadwayIndex':1,
                         'm_Transform':list(transform),'m_BoundingCenter':[0,0,2],'m_Points':points})
    c={'schema':'baltic-native-lod-v1','nonce':'nonce','world':'baltic_trial','hypotheses':H,'tolerance_m':.03,'objects':objects}
    d={'m_Status':'CAPTURED','m_Error':'','m_Nonce':'nonce','m_World':'baltic_trial','m_Started':100,'m_Finished':200,
       'm_BankRadius':250,'m_BankCentre':[200,100,300],'m_Players':[[200,3,300]],
       'm_BankShapes':['a.p3d','b.p3d','c.p3d','player.p3d'],'m_Objects':observed}
    return c,d

class NativeLodTests(unittest.TestCase):
    def test_raw_and_origin_are_distinct(self):
        for family in ('raw','origin'):
            c,d=fixture(family);r=consumer.judge(c,d)
            self.assertEqual(r['status'],'ROADWAY_NATIVE_FRAME_VERIFIED')
            self.assertEqual(r['selected'],family+'_row')

    def test_vertex_set_corruptions(self):
        for mutation in ('missing','extra','duplicate','float_index'):
            c,d=fixture();p=d['m_Objects'][0]['m_Points']
            if mutation=='missing':p.pop()
            if mutation in ('extra','duplicate'):
                q=copy.deepcopy(p[0]);q['m_Index']=99 if mutation=='extra' else 0;p.append(q)
            if mutation=='float_index':p[0]['m_Index']=0.0
            with self.subTest(mutation=mutation),self.assertRaisesRegex(ValueError,'VERTEX_SET'):consumer.judge(c,d)

    def test_wrong_shape_and_ambiguous_inventory(self):
        for mutation in ('shape','count','inventory'):
            c,d=fixture()
            if mutation=='shape':d['m_Objects'][0]['m_Shape']='other.p3d'
            if mutation=='count':d['m_Objects'].pop()
            if mutation=='inventory':d['m_BankShapes'].append('a.p3d')
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):consumer.judge(c,d)

    def test_lod_selection_is_by_name(self):
        for mutation in ('absent','multiple','wrong_index'):
            c,d=fixture();o=d['m_Objects'][0]
            if mutation=='absent':o['m_LodNames']=['0.000','view']
            if mutation=='multiple':o['m_LodNames'].append('roadway')
            if mutation=='wrong_index':o['m_RoadwayIndex']=0
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):consumer.judge(c,d)

    def test_changed_pose_or_api_disagreement(self):
        c,d=fixture();d['m_Objects'][0]['m_Transform'][-1]+=.04
        with self.assertRaisesRegex(ValueError,'POSE_CHANGED'):consumer.judge(c,d)
        c,d=fixture();d['m_Objects'][0]['m_Points'][0]['m_GameWorld'][0]+=.04
        with self.assertRaisesRegex(ValueError,'NATIVE_APIS_DISAGREE'):consumer.judge(c,d)

    def test_nonfinite_and_bad_binding(self):
        for mutation in ('nan','nonce','world','partial','time','players'):
            c,d=fixture()
            if mutation=='nan':d['m_Objects'][0]['m_Points'][0]['m_Local'][0]=math.nan
            if mutation=='nonce':d['m_Nonce']='old'
            if mutation=='world':d['m_World']='other'
            if mutation=='partial':d['m_Status']='STARTED'
            if mutation=='time':d['m_Finished']=70000
            if mutation=='players':d['m_Players']=[]
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):consumer.judge(c,d)

    def test_no_hypothesis_and_ambiguity_do_not_pass(self):
        c,d=fixture();d['m_Objects'][0]['m_Points'][0]['m_Local'][0]+=.04
        self.assertIsNone(consumer.judge(c,d)['selected'])

    def test_local_and_world_family_ambiguity_does_not_pass(self):
        c,d=fixture('raw')
        for obj in c['objects']:
            obj['local']['origin']=copy.deepcopy(obj['local']['raw'])
            obj['world']['origin_row']=copy.deepcopy(obj['world']['raw_row'])
        self.assertIsNone(consumer.judge(c,d)['selected'])
        c,d=fixture()
        for obj in c['objects']:obj['world']['origin_column']=copy.deepcopy(obj['world']['origin_row'])
        self.assertIsNone(consumer.judge(c,d)['selected'])

if __name__=='__main__':unittest.main()
