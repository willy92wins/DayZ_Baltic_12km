"""Independent small observations and corruptions; no input-author import."""
from pathlib import Path
import copy
import hashlib
import importlib.util
import math
import struct
import unittest

def module(name):
    path=Path(__file__).with_name(name+'.py')
    spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(),str(path),'exec'),result.__dict__)
    return result

consumer=module('consume')
packer=module('pack')
H=['raw_row','raw_column','origin_row','origin_column']


def fixture():
    arms=[{'arm':'control','nonce':'control-nonce'},{'arm':'candidate','nonce':'candidate-nonce'}]
    queries=[{'query':i,'object':i//4,'inside':dict(zip(H,[i%4==j for j in range(4)])),
              'expected':{h:i//4 if i%4==j else -1 for j,h in enumerate(H)},'height':200} for i in range(12)]
    objects=[{'shape':n,'world':{h:[[j+1,200,0],[j+11,200,10]] for j,h in enumerate(H)}} for n in ('a.p3d','b.p3d','c.p3d')]
    contract={'schema':'baltic-road-pivot-v1','tolerance_m':.03,'hypotheses':H,'arms':arms,'world':'baltic_trial','queries':queries,'objects':objects}
    inputs=[{'m_Objects':[{'m_Raw':[[0,0,0],[10,0,10]]} for _ in range(3)]} for _ in arms]
    docs=[]
    for arm in arms:
        rows=[];surfaces=[]
        if arm['arm']=='candidate':
            for i,obj in enumerate(objects):
                rows.append({'m_Shape':obj['shape'],'m_NativeID':42+i,'m_Position':[1,200,0],'m_Transform':[1,0,0,0,1,0,0,0,1,1,200,0],
                             'm_BoundIndex':i,'m_RawWorld':[[1,200,0],[11,200,10]],'m_RawGameWorld':[[1,200,0],[11,200,10]],
                             'm_OriginWorld':[[3,200,0],[13,200,10]],'m_OriginGameWorld':[[3,200,0],[13,200,10]]})
        for q in queries:
            hit=arm['arm']=='candidate' and q['inside']['raw_row']
            for d in (0,1,2):
                surfaces.append({'m_Query':q['query'],'m_Direction':d,'m_Ok':True,'m_Height':200 if hit else 1,
                                 'm_NormalX':0,'m_NormalZ':0,'m_Terrain':1,'m_RoadY':200 if hit else 1,
                                 'm_Shape':objects[q['object']]['shape'] if hit else '',
                                 'm_NativeID':42+q['object'] if hit else 0,'m_BoundIndex':q['object'] if hit else -1})
        docs.append({'m_Status':'CAPTURED','m_Error':'','m_Nonce':arm['nonce'],'m_Arm':arm['arm'],'m_World':'baltic_trial',
                     'm_Started':100,'m_Finished':200,'m_BankRadius':250,'m_BankCentre':[200,100,300],
                     'm_Players':[[200,1,300]],'m_Objects':rows,'m_Surfaces':surfaces})
    return contract,inputs,docs


class ProbeTests(unittest.TestCase):
    def test_complete_discriminating_pair(self):
        c,i,d=fixture();r=consumer.judge(c,i,d)
        self.assertEqual(r['status'],'RIGID_ROADWAY_FRAME_VERIFIED')
        self.assertEqual(r['selected'],'raw_row')
        self.assertEqual(r['native_ids'],[42,43,44])

    def test_ground_projection_is_not_a_rigid_pass(self):
        c,i,d=fixture()
        for row in d[1]['m_Surfaces']:row['m_Height']=1
        self.assertEqual(consumer.judge(c,i,d)['status'],'INCONCLUSIVE_RIGID_HYPOTHESES')

    def test_native_integer_boolean_encoding_is_strict(self):
        c,i,d=fixture()
        for doc in d:
            for row in doc['m_Surfaces']:row['m_Ok']=int(row['m_Ok'])
        self.assertEqual(consumer.judge(c,i,d)['selected'],'raw_row')
        for wrong in (2,-1,1.0,'1',None):
            bad=copy.deepcopy(d);bad[1]['m_Surfaces'][0]['m_Ok']=wrong
            with self.subTest(value=wrong),self.assertRaisesRegex(ValueError,'SURFACE_FINITE'):consumer.judge(c,i,bad)

    def test_changed_api_pose_is_not_best_fit(self):
        c,i,d=fixture()
        d[1]['m_Objects'][2]['m_RawWorld'][0][0]=1.04
        d[1]['m_Objects'][2]['m_RawGameWorld'][0][0]=1.04
        self.assertIsNone(consumer.judge(c,i,d)['selected'])

    def test_missing_extra_duplicate_samples(self):
        for mutation in ('missing','extra','duplicate'):
            c,i,d=fixture()
            if mutation=='missing':d[1]['m_Surfaces'].pop()
            else:
                row=copy.deepcopy(d[1]['m_Surfaces'][0])
                if mutation=='extra':row['m_Query']=90
                d[1]['m_Surfaces'].append(row)
            with self.subTest(mutation=mutation),self.assertRaisesRegex(ValueError,'SAMPLE_SET'):consumer.judge(c,i,d)

    def test_wrong_identity_duplicate_and_absent_object(self):
        for mutation in ('shape','id','duplicate','missing','unbound'):
            c,i,d=fixture()
            if mutation=='shape':d[1]['m_Objects'][0]['m_Shape']='other.p3d'
            if mutation=='id':d[1]['m_Surfaces'][0]['m_NativeID']=999
            if mutation=='duplicate':d[1]['m_Objects'].append(copy.deepcopy(d[1]['m_Objects'][0]))
            if mutation=='missing':d[1]['m_Objects'].pop()
            if mutation=='unbound':d[1]['m_Objects'][0]['m_BoundIndex']=-1
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):consumer.judge(c,i,d)

    def test_nan_no_player_stale_nonce_partial_wrong_world(self):
        for mutation in ('nan','no_player','far','nonce','partial','world','time'):
            c,i,d=fixture()
            if mutation=='nan':d[1]['m_Surfaces'][0]['m_Height']=math.nan
            if mutation=='no_player':d[1]['m_Players']=[]
            if mutation=='far':d[1]['m_Players']=[[2000,1,300]]
            if mutation=='nonce':d[1]['m_Nonce']='old'
            if mutation=='partial':d[1]['m_Status']='STARTED'
            if mutation=='world':d[1]['m_World']='chernarusplus'
            if mutation=='time':d[1]['m_Finished']=70000
            with self.subTest(mutation=mutation),self.assertRaises(ValueError):consumer.judge(c,i,d)

    def test_missing_or_extra_arm(self):
        c,i,d=fixture()
        with self.assertRaisesRegex(ValueError,'PAIR'):consumer.judge(c,i,d[:1])
        with self.assertRaisesRegex(ValueError,'PAIR'):consumer.judge(c,i,d+[d[0]])

    def test_control_cannot_contain_target(self):
        c,i,d=fixture();d[0]['m_Objects']=copy.deepcopy(d[1]['m_Objects'])
        with self.assertRaisesRegex(ValueError,'OBJECT_SET'):consumer.judge(c,i,d)

    def test_different_terrain_and_api_disagreement(self):
        c,i,d=fixture();d[1]['m_Surfaces'][0]['m_Terrain']=1.1
        with self.assertRaisesRegex(ValueError,'PAIR_TERRAIN'):consumer.judge(c,i,d)
        c,i,d=fixture();d[1]['m_Objects'][0]['m_RawGameWorld'][0][0]=10
        with self.assertRaisesRegex(ValueError,'NATIVE_APIS_DISAGREE'):consumer.judge(c,i,d)

    def test_archive_literal_and_corruptions(self):
        p=struct.pack
        raw=b'\0'+p('<5I',0x56657273,0,0,0,0)+b'prefix\0test\0\0'
        raw+=b'config.bin\0'+p('<5I',0,0,0,0,4)+b'\0'+b'\0'*20+b'\0raP'
        whole=raw+b'\0'+hashlib.sha1(raw).digest()
        props,entries=packer.archive(whole)
        self.assertEqual(props,{'prefix':'test'})
        self.assertEqual(entries,{'config.bin':(4,hashlib.sha256(b'\0raP').hexdigest())})
        for changed in (whole[:-1],whole+b'x',whole[:-2]+b'xx',whole.replace(b'config.bin',b'../fig.bin')):
            with self.subTest(length=len(changed)),self.assertRaises(ValueError):packer.archive(changed)

    def test_low_probe_and_unbound_contacts_are_diagnostic(self):
        c,i,d=fixture()
        for row in d[1]['m_Surfaces']:
            if row['m_Direction']==1:
                row.update(m_Height=1,m_BoundIndex=-1,m_Shape='ground_proxy.p3d',m_NativeID=123)
        result=consumer.judge(c,i,d)
        self.assertEqual(result['selected'],'raw_row')
        self.assertEqual(result['unbound_contacts'],[0,12])

    def test_sloped_surface_cannot_pass_flat_frame(self):
        c,i,d=fixture();d[1]['m_Surfaces'][0]['m_NormalX']=.01
        self.assertIsNone(consumer.judge(c,i,d)['selected'])

    def test_unbound_target_contact_cannot_pass(self):
        c,i,d=fixture();d[1]['m_Surfaces'][0]['m_BoundIndex']=-1
        self.assertIsNone(consumer.judge(c,i,d)['selected'])

    def test_receipts_bind_exact_instrument_and_package(self):
        c,_,_=fixture()
        for arm in c['arms']:arm['init_sha256']='init-'+arm['arm']
        p={'status':'PACKAGED_PAIR_VERIFIED','arms':[{'arm':a['arm'],'package':{'sha256':'pbo-'+a['arm']}} for a in c['arms']]}
        r={'arms':[{'arm':a['arm'],'retired':True,'package_sha256':'pbo-'+a['arm'],
                    'deployed_before_sha256':'pbo-'+a['arm'],'deployed_after_sha256':'pbo-'+a['arm'],
                    'mission_init_before_sha256':a['init_sha256'],'mission_init_after_sha256':a['init_sha256']} for a in c['arms']]}
        consumer.check_receipts(r,c,p)
        for field in ('package_sha256','deployed_before_sha256','deployed_after_sha256','mission_init_before_sha256','mission_init_after_sha256'):
            changed=copy.deepcopy(r);changed['arms'][1][field]='different'
            with self.subTest(field=field),self.assertRaises(ValueError):consumer.check_receipts(changed,c,p)


if __name__=='__main__':unittest.main()
