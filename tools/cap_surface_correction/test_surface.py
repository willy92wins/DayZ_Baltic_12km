from pathlib import Path
import copy,sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import *
from geometry import *
from consume import compare_arrays

class Tests(unittest.TestCase):
    def test_literal_triangle_overlap(self):
        a=[(F(0),F(0)),(F(4),F(0)),(F(0),F(4))];b=[(F(1),F(1)),(F(5),F(1)),(F(1),F(5))]
        self.assertEqual(area(clipping(a,b)),2);self.assertEqual(area(intersections(a,b)),2)
    def test_edges_touch_only(self):
        a=[(F(0),F(0)),(F(1),F(0)),(F(0),F(1))];b=[(F(1),F(0)),(F(2),F(0)),(F(1),F(1))]
        self.assertEqual(area(intersections(a,b)),0);self.assertEqual(area(clipping(a,b)),0)
    def test_reversed_orientation(self):
        a=[(F(0),F(0)),(F(4),F(0)),(F(0),F(4))]
        self.assertEqual(area(intersections(a,list(reversed(a)))),8);self.assertEqual(area(clipping(a,list(reversed(a)))),8)
    def test_diagonal_saddle_not_vertices_only(self):
        h=np.array([[0.,6.],[0.,0.]]);tri=np.array([[0.,-.01,12282.],[6.,5.99,12282.],[0.,-.01,12276.]])
        a=face_measure(tri,h);b=face_measure(tri,h,True);self.assertEqual(a,b);self.assertGreater(a[0],2)
    def test_grid_valley_between_vertices(self):
        h=np.array([[4.,0.,4.],[4.,0.,4.],[4.,0.,4.]])
        tri=np.array([[1.,3.,12281.],[11.,3.,12281.],[1.,3.,12277.]])
        for v in tri:self.assertGreater(4-abs(v[0]- (0 if v[0]<6 else 12))*4/6,3)
        self.assertEqual(face_measure(tri,h)[0],3);self.assertEqual(face_measure(tri,h,True)[0],3)
    def test_flat_literal_margin(self):
        tri=np.array([[1.,2.,12281.],[5.,2.,12281.],[1.,2.,12277.]])
        self.assertEqual(face_measure(tri,np.ones((2,2)))[0],1);self.assertEqual(face_measure(tri,np.ones((2,2)),True)[0],1)
    def test_bad_range(self):
        with self.assertRaisesRegex(ValueError,'CELL_RANGE'):face_measure(np.array([[-1.,2.,12281.],[2.,2.,12281.],[1.,2.,12277.]]),np.zeros((2,2)))
    def test_degenerate(self):
        with self.assertRaisesRegex(ValueError,'DEGENERATE'):face_measure(np.ones((3,3)),np.zeros((2,2)))
    def data(self):
        bed=np.array([[[1.,2.,3.],[4.,2.,3.],[1.,2.,4.]]]);return {'bed':bed,'road_bed':bed.copy(),'source_grid':bed.copy(),'water':bed.copy(),'ids':np.array([4])}
    def test_protected_arrays(self):
        a=self.data();m={(1.,2.,3.):16};b=moved_arrays(a,m);compare_arrays(a,b,m);b['water'][0,0,1]-=1
        with self.assertRaisesRegex(ValueError,'PROTECTED_ARRAY'):compare_arrays(a,b,m)
    def test_only_visual_patch_rejected(self):
        a=self.data();m={(1.,2.,3.):16};b=moved_arrays(a,m);b['road_bed']=a['road_bed'].copy()
        with self.assertRaisesRegex(ValueError,'ARRAY_DELTA'):compare_arrays(a,b,m)
    def test_remote_change_rejected(self):
        a=self.data();m={(1.,2.,3.):16};b=moved_arrays(a,m);b['bed'][0,1,0]+=1
        with self.assertRaisesRegex(ValueError,'ARRAY_DELTA'):compare_arrays(a,b,m)
    def test_shared_vertex_demand_max(self):
        h=np.zeros((2,2));faces=np.array([[[1.,1.,12281.],[5.,1.,12281.],[1.,1.,12277.]],[[5.,1.,12281.],[5.,2.,12277.],[1.,1.,12277.]]]);cap={'id':1,'category':'CAP_START','rows':[0,1],'face_ids':[0,1],'faces':faces}
        moves,record=recipe([cap],h);self.assertEqual(moves[(5.,1.,12281.)],math.ceil(2.03*512));self.assertEqual((moves,record),recipe([cap],h,True))
    def test_missing_array_rejected(self):
        a=self.data();b=copy.deepcopy(a);del b['water']
        with self.assertRaisesRegex(ValueError,'ARRAY_KEYS'):compare_arrays(a,b,{})
    def test_quantization_rounds_down_far_enough(self):
        tri=np.array([[1.,.0001,12281.],[5.,.0001,12281.],[1.,.0001,12277.]])
        cap={'id':1,'category':'CAP_START','rows':[0],'face_ids':[0],'faces':[tri]};m,r=recipe([cap],np.zeros((2,2)));self.assertEqual(set(m.values()),{16});self.assertLess(tri[0,1]-16/512,-.03)
if __name__=='__main__':unittest.main()
