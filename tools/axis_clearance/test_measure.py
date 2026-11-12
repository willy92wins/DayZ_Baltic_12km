from pathlib import Path
import copy,hashlib,importlib.util,tempfile,unittest
from unittest.mock import patch
import numpy as np
spec=importlib.util.spec_from_file_location('measure',Path(__file__).with_name('measure.py'))
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def fixture():
    bed=np.array([[[3,4,3],[15,10,3],[3,4,15]]],dtype=float)
    return bed,['CAP_START'],np.full((5,5),3.),[{'id':91,'xy':[[0.,6.],[18.,6.]],'nodes':[0,1]}]

class Tests(unittest.TestCase):
    def test_literal_plane_and_grid(self):
        b,c,h,e=fixture();d=m.produce(b,c,h,e);r=m.consume(b,c,h,e,d)
        self.assertEqual(r['category_difference_m'],{'CAP_START':[1.,5.5]})
        self.assertEqual(r['axis_parameter_coverage'],{'91':[[1/6,2/3]]})
        self.assertEqual(len(d['records']),2)
        h[:]=10;r=m.consume(b,c,h,e,m.produce(b,c,h,e))
        self.assertEqual(r['category_difference_m'],{'CAP_START':[-6.,-1.5]})

    def test_nonplanar_terrain_diagonal(self):
        h=np.zeros((2,2));h[1,1]=6
        for p,expected in [([1.,5.],1.),([5.,1.],5.),([1.,1.],1.),([5.,5.],1.)]:
            value,cell=m.terrain_float(h,np.array(p),np.array(p));self.assertAlmostEqual(value,expected)
            rat,rcell=m.rational_terrain(h,tuple(m.ff(v) for v in p),tuple(m.ff(v) for v in p))
            self.assertEqual(float(rat),expected);self.assertEqual(cell,rcell)

    def test_diagonal_partition_against_literal_profile(self):
        h=np.zeros((3,3));h[1,1]=6;h[2,2]=12
        b=np.array([[[0,20,0],[24,20,0],[0,20,24]]],float)
        e=[{'id':1,'xy':[[1.,2.],[11.,3.]],'nodes':[0,1]}];cats=['BODY']
        r=m.consume(b,cats,h,e,m.produce(b,cats,h,e))
        # Hand-derived H(t): 0; 11t-3; 21t-8; 19-12t.
        # Breakpoints 3/11, 1/2, 9/11; H max101/11, B=20.
        self.assertAlmostEqual(r['category_difference_m']['BODY'][0],119/11)
        self.assertEqual(r['category_difference_m']['BODY'][1],20.)
        def missing_diagonal(a,z,lo,hi):
            cuts={lo,hi}
            for x,y in zip(a,z):
                if x==y:continue
                for k in range(m.math.ceil(min(x,y)/6),m.math.floor(max(x,y)/6)+1):
                    t=(k*6-x)/(y-x)
                    if lo<t<hi:cuts.add(t)
            v=sorted(cuts);return list(zip(v,v[1:])) if lo!=hi else [(lo,hi)]
        with patch.object(m,'float_cuts',missing_diagonal),patch.object(m,'rational_parts',lambda a,z,hit:missing_diagonal(a,z,*hit)):
            wrong=m.produce(b,cats,h,e)
            with self.assertRaisesRegex(ValueError,'^TERRAIN_TRIANGLE_SPAN$'):m.consume(b,cats,h,e,wrong)

    def test_subulp_geos_partition_fails_closed(self):
        h=np.zeros((3,3));h[1,1]=6;h[2,2]=12
        b=np.array([[[0,20,0],[12,20,0],[0,20,12]],[[12,20,0],[12,20,12],[0,20,12]]],float)
        e=[{'id':1,'xy':[[1.,2.],[11.,3.]],'nodes':[0,1]}]
        # GEOS endpoint is one ULP past a grid cut. Conservatively reject
        # the extra sliver; do not merge/drop records to obtain PASS.
        with self.assertRaisesRegex(ValueError,'^RECORD_COUNT$'):
            m.consume(b,['BODY']*2,h,e,m.produce(b,['BODY']*2,h,e))

    def test_inverted_outside_point_and_collinear(self):
        b,c,h,e=fixture();b=b[:,::-1,:];m.consume(b,c,h,e,m.produce(b,c,h,e))
        e[0]['xy']=[[0.,18.],[18.,18.]];self.assertEqual(m.produce(b,c,h,e)['records'],[])
        e[0]['xy']=[[0.,0.],[3.,3.]];r=m.consume(b,c,h,e,m.produce(b,c,h,e))
        self.assertEqual(r['axis_parameter_coverage'],{'91':[[1.,1.]]})
        e[0]['xy']=[[0.,3.],[18.,3.]];r=m.consume(b,c,h,e,m.produce(b,c,h,e))
        self.assertEqual(r['axis_parameter_coverage'],{'91':[[1/6,5/6]]})

    def test_invalid_source(self):
        for mode in ('triangle','nan','axis','id','category'):
            with self.subTest(mode=mode):
                b,c,h,e=fixture()
                if mode=='triangle':b[0,2]=b[0,1]
                if mode=='nan':h[0,0]=float('nan')
                if mode=='axis':e[0]['xy'][1]=e[0]['xy'][0]
                if mode=='id':e.append(copy.deepcopy(e[0]))
                if mode=='category':c[0]='invented'
                with self.assertRaises(ValueError):m.produce(b,c,h,e)

    def test_consumer_mutants(self):
        b,c,h,e=fixture();good=m.produce(b,c,h,e)
        for mode in ('missing','duplicate','extra','height','terrain','difference','interval','edge','face','part','category','nan','bool','cell'):
            with self.subTest(mode=mode):
                d=copy.deepcopy(good);row=d['records'][0]
                if mode=='missing':d['records'].pop()
                if mode in ('extra','duplicate'):d['records'].append(copy.deepcopy(row))
                if mode=='height':row['bed'][0]+=.001
                if mode=='terrain':row['terrain'][0]+=.001
                if mode=='difference':row['difference'][0]+=.001
                if mode=='interval':row['interval'][0]+=.001
                if mode in ('edge','face','part'):row[mode]+=1
                if mode=='category':row['category']='BODY'
                if mode=='nan':row['difference'][0]=float('nan')
                if mode=='bool':row['difference'][0]=True
                if mode=='cell':row['cell'][2]=1-row['cell'][2]
                with self.assertRaises(ValueError):m.consume(b,c,h,e,d)

    def test_source_pin(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'x';p.write_bytes(b'original');digest=hashlib.sha256(p.read_bytes()).hexdigest()
            self.assertEqual(m.read_pin(p,8,digest),b'original');p.write_bytes(b'changed!')
            with self.assertRaisesRegex(ValueError,'PIN'):m.read_pin(p,8,digest)

if __name__=='__main__':unittest.main()
