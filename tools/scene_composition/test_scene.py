from fractions import Fraction as F
from itertools import product
from pathlib import Path
import copy,sys,unittest
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bounds,build,consume
from sources import check_faces,check_pose_ids,check_pilot_info

def rational_box(box,matrix,transpose=False):
    values=[]
    for corner in product(*[(int(box[0,i]),int(box[1,i])) for i in range(3)]):
        values.append([sum(F(corner[i])*F(float(matrix[j*3+i if transpose else i*3+j])) for i in range(3))+F(float(matrix[9+j])) for j in range(3)])
    low=[min(v[i] for v in values) for i in range(3)];high=[max(v[i] for v in values) for i in range(3)]
    return low,high

def model(name,child=None,world=False):
    return {'name':name,'frame':'ALREADY_WORLD_UNCERTIFIED' if world else 'LOCAL_FOUR_HYPOTHESES','center':[.2,-.7,2.1],
      'proxies':[] if child is None else [{'target':child[0],'model':child[1],'matrix':[1,0,0,0,1,0,0,0,1,20,-.1,0]}]}

class SceneTests(unittest.TestCase):
    def test_literal_negative_rounding_and_rational_corners(self):
        box=np.array([[-7,-3,-5],[4,8,9]],dtype=np.int64)
        cases=[[1,0,0,0,1,0,0,0,1,-.25,.1,10],
               [0,0,-1,0,1,0,1,0,0,33,-2,-17],
               [.6,0,-.8,0,1.25,0,.8,0,.6,.1,-.9,-12.3],
               [1,-1e-30,0,1e-30,1,0,0,0,1,-1e-30,1e-30,0]]
        for mat,transpose in product(cases,[False,True]):
            with self.subTest(mat=mat,transpose=transpose):
                a=bounds.affine(box,mat,transpose);b=bounds.consumer_affine(box,mat,transpose)
                self.assertTrue(np.array_equal(a,b));low,high=rational_box(box,mat,transpose)
                self.assertTrue(all(F(int(a[0,i]))<=low[i] and F(int(a[1,i]))>=high[i] for i in range(3)))
        self.assertEqual(bounds.affine(np.zeros((2,3),int),cases[0]).tolist(),[[-1,0,10],[0,1,10]])

    def test_batch_four_hypotheses_and_caps(self):
        b=np.array([[[-1,-2,-3],[3,4,5]],[[-10,-20,-30],[30,40,50]]]);c=np.array([[1.2,-2.8,3.1],[-5,6,7]])
        m=np.array([[1,0,0,0,1,0,0,0,1,100,0,200],[0,0,1,0,1,0,-1,0,0,200,50,500]],float)
        self.assertTrue(np.array_equal(bounds.hypotheses(b,c,m),bounds.consumer_hypotheses(b,c,m)))
        # Exact rational oracle also includes the literal non-integer center.
        for box,center,mat in zip(b,c,m):
            actual=bounds.hypotheses(box,center,mat)
            for shifted,transposed,corner in product([False,True],[False,True],product(*zip(box[0],box[1]))):
                p=[F(int(corner[i]))+(F(float(center[i])) if shifted else 0) for i in range(3)]
                for j in range(3):
                    value=sum(p[i]*F(float(mat[j*3+i if transposed else i*3+j])) for i in range(3))+F(float(mat[9+j]))
                    self.assertTrue(F(int(actual[0,j]))<=value<=F(int(actual[1,j])))
        for bad,why in [(np.full((2,3),100001),'BOX_CAP')]:
            with self.assertRaisesRegex(ValueError,why):bounds.affine(bad,m[0])
        m[0,0]=17
        with self.assertRaisesRegex(ValueError,'MATRIX_CAP'):bounds.hypotheses(b,c,m)

    def test_proxy_complete_omitted_wrong_cycle(self):
        models=[model('root',(1,'child')),model('child')];own=np.array([[[-1,-1,-1],[1,1,1]],[[-4,0,-2],[4,1,2]]])
        correct=build.merge_proxies(models,own)
        self.assertTrue(np.array_equal(correct,consume.independent_proxy_boxes(models,own)))
        omitted=copy.deepcopy(models);omitted[0]['proxies']=[]
        self.assertFalse(np.array_equal(correct,build.merge_proxies(omitted,own)))
        wrong=copy.deepcopy(models);wrong[0]['proxies'][0]['model']='another'
        for fn in (build.merge_proxies,consume.independent_proxy_boxes):
            with self.assertRaisesRegex(ValueError,'PROXY_BINDING'):fn(wrong,own)
            cycle=[model('a',(1,'b')),model('b',(0,'a'))]
            with self.assertRaisesRegex(ValueError,'PROXY_CYCLE'):fn(cycle,own)
            missing=[model('root',(2,'missing'))]
            with self.assertRaisesRegex(ValueError,'PROXY_MISSING|PROXY_BINDING'):fn(missing,own[:1])

    def test_world_pilot_not_transformed_again_and_pose_mutant(self):
        proto=np.array([[[100,5,200],[110,10,220]],[[-2,0,-4],[2,1,4]]]);centers=np.zeros((2,3));world=np.array([True,False])
        models=np.array([0,1]);mat=np.array([[1,0,0,0,1,0,0,0,1,999,999,999],[1,0,0,0,1,0,0,0,1,20,0,30]],float)
        actual=build.place_boxes(proto,centers,world,models,mat)
        self.assertTrue(np.array_equal(actual[0],proto[0]));self.assertTrue(np.array_equal(actual,consume.expected_placement(proto,centers,world,models,mat)))
        self.assertFalse(np.array_equal(actual,build.place_boxes(proto,centers,np.array([False,False]),models,mat)))
        mat[1,9]+=1;self.assertFalse(np.array_equal(actual,build.place_boxes(proto,centers,world,models,mat)))

    def test_lateral_vertex_and_origin_outside_query(self):
        points=np.array([[0,0,0],[20,0,0],[20,0,5]]) # origin is20m from the lateral cap
        box=bounds.enclosing(points)[None,:,:];region=[[19,-1,4],[21,1,6]]
        self.assertEqual(bounds.candidates(box,region).tolist(),[0])
        self.assertFalse(all(region[0][i]<=0<=region[1][i] for i in range(3)))
        truncated=bounds.enclosing(np.array([[0,0,0],[1,0,0],[1,0,1]]))[None,:,:]
        self.assertEqual(bounds.candidates(truncated,region).tolist(),[])

    def test_face_and_section_completeness(self):
        v=np.zeros((2,4,3));v[0,:3]=[[0,0,0],[1,0,0],[0,1,0]];v[1]=[[2,0,0],[3,0,0],[3,1,0],[2,1,0]]
        n=np.array([3,4]);ids=np.array([1,0]);sections=np.array([0,1])
        self.assertEqual(len(check_faces(v,n,ids,sections,2,[1,1])),7)
        with self.assertRaisesRegex(ValueError,'FACE_COVERAGE'):check_faces(v[:1],n[:1],ids[:1],sections[:1],2,[1,1])
        with self.assertRaisesRegex(ValueError,'FACE_COVERAGE'):check_faces(v,n,np.array([0,0]),sections,2,[1,1])
        with self.assertRaisesRegex(ValueError,'SECTION_COUNTS'):check_faces(v,n,ids,np.array([0,0]),2,[1,1])

    def test_duplicate_id_and_pilot_proxy(self):
        check_pose_ids(np.array([101,202,303],dtype=np.uint32))
        with self.assertRaisesRegex(ValueError,'POSE_ID_UNIQUE'):check_pose_ids(np.array([101,101,303],dtype=np.uint32))
        check_pilot_info({'name':'pilot','proxies':[]},'pilot')
        with self.assertRaisesRegex(ValueError,'PILOT_PROXIES'):check_pilot_info({'name':'pilot','proxies':[{'model':'child'}]},'pilot')

    def test_query_metadata_mutants(self):
        poses={'model':np.array([0,1]),'matrix':np.array([[1,0,0,0,1,0,0,0,1,0,0,0],[1,0,0,0,1,0,0,0,1,30,0,40]])}
        models=[{'group':'a'},{'group':'b'}];selected=np.array([0,1])
        good={'purpose':'CONTEXT_NOT_ROAD_WIDTH','padding_m':100,'region':[[-10,-1e9,-10],[10,1e9,10]],'origins_outside_xz':1,'groups':{'a':1,'b':1}}
        consume.verify_query_metadata(good,selected,poses,models)
        for key,bad,why in [('origins_outside_xz',0,'QUERY_ORIGINS'),('groups',{'a':2},'QUERY_GROUPS'),('region',[[-10,-1,-10],[10,1,10]],'QUERY_PURPOSE')]:
            changed=copy.deepcopy(good);changed[key]=bad
            with self.assertRaisesRegex(ValueError,why):consume.verify_query_metadata(changed,selected,poses,models)

if __name__=='__main__':unittest.main()
