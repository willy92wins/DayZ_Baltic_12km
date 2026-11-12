from pathlib import Path
from types import SimpleNamespace as N
import copy,hashlib,io,json,struct,sys,tempfile,unittest
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import capture,extract,consume

def v(x,y,z):return N(x=x,y=y,z=z)

class Section:
    def __init__(self,lo,hi,mi,ti,mat=''):
        self.face_lower=lo;self.face_upper=hi;self.material_index=mi;self.texture_index=ti
        self.mat_name=mat;self.short_indices=True;self.special=0
    def get_face_indices(self,faces):
        offset=0;result=[]
        for i,f in enumerate(faces):
            if self.face_lower<=offset<self.face_upper:result.append(i)
            offset+=8+2*(len(f.vertex_indices)==4)
        return result

def fixture():
    proxy=N(model='DZ\\Water\\child',sequence_id=2,bone_index=-1,section_index=1,named_selection_index=0,
      transformation=N(orientation=N(aside=v(1,0,0),up=v(0,1,0),dir=v(0,0,1)),position=v(7,8,9)))
    return N(vertices=[v(0,0,0),v(2,0,0),v(0,1,0),v(2,1,0),v(2,1,3)],
      faces=[N(vertex_indices=[0,1,2]),N(vertex_indices=[1,3,4,2])],
      sections=[Section(0,8,-1,-1,''),Section(8,18,0,0),Section(18,18,-1,-1,'unknown/empty-section.rvmat')],
      materials=[N(material_name='unrecognized/material.rvmat')],textures=['opaque_or_alpha_unknown.paa'],proxies=[proxy],resolution=0.)

def exported(lod):
    arrays,sections=extract.lod_arrays(lod);vertices=arrays['vertices']
    meta={'vertices':len(vertices),'faces':len(arrays['n']),'bounds':[vertices.min(0).tolist(),vertices.max(0).tolist()],
      'sections':sections,'proxies':[extract.proxy_record(p) for p in lod.proxies]}
    return arrays,meta

