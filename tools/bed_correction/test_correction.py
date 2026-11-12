from pathlib import Path
from fractions import Fraction as F
import struct,sys,unittest
import tempfile,hashlib
from types import SimpleNamespace
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from domain import moves_for,moved,DEPTH,BED_TEX,BED_MAT,BED_ROAD,PY3D,loadmodule,Inputs,geom
from codec import parse,patch_field
from patch import patch_model
from consume import verify_model,cross,sub,unit,normal_lineage,positional_protection

def fixture(second=False):
    bed=np.array([[1.,0.,0.],[1.,0.,1.],[0.,0.,1.]] if second else [[0.,0.,0.],[1.,0.,0.],[0.,0.,1.]])
    water=np.array([[5.,2.,5.],[6.,2.,5.],[5.,2.,6.]])
    vp=np.vstack([bed,water]);gp=np.vstack([bed,bed-[0,DEPTH,0]])
    gfaces=[[0,1,2],[5,4,3],[0,3,4],[0,4,1],[1,4,5],[1,5,2],[2,5,3],[2,3,0]]
    for i,ids in enumerate(gfaces):
        p=gp[ids];n=np.cross(p[1]-p[0],p[2]-p[0])
        if n@(p.mean(0)-gp.mean(0))>0:gfaces[i]=ids[::-1]
    def lod(points,faces,normal_indices,normals,res,tags=()):
        raw=bytearray(b'P3DM'+struct.pack('<6I',28,256,len(points),len(normals),len(faces),0))
        for p in points:raw+=struct.pack('<3fI',*p,0)
        for n in normals:raw+=struct.pack('<3f',*n)
        for (ids,tex,mat),nis in zip(faces,normal_indices):
            raw+=struct.pack('<I',3)
            for ix,ni in zip(ids,nis):raw+=struct.pack('<IIff',ix,ni,.25,.75)
            raw+=b'\0'*16+struct.pack('<I',0)+tex.encode()+b'\0'+mat.encode()+b'\0'
        raw+=b'TAGG'
        for name,data in tags:raw+=b'\1'+name.encode()+b'\0'+struct.pack('<I',len(data))+data
        raw+=b'\1#EndOfFile#\0'+struct.pack('<If',0,res);return raw
    raw=bytearray(b'MLOD'+struct.pack('<II',257,4))
    faces=[([0,1,2],BED_TEX,BED_MAT),([3,4,5],'water','water')]
    raw+=lod(vp,faces,[[0,1,2],[3,4,5]],[(0,-1,0)]*6,0,[('#UVSet#',struct.pack('<I',1)+struct.pack('<12f',*([.125,.5]*6)))])
    gn=[unit(cross(sub(gp[v[1]],gp[v[0]]),sub(gp[v[2]],gp[v[0]]))) for v in gfaces]
    raw+=lod(gp,[(v,'','') for v in gfaces],[[i]*3 for i in range(8)],gn,1e13,[('Component0001',b'\1'*14),('#Mass#',struct.pack('<6f',*([1.]*6)))])
    raw+=lod([[0,0,0],[1,0,1]],[],[],[],1e15)
    raw+=lod(vp,[(faces[0][0],BED_ROAD,''),(faces[1][0],'roadwater','')],[[0,1,2],[3,4,5]],[(0,1,0)]*6,3e15)
    data=np.zeros((1,4,3));data[0,:3]=bed
    record={'origin':[0.,0.,0.],'target':{'data':{'bed':data}}}
    return bytes(raw),record

