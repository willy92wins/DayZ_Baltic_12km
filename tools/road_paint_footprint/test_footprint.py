from pathlib import Path
import copy,sys,tempfile,unittest
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from core import Inputs,IDS
from paint import Recipe,Images,ambiguous,sample_height,mask_uncertain,covering_tiles
from geometry import F,area,metrics,produce,consume,plane,terrain_triangle,field_triangle

def fixture():
    old=np.array([[[6.,-.1,12276.],[18.,-.1,12276.],[6.,-.1,12264.]]])
    cap={'id':19394363,'category':'CAP_START','before':old,'after':old.copy(),'face_ids':np.array([17])}
    h=np.zeros((8,8));h[2,2]=-1;field=np.full((7,7,4),np.nan)
    paint={'pixels':[[x,z,1] for z in range(12264,12277) for x in range(6,19)]}
    return cap,h,field,paint

class GeometryTests(unittest.TestCase):
    def setUp(self):
        self.cap,self.h,self.field,self.paint=fixture();self.doc=produce(self.cap,self.h,self.field,self.paint)
    def test_complete_area_and_interior_positive(self):
        r=consume(self.cap,self.h,self.field,self.paint,self.doc)
        self.assertEqual(r['face_area_m2'],72.);self.assertGreater(r['by_paint_class']['1']['after'][2],0)
        for x,y,z in self.cap['before'][0]:self.assertLess(y-sample_height(self.h,x,z),0)
    def test_missing_pixel(self):
        self.doc['records'].pop(0)
        with self.assertRaises(ValueError):consume(self.cap,self.h,self.field,self.paint,self.doc)
    def test_wrong_diagonal(self):
        self.doc['records'][0]['key'][-1]^=1
        with self.assertRaises(ValueError):consume(self.cap,self.h,self.field,self.paint,self.doc)
    def test_duplicate_face(self):
        self.doc['records']+=copy.deepcopy(self.doc['records'])
        with self.assertRaises(ValueError):consume(self.cap,self.h,self.field,self.paint,self.doc)
    def test_wrong_cap(self):
        self.doc['id']=19394388
        with self.assertRaises(ValueError):consume(self.cap,self.h,self.field,self.paint,self.doc)
    def test_nan_metric(self):
        self.doc['records'][0]['after'][0]=float('nan')
        with self.assertRaises(ValueError):consume(self.cap,self.h,self.field,self.paint,self.doc)
    def test_paint_class_mutant(self):
        self.doc['records'][0]['class']=0
        with self.assertRaises(ValueError):consume(self.cap,self.h,self.field,self.paint,self.doc)
    def test_water_sea_kink(self):
        p=[(F(0),F(0)),(F(1),F(0)),(F(1),F(1)),(F(0),F(1))]
        v=metrics(p,lambda p:F(1),lambda p:F(0),lambda p:2*p[0],True)
        self.assertEqual(v[3:],[-1,F(1,4),F(1,2)])
    def test_zero_is_not_positive(self):
        p=[(F(0),F(0)),(F(1),F(0)),(F(0),F(1))]
        v=metrics(p,lambda p:F(3,4),lambda p:F(3,4),None,True)
        self.assertEqual(v,[0,0,0,0,0,0])
    def test_north_shift_rejected(self):
        cap=copy.deepcopy(self.cap);cap['before'][:,:,2]-=6;cap['after'][:,:,2]-=6
        with self.assertRaises(ValueError):consume(cap,self.h,self.field,self.paint,self.doc)
    def test_asymmetric_terrain_diagonal(self):
        h=np.array([[1.,3.],[7.,13.]])
        for half,u,v,want in ((0,.8,.3,5.6),(1,.2,.7,6.4)):
            p=(u*6,12282-v*6)
            self.assertAlmostEqual(plane(terrain_triangle(h,0,0,half),True)(tuple(F.from_float(x) for x in p)),want)
            self.assertAlmostEqual(sample_height(h,*p),want)
            field=np.array([[[1.,3.,7.,13.]]])
            self.assertAlmostEqual(plane(field_triangle(field,0,0,half),True)(tuple(F.from_float(x) for x in p)),want)
    def test_negative_grid_rejected(self):
        cap=copy.deepcopy(self.cap);cap['before'][:,:,0]-=12;cap['after'][:,:,0]-=12
        with self.assertRaises(ValueError):produce(cap,self.h,self.field,self.paint)

