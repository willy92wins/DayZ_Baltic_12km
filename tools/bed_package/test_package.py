import hashlib,struct,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from consume import parse,compare,backup_domain,control_domain

def package(entries,props=None,mime=0,size_delta=0,tail=b''):
    props=props if props is not None else [('prefix','baltic_stream_pilot'),('product','dayz ugc')]
    header=b'\0'+struct.pack('<5I',0x56657273,0,0,0,0)
    for k,v in props:header+=k.encode()+b'\0'+v.encode()+b'\0'
    header+=b'\0';body=b''
    for i,(name,data) in enumerate(entries):
        header+=name.encode()+b'\0'+struct.pack('<5I',mime,0,0,0,len(data)+(size_delta if i==0 else 0));body+=data
    data=header+b'\0'+b'\0'*20+body+tail
    return data+b'\0'+hashlib.sha1(data).digest()

class Tests(unittest.TestCase):
    def setUp(self):
        self.rows=[('config.bin',b'\0raPconfig'),('a.p3d',b'OLD_A'),('b.p3d',b'OLD_B')]
        self.before=package(self.rows);self.after=package([self.rows[0],('a.p3d',b'NEW_A'),self.rows[2]]);self.expected={'a.p3d':b'NEW_A'}
    def test_valid_native_shape(self):
        v=compare(self.before,self.after,self.expected);self.assertEqual((v['entries'],v['changed'],v['unchanged']),(3,['a.p3d'],2))
    def test_complement_changed(self):
        p=package([('config.bin',b'changed'),('a.p3d',b'NEW_A'),self.rows[2]])
        self.assertRaisesRegex(ValueError,'CHANGE_DOMAIN',compare,self.before,p,self.expected)
    def test_missing_target(self):self.assertRaisesRegex(ValueError,'ENTRY_CENSUS',compare,self.before,package([self.rows[0],self.rows[2]]),self.expected)
    def test_missing_complement(self):self.assertRaisesRegex(ValueError,'ENTRY_CENSUS',compare,self.before,package([self.rows[0],('a.p3d',b'NEW_A')]),self.expected)
    def test_extra_entry(self):self.assertRaisesRegex(ValueError,'ENTRY_CENSUS',compare,self.before,package([*self.rows,('extra',b'x')]),self.expected)
    def test_control_substituted(self):self.assertRaisesRegex(ValueError,'CHANGE_DOMAIN',compare,self.before,self.before,self.expected)
    def test_wrong_target_payload(self):self.assertRaisesRegex(ValueError,'TARGET_BYTES',compare,self.before,self.after,{'a.p3d':b'WRONG'})
    def test_case_duplicate(self):self.assertRaisesRegex(ValueError,'PBO_DUPLICATE',parse,package([*self.rows,('A.P3D',b'x')]))
    def test_unsafe_paths(self):
        for p in ('../a','/a','C:/a','a//b','a/./b'):
            with self.subTest(p=p):self.assertRaisesRegex(ValueError,'PBO_PATH',parse,package([(p,b'a')]))
    def test_property_duplicate(self):self.assertRaisesRegex(ValueError,'PBO_PROPERTY',parse,package(self.rows,[('prefix','x'),('prefix','y')]))
    def test_prefix_changed(self):self.assertRaisesRegex(ValueError,'PROPERTY_CHANGED',compare,self.before,package(self.rows,[('prefix','wrong')]),self.expected)
    def test_payload_size_overflow(self):self.assertRaisesRegex(ValueError,'PBO_PAYLOAD',parse,package(self.rows,size_delta=999))
    def test_footer_or_truncation(self):
        self.assertRaisesRegex(ValueError,'PBO_FOOTER',parse,self.before[:-1]);self.assertRaisesRegex(ValueError,'PBO_FOOTER',parse,self.before[:-1]+bytes([self.before[-1]^1]))
    def test_extra_before_footer(self):self.assertRaisesRegex(ValueError,'PBO_TRAILING',parse,package(self.rows,tail=b'X'))
    def test_compression_rejected(self):self.assertRaisesRegex(ValueError,'PBO_ENCODING',parse,package(self.rows,mime=0x43707273))
    def test_unknown_replacement(self):self.assertRaisesRegex(ValueError,'TARGET_DOMAIN',compare,self.before,self.after,{'missing':b'x'})
    def test_missing_backup_and_alias(self):
        source=str(Path('source/a'));target=str(Path('backup/a'));expected={source:'sha'};rows=[{'path':source,'backup':target,'sha256':'sha'}]
        backup_domain(rows,expected,Path('backup'))
        self.assertRaisesRegex(ValueError,'BACKUP_DOMAIN',backup_domain,[],expected,Path('backup'))
        rows[0]['backup']=source;self.assertRaisesRegex(ValueError,'BACKUP_LOCATION',backup_domain,rows,expected,Path('backup'))
    def test_mismatched_control_ids_and_names(self):
        a=[{'id':1,'name':'p/a.p3d'}];b=[{'id':1,'name':'p/a.p3d'}];control_domain(a,b,{'a.p3d'})
        b[0]['name']='p/b.p3d';self.assertRaisesRegex(ValueError,'CONTROL_DOMAIN',control_domain,a,b,{'a.p3d'})
        b[0]={'id':2,'name':'p/a.p3d'};self.assertRaisesRegex(ValueError,'CONTROL_DOMAIN',control_domain,a,b,{'a.p3d'})
if __name__=='__main__':unittest.main()
