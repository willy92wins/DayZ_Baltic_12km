from pathlib import Path
import collections,copy,os,sys,tempfile,unittest
from types import SimpleNamespace
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import IDS,backup_ok,pin,verify_pose
from consume import verify_arrays,geometry_key,npz_faces,compare_faces,check_box,unchanged_rows,check_targets,check_metadata,check_lods,prototype_frames

def fixture():
    tri=np.array([[[0.,0.,0.],[1.,0.,0.],[0.,0.,1.],[np.nan]*3]])
    old={'bed':tri,'road_bed':tri.copy(),'source_grid':tri[:,:3].copy(),'source_triangles':np.array([[0,1,2]]),
         'source_category':np.array(['CAP_START']),'bed_source_ids':np.array([[0,0]]),'bed_n':np.array([3],dtype='u1'),
         'water':np.array([[[0.,2.,0.],[1.,2.,0.],[0.,2.,1.],[np.nan]*3]])}
    new=copy.deepcopy(old)
    for k in ('bed','road_bed','source_grid'):new[k][0,0,1]=-.25
    return old,new,{(0.,0.,0.):(0.,-.25,0.)}

class SceneTests(unittest.TestCase):
    def test_positive_geometry_delta(self):
        a,b,m=fixture();self.assertEqual(verify_arrays(a,b,m),set(m))
    def test_stale_y_and_double_translation(self):
        a,b,m=fixture()
        with self.assertRaisesRegex(ValueError,'POINT_DELTA'):verify_arrays(a,a,m)
        b['bed'][:,:,:]+=np.array([10,20,30])
        with self.assertRaisesRegex(ValueError,'XZ_CHANGED'):verify_arrays(a,b,m)
    def test_water_category_and_id_protected(self):
        for key in ('water','source_category','bed_source_ids'):
            with self.subTest(key=key):
                a,b,m=fixture();b[key].flat[0]='BODY' if key=='source_category' else 9
                with self.assertRaisesRegex(ValueError,'PROTECTED_ARRAY'):verify_arrays(a,b,m)
    def test_stale_source_grid(self):
        a,b,m=fixture();b['source_grid']=a['source_grid'].copy()
        with self.assertRaisesRegex(ValueError,'POINT_DELTA:source_grid'):verify_arrays(a,b,m)
    def test_grid_topology_binding(self):
        a,b,m=fixture();a['source_triangles']=b['source_triangles']=np.array([[0,1,1]])
        with self.assertRaisesRegex(ValueError,'GRID_FACES'):verify_arrays(a,b,m)
    def test_all_faces_material_labelled(self):
        a,b,m=fixture();part={'keys':['bed'],'sections':[{'texture':'bed.paa','material':'gravel.rvmat'}]}
        got,points=npz_faces(b,part)
        literal=collections.Counter({(((0.,-.25,0.),(0.,0.,1.),(1.,0.,0.)),'bed.paa','gravel.rvmat'):1})
        compare_faces(got,literal);self.assertEqual(len(points),3)
        for mutant in (collections.Counter(),literal+literal,collections.Counter({geometry_key(points,'water.paa','gravel.rvmat'):1})):
            with self.assertRaisesRegex(ValueError,'MLOD_FACE_PARITY'):compare_faces(mutant,literal)
    def test_mlod_height_mutant(self):
        literal=collections.Counter({(((0.,-.25,0.),(0.,0.,1.),(1.,0.,0.)),'bed.paa','gravel.rvmat'):1})
        stale=collections.Counter({(((0.,0.,0.),(0.,0.,1.),(1.,0.,0.)),'bed.paa','gravel.rvmat'):1})
        with self.assertRaisesRegex(ValueError,'MLOD_FACE_PARITY'):compare_faces(stale,literal)
    def test_scalar_box_boundary(self):
        points=[(-.01,-.25,2),(1.5,0,3.01)]
        check_box([[-1,-1,2],[2,0,4]],points)
        with self.assertRaisesRegex(ValueError,'BOX_GEOMETRY'):check_box([[0,-1,2],[2,0,4]],points)
    def test_index_complement(self):
        a=np.zeros((10,2,3),dtype='<i4');b=a.copy();b[2,0,1]=-1
        self.assertEqual(unchanged_rows(a,b,[2]),[2]);b[9,1,0]=1
        with self.assertRaisesRegex(ValueError,'FOREIGN_INDEX_DELTA'):unchanged_rows(a,b,[2])
    def test_target_omission_and_alias(self):
        rows=[{'id':v,'model':i,'row':i} for i,v in enumerate(sorted(IDS))];check_targets(rows)
        with self.assertRaisesRegex(ValueError,'DELTA_DOMAIN'):check_targets(rows[:-1])
        rows[-1]['row']=rows[0]['row']
        with self.assertRaisesRegex(ValueError,'DELTA_DOMAIN'):check_targets(rows)
    def test_metadata_stale_and_foreign_delta(self):
        old=[{'instance_id':1,'sha256':'a','station':[0,1]},{'instance_id':2,'sha256':'b','station':[1,2]}]
        new=copy.deepcopy(old);new[0]['sha256']='c';check_metadata(new,old,{1:'c'})
        with self.assertRaisesRegex(ValueError,'METADATA_DELTA'):check_metadata(old,old,{1:'c'})
        new[1]['station']=[0,0]
        with self.assertRaisesRegex(ValueError,'METADATA_DELTA'):check_metadata(new,old,{1:'c'})
    def test_real_backup_and_alias(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'source';q=Path(tmp)/'backup';p.write_bytes(b'data');q.write_bytes(b'data');expected={str(p):pin(p)}
            rows=[{'source':str(p),**pin(q)}];backup_ok(rows,expected)
            with self.assertRaisesRegex(ValueError,'BACKUP_DOMAIN'):backup_ok([],expected)
            with self.assertRaisesRegex(ValueError,'BACKUP_ALIAS'):backup_ok([{'source':str(p),**pin(p)}],expected)
            h=Path(tmp)/'hardlink';os.link(p,h)
            with self.assertRaisesRegex(ValueError,'BACKUP_ALIAS'):backup_ok([{'source':str(p),**pin(h)}],expected)
    def test_backup_corruption(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'source';q=Path(tmp)/'backup';p.write_bytes(b'data');q.write_bytes(b'data');rows=[{'source':str(p),**pin(q)}];q.write_bytes(b'other')
            with self.assertRaisesRegex(ValueError,'PIN'):backup_ok(rows,{str(p):pin(p)})
    def test_lod_identity_and_nonempty(self):
        parts=[{'kind':'Visual','lod':0},{'kind':'Roadway','lod':1}];lods=[SimpleNamespace(resolution=0.,faces=[1]),SimpleNamespace(resolution=float(np.float32(3e15)),faces=[2])]
        check_lods(parts,lods)
        with self.assertRaisesRegex(ValueError,'LOD_DOMAIN'):check_lods([parts[0],{'kind':'Roadway','lod':0}],lods)
        lods[1].resolution=1.
        with self.assertRaisesRegex(ValueError,'LOD_RESOLUTION'):check_lods(parts,lods)
        lods[1].faces=[]
        with self.assertRaisesRegex(ValueError,'EMPTY_LOD'):check_lods(parts,lods)
    def test_extra_prototype_field(self):
        old={'own':np.zeros((1,2,3)),'bounds':np.zeros((1,2,3)),'extra':np.array([7])};new=copy.deepcopy(old);prototype_frames(old,new);new['extra'][0]=8
        with self.assertRaisesRegex(ValueError,'PROTOTYPE_FRAME:extra'):prototype_frames(old,new)
    def test_pose_origin_and_rotation(self):
        mat=np.r_[np.eye(3).ravel(),[11.,22.,33.]];compiled={'center':[1.,2.,3.],'position':[11.,22.,33.]};verify_pose(mat,[10,20,30],compiled)
        with self.assertRaisesRegex(ValueError,'POSE_ORIGIN_CENTER'):verify_pose(mat,[10,21,30],compiled)
        mat[0]=0.
        with self.assertRaisesRegex(ValueError,'POSE_ROTATION'):verify_pose(mat,[10,20,30],compiled)
    def test_crossed_quad_rejected(self):
        a=[(0,0,0),(1,0,0),(1,0,1),(0,0,1)];b=[a[0],a[2],a[1],a[3]]
        self.assertEqual(geometry_key(a,'',''),geometry_key(list(reversed(a)),'',''))
        self.assertNotEqual(geometry_key(a,'',''),geometry_key(b,'',''))

if __name__=='__main__':unittest.main()
