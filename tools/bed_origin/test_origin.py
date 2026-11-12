from pathlib import Path
from fractions import Fraction as F
from types import SimpleNamespace
import copy,sys,unittest
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from certificate import prove,select,pack
from consume import verify_certificate,verify
from inputs import FRAMES

def fixture(origin=(2,.1,.1)):
    points=[[0,0,0],[1,0,0],[0,1,0],[0,0,1]];indices=[[0,2,3],[0,1,2],[0,1,3],[1,2,3]]
    v=np.zeros((4,4,3));v[:,:3]=np.asarray(points)[indices]
    chunk={'vertices':v,'n':np.full(4,3),'face':np.array([42,43,44,45])}
    vertices=[{'id':[19394363,int(face),j],'point':v[i,j].tolist()} for i,face in enumerate(chunk['face']) for j in range(3)]
    origin=tuple(F(float(x)) for x in origin);cert=prove(vertices,origin,v[0,:3],42,1)
    return chunk,vertices,origin,cert

class Tests(unittest.TestCase):
    def test_outside_unit_tetrahedron_exact(self):
        c,v,o,cert=fixture();self.assertTrue(cert['separated']);self.assertEqual(cert['support'],[1,1]);self.assertEqual(cert['gap'],[1,1])
        self.assertEqual(verify_certificate(cert,v,o,c['vertices'][0,:3],42),(True,1.0))

    def test_inside_on_boundary_and_guard(self):
        for origin in ((.25,.25,.25),(1,0,0),(1+1e-9,0,0)):
            c,v,o,cert=fixture(origin)
            with self.subTest(origin=origin):self.assertFalse(verify_certificate(cert,v,o,c['vertices'][0,:3],42)[0])

    def test_normal_support_and_false_pass_mutants(self):
        c,v,o,cert=fixture()
        for name in ('normal','support','gap','norm2','squared_distance','origin_projection','support_vertices','separated','numerical_guard_m'):
            m=copy.deepcopy(cert)
            if name=='normal':m[name][0][0]*=-1
            elif name=='support_vertices':m[name]=m[name][:-1]
            elif name=='separated':m[name]=False
            else:m[name][0]+=1
            with self.subTest(name=name),self.assertRaises(ValueError):verify_certificate(m,v,o,c['vertices'][0,:3],42)

    def test_omitted_duplicate_same_count_id_and_geometry(self):
        c,v,o,_=fixture()
        for kind in ('omitted','duplicate','id','point'):
            changed=copy.deepcopy(v)
            if kind=='omitted':changed.pop()
            if kind=='duplicate':changed[-1]=copy.deepcopy(changed[0])
            if kind=='id':changed[-1]['id'][1]=99
            if kind=='point':changed[3]['point'][0]=100
            with self.subTest(kind=kind),self.assertRaises(ValueError):
                forged=prove(changed,o,c['vertices'][0,:3],42,1)
                verify_certificate(forged,v,o,c['vertices'][0,:3],42)

    def test_float_selection_is_only_candidate(self):
        c,v,o,_=fixture();i,sign=select(c,o);cert=prove(v,o,c['vertices'][i,:3],int(c['face'][i]),sign)
        self.assertTrue(verify_certificate(cert,v,o,c['vertices'][i,:3],int(c['face'][i]))[0])
        c,v,o,_=fixture((.25,.25,.25));i,sign=select(c,o);cert=prove(v,o,c['vertices'][i,:3],int(c['face'][i]),sign)
        self.assertFalse(verify_certificate(cert,v,o,c['vertices'][i,:3],int(c['face'][i]))[0])

    def test_consumer_direct_duplicate_identity(self):
        c,v,o,cert=fixture();v[-1]['id']=v[0]['id'];cert['vertex_ids']=[row['id'] for row in v]
        with self.assertRaisesRegex(ValueError,'VERTEX_IDENTITIES'):verify_certificate(cert,v,o,c['vertices'][0,:3],42)

    def test_full_receipt_fixed_segment_and_no_global_acceptance(self):
        c,v,o,cert=fixture();probe={'origin':[pack(x) for x in o],'target':[[0,1],[0,1],[0,1]]}
        s=SimpleNamespace(chunk=c,edge={'probe':probe},pins={},scene=SimpleNamespace(inputs={}))
        value={'status':'SOURCE_ORIGIN_CERTIFICATE_WRITTEN','edge':'608:0','instance':19394363,**probe,'pins':{},'scene_inputs':{},'frames':list(FRAMES),'certificate':cert,
          'claims':{'native_frame':False,'render_visibility':False,'native_water_volume':False,'map_repaired':False}}
        self.assertEqual(verify(value,s)['status'],'SOURCE_SEGMENT_FREE_WITH_ORIGIN_SEPARATOR')
        for kind in ('origin','target','frame','acceptance','instance'):
            changed=copy.deepcopy(value)
            if kind in ('origin','target'):changed[kind][0][0]+=1
            if kind=='frame':changed['frames']=changed['frames'][:-1]
            if kind=='acceptance':changed['claims']['map_repaired']=True
            if kind=='instance':changed['instance']+=1
            with self.subTest(kind=kind),self.assertRaises(ValueError):verify(changed,s)

if __name__=='__main__':unittest.main()
