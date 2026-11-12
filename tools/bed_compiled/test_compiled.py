from pathlib import Path
from types import SimpleNamespace as NS
import copy,struct,sys,tempfile,unittest
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from consume import oriented,compare_faces,derive_pose,verify_model,checked_output_files
from core import directory_command,raw_command

def v3(q):return NS(x=q[0],y=q[1],z=q[2])
class Keyed(NS):
    __hash__=object.__hash__
    __eq__=object.__eq__
def fixture():
    resolutions=[0.,float(np.float32(1e13)),float(np.float32(1e15)),float(np.float32(3e15))]
    source=[];compiled=[]
    for i,res in enumerate(resolutions):
        coords=[(0.,0.,0.),(1.,0.,0.),(0.,0.,1.)] if i!=2 else [(0.,0.,0.),(1.,0.,1.)]
        points=[Keyed(coords=q,mass=1. if i==1 else None) for q in coords]
        faces=[Keyed(vertices=[NS(point_index=j) for j in range(3)],texture='water' if i==0 else '',material='mat')] if i!=2 else []
        a=NS(resolution=res,points=points,faces=faces,properties={},selections={});source.append(a)
        sec=NS(texture_index=0,material_index=0,mat_name='',get_face_indices=lambda _: [0])
        b=NS(resolution=res,vertices=[v3(q) for q in coords],faces=[NS(vertex_indices=[2,1,0])] if i!=2 else [],
             sections=[sec] if i!=2 else [],textures=['water' if i==0 else ''],materials=[NS(material_name='mat')],named_properties=[],named_selections=[],
             lod_end_ok=True,parsed_end=8,declared_end=8,proxies=[],frames=[],vbr_invalid={'total':0})
        compiled.append(b)
        if i==1:
            a.selections={'Component0001':NS(faces={f:1 for f in faces},points={p:1 for p in points})}
            b.named_selections=[NS(name='component0001',selected_faces=[0],selected_vertices=[0,1,2],is_sectional=False,sections=[])]
    binary=NS(lod_errors={},n_lods=4,lods=compiled,has_anims=False,animations=None,model_info=NS(skeleton=NS(bones=[]),bounding_center=v3([0,0,0]),mass=3.))
    return NS(lods=source),binary

