from pathlib import Path
import hashlib,struct,sys,tempfile,unittest
sys.path.insert(0,str(Path(__file__).resolve().parent))
from world import *

class Tests(unittest.TestCase):
    def files(self):
        self.temp=tempfile.TemporaryDirectory(prefix='baltic-cap-world-');self.addCleanup(self.temp.cleanup);root=Path(self.temp.name);a=root/'old';a.write_bytes(bytes(range(40)));return root,a,root/'new'
    def patch(self):return [{'offset':8,'before':'08090a0b','after':'aaaaaaaa'}]
    def test_literal_delta_and_complement(self):
        root,a,b=self.files();write_delta(a,b,self.patch());self.assertEqual(b.read_bytes(),bytes(range(8))+b'\xaa'*4+bytes(range(12,40)));self.assertEqual(verify_delta(a,b,self.patch()),1)
    def test_unrelated_change_rejected(self):
        root,a,b=self.files();write_delta(a,b,self.patch());data=bytearray(b.read_bytes());data[30]=0;b.write_bytes(data)
        with self.assertRaisesRegex(ValueError,'DELTA_COMPLEMENT'):verify_delta(a,b,self.patch())
    def test_wrong_source_rejected(self):
        root,a,b=self.files();p=self.patch();p[0]['before']='00000000'
        with self.assertRaisesRegex(ValueError,'PATCH_SOURCE'):write_delta(a,b,p)
        self.assertFalse(b.exists())
    def test_overlap_rejected(self):
        root,a,b=self.files();p=self.patch()*2
        with self.assertRaisesRegex(ValueError,'PATCH_RANGE'):write_delta(a,b,p)
    def test_length_and_value_rejected(self):
        root,a,b=self.files();write_delta(a,b,self.patch());b.write_bytes(b.read_bytes()+b'X')
        with self.assertRaisesRegex(ValueError,'DELTA_LENGTH'):verify_delta(a,b,self.patch())
        b.write_bytes(a.read_bytes())
        with self.assertRaisesRegex(ValueError,'DELTA_VALUE'):verify_delta(a,b,self.patch())
    def fixture(self):
        header=b'\0'+struct.pack('<5I',0x56657273,0,0,0,0)+b'prefix\0example\0\0'
        table=b'world.wrp\0'+struct.pack('<5I',0,0,0,0,4)+b'\0'+b'\0'*20
        data=header+table+b'TEST';return data+b'\0'+hashlib.sha1(data).digest(),len(header+table)
    def test_pbo_literal_offset_and_footer(self):
        root,a,b=self.files();raw,offset=self.fixture();a.write_bytes(raw);props,entries=pbo_header(a);self.assertEqual(props,{'prefix':'example'});self.assertEqual(entries,{'world.wrp':{'offset':offset,'bytes':4}})
    def test_pbo_corrupt_footer_rejected(self):
        root,a,b=self.files();raw,offset=self.fixture();a.write_bytes(raw[:-1]+bytes([raw[-1]^1]))
        with self.assertRaisesRegex(ValueError,'PBO_FOOTER'):pbo_header(a)
if __name__=='__main__':unittest.main()
