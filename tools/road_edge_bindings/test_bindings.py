from pathlib import Path
import copy, hashlib, importlib.util, io, json, tempfile, unittest, zipfile
import numpy as np

def load(name):
    spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name(name+'.py'))
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module

bind=load('bind');consume=load('consume')

def fixture():
    xy=np.array([[i,0] for i in range(8)],dtype=float)
    edges=np.array([[4,3,1],[0,1,1],[2,1,1],[5,6,1],[7,6,1],[2,3,1],[4,5,1]],dtype=float)
    chains=[[0,1],[7,6,5,4,3,2,1]]
    saved=[{'pointer':'/test','chain_index':1,'edge_ordinal_in_chain':2,
            'flattened_road_row_index':3,'global_edge_index':'UNKNOWN','nodes':[5,4],
            'station_m':2.,'length_m':1.,'previous_nodes':[6,5],'next_nodes':[4,3],
            'instance_ids':[],'model_indices':[]}]
    return xy,edges,chains,saved

class Tests(unittest.TestCase):
    def test_permuted_and_reversed_global_ids(self):
        xy,e,c,s=fixture();doc=bind.produce(xy,e,c,s)
        row=doc['rows'][0]
        self.assertEqual(row['global_edge_index'],6)
        self.assertEqual(row['global_nodes'],[4,5])
        self.assertEqual(row['nodes'],[5,4])
        self.assertEqual([x['global_edge_index'] for x in row['neighbors']],[3,0])
        self.assertEqual(consume.validate(xy,e,c,s,doc)['status'],'EXACT_EDGE_BINDINGS_VERIFIED')

    def test_bad_graph(self):
        for kind in ('duplicate','missing','node','nan','length','chain'):
            with self.subTest(kind=kind):
                xy,e,c,s=fixture()
                if kind=='duplicate':e[1]=e[0]
                if kind=='missing':e=e[:-1]
                if kind=='node':e[0,0]=.5
                if kind=='nan':xy[0,0]=float('nan')
                if kind=='length':e[0,2]=2
                if kind=='chain':c[1][-1]=0
                with self.assertRaises(ValueError):bind.produce(xy,e,c,s)

    def test_changed_saved_selectors(self):
        for key,value in [('nodes',[4,5]),('previous_nodes',[7,6]),('next_nodes',[3,2]),
                          ('flattened_road_row_index',6),('station_m',1.),('length_m',2.),
                          ('global_edge_index',6),('edge_ordinal_in_chain',0)]:
            with self.subTest(key=key):
                xy,e,c,s=fixture();s[0][key]=value
                with self.assertRaises(ValueError):bind.produce(xy,e,c,s)
        xy,e,c,s=fixture();s.append(copy.deepcopy(s[0]))
        with self.assertRaises(ValueError):bind.produce(xy,e,c,s)

    def test_consumer_mutants(self):
        xy,e,c,s=fixture();good=bind.produce(xy,e,c,s)
        for kind in ('index','bool','global_nodes','xy','length','station','neighbor','neighbor_length',
                     'missing','extra','duplicated','selector','limits'):
            with self.subTest(kind=kind):
                d=copy.deepcopy(good);r=d['rows'][0]
                if kind=='index':r['global_edge_index']=3
                if kind=='bool':r['global_edge_index']=True
                if kind=='global_nodes':r['global_nodes'].reverse()
                if kind=='xy':r['xy'][0][0]+=1
                if kind=='length':r['length_m']=float('nan')
                if kind=='station':r['station_m']=3
                if kind=='neighbor':r['neighbors'][0]['global_edge_index']=4
                if kind=='neighbor_length':r['neighbors'][0]['length_m']=2
                if kind=='missing':d['rows']=[]
                if kind in ('extra','duplicated'):d['rows'].append(copy.deepcopy(r))
                if kind=='selector':r['edge_ordinal_in_chain']=3
                if kind=='limits':d['limits']=[]
                with self.assertRaises(ValueError):consume.validate(xy,e,c,s,d)

    def test_reader_pin_and_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'data';p.write_bytes(b'abc');sha=hashlib.sha256(b'abc').hexdigest()
            self.assertEqual(bind.read_exact(p,3,sha),b'abc')
            for size,digest in [(2,sha),(3,'0'*64),(33*1024*1024,sha)]:
                with self.assertRaises(ValueError):bind.read_exact(p,size,digest)

    def test_archive_member_cap(self):
        raw=io.BytesIO()
        with zipfile.ZipFile(raw,'w') as z:z.writestr('xy.npy',b'not numpy')
        with self.assertRaises(ValueError):bind.arrays(raw.getvalue())

if __name__=='__main__':unittest.main()
