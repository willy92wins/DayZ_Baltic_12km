from pathlib import Path
import copy,struct,sys,time,unittest
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import format as f
import main

def fixture():
    mat=[1,0,0,0,1,0,0,0,1,10,2,30]
    classes=struct.pack('<I',1)+b'Land_bridge\0x\\bridge.p3d\0'+struct.pack('<3fII',10,2,30,123,0x80008000)
    road=struct.pack('<H6f',2,9,2,30,11,2,30)+b'\0\1'+struct.pack('<II',2,0x80008000)+b'x\\bridge.p3d\0'+struct.pack('<12f',*mat)
    roads=struct.pack('<I',0)+struct.pack('<I',1)+road+struct.pack('<II',0,0)
    between=b'\0'+struct.pack('<II',0,64)+b'\0'+struct.pack('<II',0,40)+bytes(8)+struct.pack('<II',123,len(roads))
    return classes+between+roads,mat

class Tests(unittest.TestCase):
    def test_literal_prefix_roundtrip(self):
        raw,_=fixture();v=f.parse(raw,(2,2,2,2,6),time.monotonic()+5);f.verify_serialized(v,raw)
        self.assertEqual(v['counts'],[0,1,0,0]);self.assertEqual(v['object_size'],64);self.assertEqual(len(v['classes']),1)

    def test_prefix_and_record_mutants(self):
        raw,_=fixture();v=f.parse(raw,(2,2,2,2,6),time.monotonic()+5)
        with self.assertRaises(ValueError):f.parse(raw[:-1],(2,2,2,2,6),time.monotonic()+5)
        for kind in ('class','point','pose','cell','missing','extra'):
            q=copy.deepcopy(v)
            if kind=='class':q['classes'][0]['position']=(11,2,30)
            elif kind=='point':q['roads'][0]['points'][0]=(8,2,30)
            elif kind=='pose':q['roads'][0]['matrix']=(1,0,0,0,1,0,0,0,1,11,2,30)
            elif kind=='cell':q['roads'][0]['cell']=2
            elif kind=='missing':q['roads']=[]
            else:q['roads']*=2
            with self.subTest(kind=kind),self.assertRaises(ValueError):f.verify_serialized(q,raw)

    def test_exact_join_and_ambiguous_missing_duplicate(self):
        raw,mat=fixture();roads=f.parse(raw,(2,2,2,2,6),time.monotonic()+5)['roads']
        cat=[{'name':'x/bridge.p3d','index':0}];models=np.array([0]);matrices=np.array([mat],dtype='<f4');ids=np.array([123])
        self.assertEqual(f.bind(roads,cat,models,matrices,ids),[{'pose_row':0,'model_index':0,'object_id':123}])
        with self.assertRaisesRegex(ValueError,'POSE_AMBIGUOUS'):f.bind(roads,cat,np.array([0,0]),np.repeat(matrices,2,axis=0),np.array([123,124]))
        changed=matrices.copy();changed[0,9]+=1
        with self.assertRaisesRegex(ValueError,'POSE_AMBIGUOUS'):f.bind(roads,cat,models,changed,ids)
        with self.assertRaisesRegex(ValueError,'ROAD_DUPLICATE'):f.bind(roads*2,cat,models,matrices,ids)

    def test_independent_decimal_frames(self):
        v=np.array([[1.25,-2,7],[-8,3.5,-4],[1e-30,2e-20,-3e-15]],dtype='<f4').astype(float)
        center=np.array([1.1,-2.2,3.3],dtype='<f4').astype(float)
        matrix=np.array([.6,0,-.8,0,1.25,0,.8,0,.6,500.1,3.4,900.7],dtype='<f4').astype(float)
        got=f.world_points(v,center,matrix);f.verify_points(got,v,center,matrix)
        for changed in (got[[1,0,2,3]],got[[2,1,0,3]],got+1e-6,-got):
            with self.assertRaisesRegex(ValueError,'WORLD_COORDINATE'):f.verify_points(changed,v,center,matrix)
        with self.assertRaisesRegex(ValueError,'NOT_LITERAL_FLOAT32'):f.world_points(v,[.1,0,0],matrix)

    def test_consumer_uniqueness(self):
        _,mat=fixture();poses={'model':np.array([0,0]),'matrix':np.array([mat,mat],dtype='<f4')}
        with self.assertRaisesRegex(ValueError,'POSE_AMBIGUOUS'):main.unique_pose_keys(poses,{0,1})
        poses['matrix'][1,9]+=1;main.unique_pose_keys(poses,{0,1})

    def test_complete_faces_and_vertices(self):
        _,mat=fixture();v=np.array([[0,0,0],[2,0,0],[2,0,3],[0,0,3]],float)
        source={'vertices':v,'faces':np.array([[0,1,2,3]]),'n':np.array([4]),'sections':np.array([0])}
        got={**source,'vertices':f.world_points(v,[0,0,0],mat)};main.verify_mesh(got,source,[0,0,0],mat)
        q=copy.deepcopy(got);q['faces']=np.empty((0,4),int)
        with self.assertRaisesRegex(ValueError,'MESH_CHANGED'):main.verify_mesh(q,source,[0,0,0],mat)
        q=copy.deepcopy(got);q['vertices']=q['vertices'][:,:3]
        with self.assertRaisesRegex(ValueError,'WORLD_SCHEMA'):main.verify_mesh(q,source,[0,0,0],mat)

if __name__=='__main__':unittest.main()
