from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
from geometry import locate
from consume import inverse_cells,validate_layer

def fixture(layer=0):
    plane=np.array([[2.]])
    field=np.array([[[2.1,2.2,2.3,2.4]]])
    source=np.zeros((2,4,3),float)
    source[0,:3]=[[0,2.1,6],[6,2.2,6],[6,2.4,0]]
    source[1,:3]=[[0,2.1,6],[0,2.3,0],[6,2.4,0]]
    if layer==1:source[:,:3,1]=2
    records=np.zeros(2,dtype=DT);records['source']=[0,1];records['key']=[0,1];records['corners']=[[0,1,3],[0,2,3]]
    args=[source,np.zeros((1,3)),np.zeros((1,3)),plane,field,layer,'raw',np.array([[0,0],[0,1]],dtype='<u4')]
    return records,args

class PondTests(unittest.TestCase):
    def test_both_layers(self):
        for layer in (0,1):
            r,args=fixture(layer);self.assertTrue(validate_layer(r,*args)['pass'])
    def test_two_halves_and_permuted_order(self):
        r,args=fixture();p=args[0][:,:3][:,[2,0,1]]
        valid,keys,corners,_=locate(p,1,6);self.assertTrue(valid.all());np.testing.assert_array_equal(keys,[0,1]);np.testing.assert_array_equal(corners,[[3,0,1],[3,0,2]])
        vi,ki,ci=inverse_cells(p,1);np.testing.assert_array_equal((vi,ki),(valid,keys));np.testing.assert_array_equal(ci,corners)
    def test_grid_and_triangle_negatives(self):
        _,args=fixture();base=args[0][:,:3]
        for change in ('offgrid','wrong_half','outside','nan','huge'):
            p=base.copy()
            if change=='offgrid':p[0,0,0]+=.002
            elif change=='wrong_half':p[0,2]=[0,2.3,0]
            elif change=='outside':p[:,:,0]+=6
            elif change=='nan':p[0,0,0]=float('nan')
            else:p[0,0,0]=1e30
            with self.subTest(change=change):
                if change in ('nan','huge'):
                    with self.assertRaises(ValueError):locate(p,1,6)
                else:self.assertFalse(locate(p,1,6)[0].all());self.assertFalse(inverse_cells(p,1)[0].all())
    def test_lost_or_replaced_occurrence(self):
        for change in ('lost','duplicate','substitute'):
            r,args=fixture()
            if change=='lost':r=r[:1]
            elif change=='duplicate':r[1]=r[0]
            else:r['pose'][1]=1
            with self.subTest(change=change),self.assertRaises(ValueError):validate_layer(r,*args)
    def test_cell_and_corner_tampering(self):
        for field in ('key','corners'):
            r,args=fixture();r[field][1]=r[field][0]
            with self.subTest(field=field),self.assertRaisesRegex(ValueError,'CELL_BINDING'):validate_layer(r,*args)
    def test_center_shift(self):
        r,args=fixture();args[2][0]=[6,0,0];args[6]='center'
        with self.assertRaisesRegex(ValueError,'CELL_BINDING'):validate_layer(r,*args)
    def test_water_channels_are_distinct(self):
        r,args=fixture();args[5]=1;self.assertFalse(validate_layer(r,*args)['pass'])
        r,args=fixture(1);args[5]=0;self.assertFalse(validate_layer(r,*args)['pass'])
    def test_height_tolerance(self):
        r,args=fixture();args[0][:,:3,1]+=.0009;self.assertTrue(validate_layer(r,*args)['pass'])
        args[0][:,:3,1]+=.0002;self.assertFalse(validate_layer(r,*args)['pass'])

if __name__=='__main__':unittest.main()
