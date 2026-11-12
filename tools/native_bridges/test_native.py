from pathlib import Path
import copy,sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parent))
from consume import judge
from common import H,pose

def fixture():
    # Hand-stated independent observations; no producer or transform helper.
    c={'schema':'baltic-native-bridges-v1','hypotheses':H,'tolerance_m':.03,'rotation_tolerance':1e-5,
       'nonce':'test','world':'baltictrial','objects':[],'faces':519,'vertices':84}
    d={'m_Status':'CAPTURED','m_Error':'','m_Nonce':'test','m_World':'baltictrial','m_Radius':100,
       'm_Started':0,'m_Adopted':0,'m_Finished':168000,'m_Objects':[]}
    for i in range(28):
        t=[0,0,-1,0,1,0,1,0,0,100*i,10,100]
        src=[[0,0,0],[1,0,0],[0,0,2]];world=[[100*i,10,100],[100*i,10,99],[100*i+2,10,100]]
        o={'road_index':i,'shape':'bridge','transform':t,'indices':[0,3,7],
           'local':{'raw':src,'center':[[x,y+2,z] for x,y,z in src]},
           'world':{h:copy.deepcopy(world) for h in H},'faces':18 if i<27 else 33}
        for h in H[1:]:o['world'][h][0][1]+=10
        c['objects'].append(o)
        d['m_Objects'].append({'m_RoadIndex':i,'m_Status':'OBSERVED','m_Shape':'bridge','m_NativeID':500+i,'m_PlayerID':42,
          'm_MoveTime':i*6000,'m_CaptureTime':i*6000+5000,'m_Player':[100*i,15,100],
          'm_FoundCount':2,'m_CargoCount':0,'m_Matches':1,'m_CandidatePoses':[t.copy()],
          'm_Transform':t.copy(),'m_PoseOrders':['row'],'m_BoundingCenter':[0,2,0],'m_LodNames':['geometry','roadway'],'m_RoadwayIndex':1,
          'm_Points':[{'m_Index':j,'m_Local':p.copy(),'m_World':v.copy(),'m_GameWorld':v.copy()} for j,p,v in zip([0,3,7],src,world)]})
    return c,d

class NativeTests(unittest.TestCase):
    def test_positive(self):
        c,d=fixture();r=judge(c,d);self.assertEqual(r['selected'],'raw_row');self.assertFalse(r['physical_acceptance'])
    def test_coverage(self):
        for mutation in ('missing','duplicate','vertex','native_id'):
            c,d=fixture()
            if mutation=='missing':d['m_Objects'].pop()
            elif mutation=='duplicate':d['m_Objects'][1]=d['m_Objects'][0]
            elif mutation=='vertex':d['m_Objects'][0]['m_Points'].pop()
            else:d['m_Objects'][1]['m_NativeID']=500
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):judge(c,d)
    def test_lod_and_pose(self):
        for mutation in ('lod','ambiguous','rotation','translation'):
            c,d=fixture();row=d['m_Objects'][0]
            if mutation=='lod':row['m_RoadwayIndex']=0
            elif mutation=='ambiguous':row['m_CandidatePoses']*=2
            elif mutation=='rotation':row['m_Transform'][0]+=.00002
            else:row['m_Transform'][9]+=.031
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):judge(c,d)
    def test_observation(self):
        for mutation in ('nan','api','nonce','time','observer','status'):
            c,d=fixture();row=d['m_Objects'][0]
            if mutation=='nan':row['m_Points'][0]['m_World'][0]=float('nan')
            elif mutation=='api':row['m_Points'][0]['m_GameWorld'][0]+=.04
            elif mutation=='nonce':d['m_Nonce']='stale'
            elif mutation=='time':row['m_CaptureTime']=4999
            elif mutation=='observer':row['m_Player'][0]+=101
            else:row['m_Status']='TARGET_NOT_UNIQUE'
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):judge(c,d)
    def test_ambiguous_frame(self):
        c,d=fixture()
        for obj in c['objects']:obj['world']['raw_column']=copy.deepcopy(obj['world']['raw_row'])
        self.assertEqual(judge(c,d)['status'],'INCONCLUSIVE_NATIVE_FRAME')
    def test_one_mismatch_prevents_global_pass(self):
        c,d=fixture();d['m_Objects'][-1]['m_Points'][0]['m_Local'][0]+=.04
        self.assertEqual(judge(c,d)['status'],'INCONCLUSIVE_NATIVE_FRAME')
    def test_separate_pose_tolerances(self):
        t=[1,0,0,0,1,0,0,0,1,100,2,100];p=t.copy();p[9]+=.02;self.assertTrue(pose(p,t))
        p[0]+=.00002;self.assertFalse(pose(p,t))
    def test_transposed_pose_identity_and_ambiguity(self):
        c,d=fixture();r=d['m_Objects'][0];t=r['m_Transform'];transposed=[t[j*3+i] for i in range(3) for j in range(3)]+t[9:]
        r['m_CandidatePoses']=[transposed];r['m_Transform']=transposed;r['m_PoseOrders']=['column']
        self.assertEqual(judge(c,d)['selected'],'raw_row')
        r['m_CandidatePoses'].append(t)
        with self.assertRaisesRegex(ValueError,'POSE'):judge(c,d)
    def test_delayed_login_separate_budget(self):
        c,d=fixture();d['m_Adopted']=90000;d['m_Finished']+=90000
        for r in d['m_Objects']:r['m_MoveTime']+=90000;r['m_CaptureTime']+=90000
        self.assertEqual(judge(c,d)['selected'],'raw_row')
        d['m_Finished']=d['m_Adopted']+225001
        with self.assertRaisesRegex(ValueError,'TIME'):judge(c,d)

if __name__=='__main__':unittest.main()