class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.py3d=loadmodule('correction_fixture_py3d',PY3D)
    def setUp(self):
        self.raw,self.record=fixture();self.moves={(0.,0.,0.):F(1,16)};self.steps={q:int(v*512) for q,v in self.moves.items()}
        self.candidate,self.patches=patch_model(self.raw,self.record,self.moves)
    def verify(self,raw):return verify_model(self.raw,raw,self.record,self.steps,self.py3d)
    def edge(self,id,a,b,values):return {'id':id,'a':a,'b':b,'grid':[{'b_minus_h':[[F(q).numerator,F(q).denominator] for q in pair]} for pair in values]}
    def test_continuous_valley_not_only_endpoints(self):
        e=self.edge('e',[0,0,0],[2,0,0],[[-F(3,100),F(1,8)],[F(1,8),-F(3,100)]])
        moves,demands=moves_for([e]);self.assertEqual(demands[0]['drop_steps'],80)
        self.assertLessEqual(F(1,8)-moves[(0,0,0)],-F(3,100))
    def test_shared_vertex_max_and_remote_fixed(self):
        a=self.edge('a',[0,0,0],[1,0,0],[[F(1,100),0]]);b=self.edge('b',[1,0,0],[2,0,0],[[F(1,10),0]])
        moves,_=moves_for([a,b]);self.assertEqual(moves[(1,0,0)],F(67,512));self.assertEqual(moved([9,2,9],moves),(9.,2.,9.))
    def test_zero_is_not_changed_tiny_positive_is(self):
        a=self.edge('a',[0,0,0],[1,0,0],[[0,0]]);self.assertFalse(moves_for([a])[0])
        a['grid'][0]['b_minus_h'][1]=[1,10**18];self.assertEqual(moves_for([a])[1][0]['drop_steps'],16)
    def test_full_binary_candidate_and_prism_volume(self):
        actual,report=self.verify(self.candidate);self.assertEqual(actual[0,0,1],-.0625)
        self.assertEqual(F(*report['changed_prism_volumes'][0][1]),-F(45,256))
        self.assertEqual([r['points'] for r in report['lods']],[1,2,1,1])
    def test_water_mutation_rejected(self):
        b=bytearray(self.candidate);lod=parse(self.raw)[0];patch_field(b,lod['point_offset']+3*16+4,[1.]);self.assertRaises(ValueError,self.verify,bytes(b))
    def test_uv_mutation_rejected(self):
        b=bytearray(self.candidate);lod=parse(self.raw)[0];uv=lod['normal_offset']+len(lod['normals'])*12+4+8
        b[uv]^=1;self.assertRaises(ValueError,self.verify,bytes(b))
    def test_only_visual_rejected(self):
        end=parse(self.raw)[0]['end'];b=self.candidate[:end]+self.raw[end:];self.assertRaises(ValueError,self.verify,b)
    def test_wrong_normal_rejected(self):
        b=bytearray(self.candidate);row=next(r for r in self.patches if r[2]=='normal');patch_field(b,row[0],[0.,0.,0.]);self.assertRaises(ValueError,self.verify,bytes(b))
    def test_geometry_bottom_without_top_rejected(self):
        b=bytearray(self.candidate);l=parse(self.raw)[1];patch_field(b,l['point_offset']+3*16+4,[-DEPTH]);self.assertRaises(ValueError,self.verify,bytes(b))
    def test_omitted_lowering_rejected(self):self.assertRaises(ValueError,self.verify,self.raw)
    def test_codec_truncated_and_trailing_rejected(self):
        self.assertRaises(ValueError,parse,self.raw[:-5]);self.assertRaises(ValueError,parse,self.raw+b'X')
    def test_raised_cap_both_ends(self):
        e=self.edge('cap',[0,0,0],[1,0,0],[[F(1,50),F(3,100)]]);moves,_=moves_for([e])
        self.assertTrue(all(F(3,100)-d<=-F(3,100) for d in moves.values()))
    def test_source_changed_after_seal(self):
        with tempfile.NamedTemporaryFile(delete=False) as f:path=Path(f.name);f.write(b'original')
        try:
            source=Inputs.__new__(Inputs);source.pins={};source.seal(path,hashlib.sha256(b'original').hexdigest())
            path.write_bytes(b'changed');self.assertRaisesRegex(ValueError,'INPUT_CHANGED',source.verify)
        finally:path.unlink()
    def test_original_wrong_convention_rejected(self):
        self.assertRaisesRegex(ValueError,'ORIGINAL_NORMAL_CONVENTION',normal_lineage,[0.,1.,0.],[0.,-1.,0.],[0.,1.,0.])
    def test_geometry_and_roadway_inverted_normals_rejected(self):
        for li in (1,3):
            b=bytearray(self.candidate);row=next(r for r in self.patches if r[2]=='normal' and r[3]==li)
            old=struct.unpack_from('<3f',b,row[0]);patch_field(b,row[0],[-v for v in old]);self.assertRaises(ValueError,self.verify,bytes(b))
    def test_shared_edge_two_models_and_omitted_neighbor(self):
        moves={(1.,0.,0.):F(1,16)};steps={q:32 for q in moves};targets=[]
        for i in (0,1):
            raw,record=fixture(bool(i));new,_=patch_model(raw,record,moves);actual,_=verify_model(raw,new,record,steps,self.py3d)
            if i:self.assertRaisesRegex(ValueError,'CONSUMER_BED_FACE|POINT_DELTA',verify_model,raw,raw,record,steps,self.py3d)
            data=record['target']['data'];data['bed'][0,:3]=actual[0];data['bed_source_ids']=np.array([[0,0]]);data['source_category']=np.array(['BODY'])
            targets.append({'id':i,'model':i,'row':i,'data':data})
        edges,joints=geom.boundary_expected(SimpleNamespace(targets=targets));self.assertEqual((len(edges),len(joints)),(4,1))
        self.assertIn([1.,-.0625,0.],[joints[0]['a'],joints[0]['b']])
    def test_positional_water_contact_rejected(self):
        data={'bed':self.record['target']['data']['bed']}
        for k in ('water','unknown','road_water','road_unknown'):data[k]=np.empty((0,4,3));data[k+'_n']=np.empty(0,dtype=int)
        data['water']=np.array([[[0.,4.,0.],[4,4,4],[5,4,4],[0,0,0]]]);data['water_n']=np.array([3])
        source=SimpleNamespace(records={1:{'target':{'data':data}}})
        self.assertRaisesRegex(ValueError,'NONBED_XZ_CONTACT',positional_protection,source,self.steps)
if __name__=='__main__':unittest.main()