class PaintTests(unittest.TestCase):
    def data(self):
        h=np.full((8,8),2.,dtype='float32')
        return dict(h0=h.copy(),h1=h.copy(),p0=np.full((7,7),np.nan),p1=np.full((7,7),np.nan),marks=np.zeros((8,8),bool),explicit=np.zeros((7,7),bool),clear=np.zeros((32,32),bool),xy=np.array([[6.,12270.],[30.,12270.]]),chains=[[0,1]])
    def test_lateral_pixel_not_on_axis(self):
        d=self.data()
        for independent in (False,True):self.assertEqual(Recipe(d,independent).labels(12.5,12272.5),(True,True))
    def test_lowered_removes_paint(self):
        d=self.data();d['h1'][1:4,1:4]=1.
        for independent in (False,True):self.assertEqual(Recipe(d,independent).labels(12.5,12270.5),(True,False))
    def test_water_overwrites_paint(self):
        d=self.data();d['p1'][:]=3.
        for independent in (False,True):self.assertEqual(Recipe(d,independent).labels(12.5,12270.5),(True,False))
    def test_historical_terrain_matters_current_is_ignored(self):
        d=self.data();d['h']=np.full((8,8),-100.);self.assertEqual(Recipe(d).labels(12.5,12270.5),(True,True))
        d=self.data();a=Recipe(d).labels(12.5,12270.5);d['h0'][:]=-1;d['h1'][:]=-1
        self.assertNotEqual(a,Recipe(d).labels(12.5,12270.5))
    def test_mask_detects_shift_without_approximate_color(self):
        d=self.data();d['xy'][:,1]+=6;shifted=Recipe(d);base,new=shifted.labels(12.5,12276.5)
        green=(0,255,0,255);black=(0,0,0,255)
        self.assertEqual((base,new),(True,True))
        self.assertEqual(mask_uncertain(base,new,False,False,[(green,green,green)],set()),(True,1))
        self.assertEqual(mask_uncertain(False,False,False,False,[(black,black,black)],set()),(True,0))
    def test_tile_north_origin_and_all_overlap(self):
        self.assertEqual(covering_tiles(8240,8930),[(21,8)])
        self.assertEqual(covering_tiles(5120,5820),[(13,16),(13,17)])
        self.assertEqual(covering_tiles(5120,5830),[(13,16)])
    def test_ambiguous_equal_image_and_mixed_layers(self):
        self.assertEqual(ambiguous(True,False,True,True,True,False),2)
        self.assertEqual(ambiguous(True,False,True,False,False,False),2)
        self.assertEqual(ambiguous(True,False,True,True,False,False),0)
        self.assertEqual(ambiguous(True,False,False,False,False,False),1)
    def test_patch_zone_dilation(self):
        d=self.data();d['explicit'][1,2]=True;d['clear'][17,14]=True
        a,b=Recipe(d),Recipe(d,True)
        for x in range(7,22):
            for z in range(12264,12277):self.assertEqual(a.zones(x,z),b.zones(x,z))
    def test_patch_image_mismatch(self):
        im=Images.__new__(Images);v=np.zeros((512,512,4),dtype='uint8');new=v+5
        im.items={((21,8),p):(v,new,v.copy()) for p in ('s','m')}
        self.assertEqual(im.pixel(8240,8930,(False,False))[:3],(False,False,False))
        with self.assertRaises(ValueError):im.pixel(8240,8930,(True,False))
    def test_hash_mutant(self):
        o=Inputs.__new__(Inputs);o.pins={}
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'input';p.write_bytes(b'changed')
            with self.assertRaises(ValueError):o.seal(p,'0'*64)

if __name__=='__main__':unittest.main()