class Tests(unittest.TestCase):
    def setUp(self):self.source,self.binary=fixture();self.pose=np.r_[np.eye(3).ravel(),[0.,0.,0.]]
    def verify(self):
        odol=NS(ODOL=NS(from_bytes=lambda *a,**k:self.binary),check_lod_relations=lambda *a:None)
        py3d=NS(P3D=lambda _:self.source)
        return verify_model(b'',b'ODOL'+struct.pack('<I',56),[0,0,0],self.pose,odol,py3d)
    def test_all_four_lods(self):self.assertEqual(self.verify()['faces'],3)
    def test_face_omitted_same_point_cloud(self):
        self.binary.lods[0].faces=[];self.binary.lods[0].sections=[];self.assertRaisesRegex(ValueError,'FACE_PARITY',self.verify)
    def test_same_cloud_different_topology(self):
        self.binary.lods[0].faces[0].vertex_indices=[0,1,1];self.assertRaisesRegex(ValueError,'FACE_PARITY',self.verify)
    def test_winding(self):
        self.binary.lods[0].faces[0].vertex_indices.reverse();self.assertRaisesRegex(ValueError,'FACE_PARITY',self.verify)
    def test_missing_water_attribute(self):
        self.binary.lods[0].textures=[''];self.assertRaisesRegex(ValueError,'FACE_PARITY',self.verify)
    def test_section_index(self):
        self.binary.lods[0].sections[0].texture_index=4;self.assertRaisesRegex(ValueError,'SECTION_INDEX',self.verify)
    def test_section_gap(self):
        self.binary.lods[0].sections=[];self.assertRaisesRegex(ValueError,'SECTION_COVERAGE',self.verify)
    def test_selection_extra(self):
        self.binary.lods[1].named_selections=[NS(name='Extra0001')];self.assertRaisesRegex(ValueError,'SELECTION_CENSUS',self.verify)
    def test_center_changed(self):
        self.binary.model_info.bounding_center.y=.01;self.assertRaisesRegex(ValueError,'FACE_PARITY',self.verify)
    def test_pose_delta_is_explicit(self):
        self.pose[-1]=8;report=self.verify();self.assertFalse(report['pose']['unchanged']);self.assertEqual(report['pose']['after'],[0.,0.,0.])
    def test_rotation_rejected(self):
        self.pose[0]=0;self.assertRaisesRegex(ValueError,'POSE_ROTATION',self.verify)
    def test_lod_missing_and_cursor(self):
        self.binary.lods[0].lod_end_ok=False;self.assertRaisesRegex(ValueError,'LOD_COMPLETE',self.verify)
        self.binary.lods.pop();self.assertRaisesRegex(ValueError,'LOD_CENSUS',self.verify)
    def test_source_mutation(self):
        self.source.lods[0].points[0].coords=(0.,1.,0.);self.assertRaisesRegex(ValueError,'FACE_PARITY',self.verify)
    def test_directory_exact_mask_and_quoting(self):
        project=Path('C:/a space/project');root=Path('C:/a space/run');source=project/'baltic_stream_pilot/example.p3d'
        command=directory_command(project,root,source)
        self.assertEqual(command[-3:],[str(source.parent),str(root/'output'),'example.p3d'])
        self.assertNotIn('-o',command);self.assertIn('-addon="'+str(project)+'"',raw_command(command))
        self.assertTrue(raw_command(command).endswith('"example.p3d"'))
    def test_quote_in_path_fails_closed(self):
        command=directory_command(Path('x'),Path('r'),Path('x/a.p3d'));command[-1]='a".p3d'
        self.assertRaisesRegex(ValueError,'QUOTE_IN_ARGUMENT',raw_command,command)
    def test_duplicate_unreferenced_point(self):
        self.binary.lods[1].vertices.append(v3((0.,0.,0.)));self.assertRaisesRegex(ValueError,'ALL_POINT_COVERAGE',self.verify)
    def test_component_census_is_nonvacuous(self):
        result=self.verify();self.assertEqual(result['lods'][1]['selection_faces'],1);self.assertEqual(result['lods'][1]['selection_vertices'],3)
        self.source.lods[1].selections['Component0001'].faces={};self.binary.lods[1].named_selections[0].selected_faces=[]
        self.assertRaisesRegex(ValueError,'COMPONENT_FACE_COVERAGE',self.verify)
    def test_component_point_coverage_is_not_vacuous(self):
        self.source.lods[1].selections['Component0001'].points={};self.binary.lods[1].named_selections[0].selected_vertices=[]
        self.assertRaisesRegex(ValueError,'COMPONENT_POINT_COVERAGE',self.verify)
    def test_selection_face_omitted(self):
        self.binary.lods[1].named_selections[0].selected_faces=[];self.assertRaisesRegex(ValueError,'SELECTION_FACES',self.verify)
    def test_selection_vertex_omitted(self):
        self.binary.lods[1].named_selections[0].selected_vertices=[0,1];self.assertRaisesRegex(ValueError,'SELECTION_VERTICES',self.verify)
    def test_sectional_selection(self):
        s=self.binary.lods[1].named_selections[0];s.is_sectional=True;s.sections=[0];s.selected_faces=[];self.verify()
        s.sections=[];self.assertRaisesRegex(ValueError,'SELECTION_FACES',self.verify)
    def test_mass_changed(self):
        self.binary.model_info.mass=2.;self.assertRaisesRegex(ValueError,'TOTAL_MASS',self.verify)
    def test_memory_point_changed(self):
        self.binary.lods[2].vertices[0].y=1.;self.assertRaisesRegex(ValueError,'ALL_POINT_COVERAGE',self.verify)
    def test_extra_property(self):
        self.binary.lods[0].named_properties=[('extra','1')];self.assertRaisesRegex(ValueError,'LOD_PROPERTIES',self.verify)
    def test_file_end(self):
        self.binary.lods[0].declared_end=9;self.assertRaisesRegex(ValueError,'FILE_END',self.verify)
    def test_proxy_and_frames(self):
        self.binary.lods[0].proxies=[1];self.assertRaisesRegex(ValueError,'LOD_COMPLETE',self.verify)
        self.binary.lods[0].proxies=[];self.binary.lods[0].frames=[1];self.assertRaisesRegex(ValueError,'LOD_COMPLETE',self.verify)
    def test_nested_output_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);(root/'a.p3d').write_bytes(b'a');checked_output_files(root,{'a.p3d'})
            (root/'nested').mkdir();(root/'nested/extra.txt').write_bytes(b'x')
            self.assertRaisesRegex(ValueError,'OUTPUT_FILES',checked_output_files,root,{'a.p3d'})
if __name__=='__main__':unittest.main()