class GeometryTests(unittest.TestCase):
    def test_historical_polygon_equivalence_preserves_winding(self):
        p=np.array([[0,0,0],[1,0,0],[0,1,0]])
        self.assertEqual(consume.polygon_key(p),consume.polygon_key(np.roll(p,1,axis=0)))
        self.assertNotEqual(consume.polygon_key(p),consume.polygon_key(p[::-1]))

    def test_nonvisual_proxy_closure_and_missing_lod(self):
        m=[{'name':'a','role':'root','lods':[{'kind':'Visual','proxies':[]},
          {'kind':'Geometry','proxies':[{'model':'missing.p3d'}]}]}]
        for fn in (extract.closure,consume.check_closure):
            with self.assertRaisesRegex(ValueError,'PROXY_MISSING'):fn(m)
        with self.assertRaisesRegex(ValueError,'LOD_COVERAGE'):consume.check_lod_coverage([{'index':0}],{0:'Visual',2:'Geometry'})

    def test_historical_comparison_reordered_changed_payload(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'backup').mkdir();lod=fixture();lod.proxies=[];a,m=exported(lod)
            with (root/'new.npz').open('xb') as f:np.savez_compressed(f,**a)
            meta=np.array([(7,7,0,0,-1,4),(7,7,0,1,-1,3)],dtype=[('model','i4'),('source_model','i4'),('kind','u1'),('face','i4'),('proxy','i4'),('vertices','u1')])
            points=np.zeros((2,4,3));points[0]=a['vertices'][a['faces'][1]];points[1,:3]=a['vertices'][a['faces'][0,:3]]
            with (root/'backup/old-surfaces.npz').open('xb') as f:np.savez_compressed(f,vertices=points,meta=meta)
            (root/'manifest.json').write_text(json.dumps({'anchors':{'old-surfaces.npz':{'sha256':capture.digest(root/'backup/old-surfaces.npz')}}}))
            model={'name':'bridge','root_index':7,'matches_old_payload':False,'lods':[dict(kind='Roadway',file='new.npz',bytes=(root/'new.npz').stat().st_size,sha256=capture.digest(root/'new.npz'))]}
            result=consume.historical_comparison(root,root,[model])[0]
            self.assertTrue(result['oriented_local_polygons_exact_ignoring_face_order'])
            self.assertFalse(result['face_ordinal_comparable']);self.assertIsNone(result['max_vertex_delta_m'])

    def test_literal_all_faces_and_empty_unknown_materials(self):
        lod=fixture();a,m=exported(lod)
        self.assertEqual(a['faces'].tolist(),[[0,1,2,-1],[1,3,4,2]])
        self.assertEqual(a['sections'].tolist(),[0,1]);self.assertEqual(len(m['sections']),3)
        self.assertEqual(m['sections'][2]['material'],'unknown/empty-section.rvmat')
        self.assertEqual(m['proxies'][0]['matrix'],[1,0,0,0,1,0,0,0,1,7,8,9])
        consume.check_lod(lod,m,a)

    def test_dropped_or_reordered_face(self):
        lod=fixture();a,m=exported(lod)
        b={k:arr.copy() for k,arr in a.items()};b['faces']=b['faces'][:1]
        with self.assertRaisesRegex(ValueError,'FACE_SCHEMA'):consume.check_lod(lod,m,b)
        b={k:arr.copy() for k,arr in a.items()};b['faces']=b['faces'][::-1]
        with self.assertRaisesRegex(ValueError,'FACE_CONTENT'):consume.check_lod(lod,m,b)

    def test_changed_vertex_or_proxy_or_metadata(self):
        lod=fixture();a,m=exported(lod);a['vertices'][4,2]+=0.01
        with self.assertRaisesRegex(ValueError,'VERTEX_CONTENT'):consume.check_lod(lod,m,a)
        a,m=exported(lod);m['proxies'][0]['matrix'][9]+=1
        with self.assertRaisesRegex(ValueError,'PROXY_CONTENT'):consume.check_lod(lod,m,a)
        a,m=exported(lod);m['sections'].pop()
        with self.assertRaisesRegex(ValueError,'SECTION_COUNT'):consume.check_lod(lod,m,a)
        a,m=exported(lod);m['sections'][1]['material']=''
        with self.assertRaisesRegex(ValueError,'SECTION_METADATA'):consume.check_lod(lod,m,a)

    def test_quad_boundary_catches_helper_false_pass(self):
        lod=fixture();lod.sections[1].face_upper=16;lod.sections[2].face_lower=16;lod.sections[2].face_upper=16
        a,m=exported(lod) # helper assigns complete faces by start; consumer must reject partial quad
        with self.assertRaisesRegex(ValueError,'SECTION_BOUNDARY'):consume.check_lod(lod,m,a)

    def test_invalid_indices_nan_arity(self):
        lod=fixture();lod.faces[0].vertex_indices[0]=999
        with self.assertRaisesRegex(ValueError,'VERTEX_INDEX'):extract.lod_arrays(lod)
        lod=fixture();lod.vertices[0].x=float('nan')
        with self.assertRaisesRegex(ValueError,'VERTEX_FINITE'):extract.lod_arrays(lod)
        lod=fixture();lod.faces[0].vertex_indices=[0,1]
        with self.assertRaisesRegex(ValueError,'FACE_ARITY'):extract.lod_arrays(lod)

    def test_lod_selection(self):
        obj=N(lods=[N(resolution=r) for r in (10.,0.,extract.GEOMETRY,extract.ROADWAY,1e16)])
        self.assertEqual(extract.chosen_lods(obj),[(1,'Visual'),(2,'Geometry'),(3,'Roadway')])
        self.assertEqual(consume.expected_selection(obj),{1:'Visual',2:'Geometry',3:'Roadway'})
        obj.lods.append(N(resolution=0.))
        for fn in (extract.chosen_lods,consume.expected_selection):
            with self.assertRaisesRegex(ValueError,'VISUAL_AMBIGUOUS'):fn(obj)

    def test_missing_cycle_and_literal_child(self):
        def model(name,children):return {'name':name,'role':'root','lods':[{'kind':'Visual','proxies':[{'model':c} for c in children]}]}
        for fn in (extract.closure,consume.check_closure):
            fn([model('a',['b']),model('b',[])])
            with self.assertRaisesRegex(ValueError,'PROXY_MISSING'):fn([model('a',['b']),model('other',[])])
            with self.assertRaisesRegex(ValueError,'PROXY_CYCLE'):fn([model('a',['b']),model('b',['a'])])

    def test_payload_pin_and_npz_disk_consumption(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp);raw=b'ODOL'+struct.pack('<I',56);(p/'model.p3d').write_bytes(raw+b'changed')
            row={'payload':'model.p3d','bytes':len(raw)+7,'sha256':hashlib.sha256(raw).hexdigest()}
            with self.assertRaisesRegex(ValueError,'PAYLOAD_PIN'):extract.load_payload(p,row,None)
            lod=fixture();arrays,meta=exported(lod)
            with (p/'a.npz').open('xb') as f:np.savez_compressed(f,**arrays)
            meta.update(bytes=(p/'a.npz').stat().st_size,sha256=capture.digest(p/'a.npz'))
            consume.check_lod(lod,meta,consume.saved_arrays(p/'a.npz',meta))
            changed=(p/'a.npz').read_bytes();(p/'a.npz').write_bytes(changed[:-1]+bytes([changed[-1]^1]))
            with self.assertRaisesRegex(ValueError,'NPZ_PIN'):consume.saved_arrays(p/'a.npz',meta)

    def test_pbo_table_literal_and_negatives(self):
        prop=b'\0'+struct.pack('<5I',0x56657273,0,0,0,0)+b'prefix\0DZ\\water\0\0'
        entry=b'item.p3d\0'+struct.pack('<5I',0,0,0,0,8)
        end=b'\0'+b'\0'*20;raw=prop+entry+end+b'ODOLxxxx'
        props,entries=capture.table(io.BytesIO(raw),len(raw));self.assertEqual(props,{'prefix':'DZ\\water'})
        self.assertEqual(entries,{'item.p3d':{'mime':0,'size':8,'offset':len(prop+entry+end)}})
        with self.assertRaisesRegex(ValueError,'DUP_ENTRY'):capture.table(io.BytesIO(prop+entry+entry+end+b'x'*16),1000)
        with self.assertRaisesRegex(ValueError,'PAYLOAD_RANGE'):capture.table(io.BytesIO(raw),len(raw)-1)
        bad=raw.replace(b'item.p3d',b'../x.p3d')
        with self.assertRaisesRegex(ValueError,'PATH'):capture.table(io.BytesIO(bad),len(bad))

if __name__=='__main__':unittest.main()
