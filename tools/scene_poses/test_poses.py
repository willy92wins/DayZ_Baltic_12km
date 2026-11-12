from pathlib import Path
import hashlib,struct,sys,tempfile,unittest
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import build,consume

def fixture():
    matrices=[[1,0,0,0,1,0,0,0,1,20,30,40],[0,0,-1,0,1,0,1,0,0,50,60,70]]
    raw=b''.join(struct.pack('<II12fII',i,m,*v,s,0) for i,m,v,s in zip([7,11],[0,1],matrices,[1,4]))
    catalog=[{'index':0,'name':'a/one.p3d','instances':1},{'index':1,'name':'b/two.p3d','instances':1}]
    model_blob=b'\x02\0\0\0a\\one.p3d\0b\\two.p3d\0'
    rows=build.extract_table(raw,0,128,2);arrays={k:rows[k].copy() for k in rows.dtype.names}
    return raw,catalog,model_blob,arrays

class PoseTests(unittest.TestCase):
    def test_literal_complete_roundtrip(self):
        raw,cat,names,a=fixture();self.assertEqual(len(raw),128)
        self.assertEqual(a['ids'].tolist(),[7,11]);self.assertEqual(a['matrix'][:,9:].tolist(),[[20,30,40],[50,60,70]])
        self.assertEqual(a['shape'].tolist(),[1,4])
        build.check_catalog(build.extract_table(raw,0,128,2),cat,names)
        self.assertEqual(consume.verify_content(a,cat,names,hashlib.sha256(raw).hexdigest()),hashlib.sha256(raw).hexdigest())

    def test_lost_duplicate_id_model_matrix_tail_and_nan(self):
        raw,cat,names,original=fixture();expected=hashlib.sha256(raw).hexdigest()
        for key,value,why in [('ids',7,'IDS_UNIQUE'),('ids',10,'REGION_ROUNDTRIP'),('model',0,'MODEL_COUNTS'),
          ('model',2,'MODEL_RANGE'),('shape',3,'REGION_ROUNDTRIP'),('reserved',1,'RESERVED')]:
            with self.subTest(key=key,value=value):
                a={k:v.copy() for k,v in original.items()};a[key][1]=value
                with self.assertRaisesRegex(ValueError,why):consume.verify_content(a,cat,names,expected)
        for value,why in [(71,'REGION_ROUNDTRIP'),(float('nan'),'MATRIX_FINITE')]:
            a={k:v.copy() for k,v in original.items()};a['matrix'][1,11]=value
            with self.assertRaisesRegex(ValueError,why):consume.verify_content(a,cat,names,expected)
        a={k:v[:1].copy() for k,v in original.items()}
        with self.assertRaisesRegex(ValueError,'MODEL_COUNTS'):consume.verify_content(a,cat,names,expected)

    def test_catalog_name_count_index_and_region_bounds(self):
        raw,cat,names,a=fixture();rows=build.extract_table(raw,0,128,2)
        for key,value,why in [('name','wrong.p3d','MODEL_TABLE_NAMES'),('instances',2,'MODEL_COUNTS'),('index',1,'CATALOG_INDEX')]:
            bad=[dict(c) for c in cat];bad[0][key]=value
            with self.assertRaisesRegex(ValueError,why):build.check_catalog(rows,bad,names)
        with self.assertRaisesRegex(ValueError,'TABLE_RANGE'):build.extract_table(raw,1,129,2)
        with self.assertRaisesRegex(ValueError,'TABLE_RANGE'):build.extract_table(raw,0,127,2)

    def test_reference_ids_models_matrix(self):
        raw,cat,names,a=fixture();ref={'ids':a['ids'][::-1].copy(),'model_index':a['model'][::-1].copy(),'matrix':a['matrix'][::-1].copy()}
        self.assertEqual(consume.verify_reference(a,ref),2)
        ref['matrix'][0,10]+=.1
        with self.assertRaisesRegex(ValueError,'REFERENCE_MATRICES'):consume.verify_reference(a,ref)
        ref['ids'][0]=99
        with self.assertRaisesRegex(ValueError,'REFERENCE_MISSING'):consume.verify_reference(a,ref)

    def test_disk_roundtrip_pin_and_shape(self):
        raw,cat,names,a=fixture()
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);manifest={'count':2,'outputs':{}}
            for key,arr in a.items():
                np.save(p/(key+'.npy'),arr,allow_pickle=False);q=p/(key+'.npy');manifest['outputs'][key+'.npy']={'bytes':q.stat().st_size,'sha256':build.sha(q)}
            b=consume.load_arrays(p,manifest);consume.verify_content(b,cat,names,hashlib.sha256(raw).hexdigest());del b
            manifest['outputs']['ids.npy']['sha256']='0'*64
            with self.assertRaisesRegex(ValueError,'ARRAY_PIN'):consume.load_arrays(p,manifest)
            q=p/'source';q.write_bytes(b'abcd')
            with self.assertRaisesRegex(ValueError,'INPUT_PIN'):build.read_pin(q,4,hashlib.sha256(b'abce').hexdigest())

if __name__=='__main__':unittest.main()
