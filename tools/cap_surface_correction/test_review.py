from pathlib import Path
import sys,unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
import geometry
from review_guards import seam_guard,cap_coverage

class ReviewTests(unittest.TestCase):
 def mesh(self,z=0.):return np.array([[[0,0,0],[2,0,0],[0,0,2]],[[1,0,z],[1,0,-1],[2,0,-1]]],float)
 def test_inverse_t(self):
  with self.assertRaisesRegex(ValueError,'SEAM_GAP_INCREASE'):seam_guard(self.mesh(),{(0.,0.,0.):32,(2.,0.,0.):32})
 def test_rounded_t(self):
  with self.assertRaisesRegex(ValueError,'SEAM_GAP_INCREASE'):seam_guard(self.mesh(.00005),{(0.,0.,0.):32,(2.,0.,0.):32})
 def test_forward_t(self):
  with self.assertRaisesRegex(ValueError,'SEAM_GAP_INCREASE'):seam_guard(self.mesh(),{(1.,0.,0.):32})
 def test_shared_uniform_drop(self):
  m=self.mesh();self.assertGreater(len(seam_guard(m,{tuple(p):32 for p in m.reshape(-1,3)})['contacts']),0)
 def test_omitted_terrain_triangle(self):
  original=geometry.triangles
  with patch.object(geometry,'triangles',lambda h,r,c:original(h,r,c)[:2]):
   with self.assertRaisesRegex(ValueError,'FULL_AREA_COVERAGE'):geometry.face_measure([[1,0,12281],[2,0,12281],[1,0,12280]],np.zeros((2,2)),True)
 def test_full_face_census(self):cap_coverage([{'id':1,'face_ids':[2,3],'rows':[4,5]}],[{'id':1,'faces':[{'face':2,'row':4},{'face':3,'row':5}]}])
 def test_omitted_cap_face(self):
  with self.assertRaisesRegex(ValueError,'CAP_FACE_CENSUS'):cap_coverage([{'id':1,'face_ids':[2,3],'rows':[4,5]}],[{'id':1,'faces':[{'face':2,'row':4}]}])
if __name__=='__main__':unittest.main()
