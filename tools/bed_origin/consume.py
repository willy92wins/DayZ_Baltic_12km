from pathlib import Path
from fractions import Fraction as F
import json,math,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from inputs import Inputs,FRAMES,BED,need,sha,dump

def prior_ray_scope():
    rows=[]
    for rel,digest in [('source-r2/rays.py','d62cd8cb8117f2035dd9b73e302e1b4be7f0883210d3ba805318e94cd4f4d3b2'),
      ('source-r1/test_boundary.py','d1b58f9e7aba400300fe503ccc6a2402e8b9bd1e6c82a685431a2c615d23cbb1'),
      ('tests-r1-process/stderr','6bf68f2ae63f9de5a53eb3aae70f67fc8a20cdc162291dbcf06208eba94731f6')]:
        p=BED/rel;need(sha(p)==digest,'PRIOR_RAY_SCOPE_PIN');rows.append({'path':str(p),'bytes':p.stat().st_size,'sha256':digest})
    return {'evidence':rows,'receiver_instance':19394363,'excluded_face_only':608,
      'mechanism':'Frozen rays.py:86-95 traverses all Visual chunks, AABB-prunes per face and excludes only receiver row+face; same-model sibling occluder test passed in prior19-test suite.'}

def rational(value):
    need(isinstance(value,list) and len(value)==2 and all(type(x) is int for x in value) and value[1]>0,'RATIONAL')
    return F(*value)

def verify_certificate(cert,vertices,origin,triangle,face):
    identities=[v['id'] for v in vertices];need(cert['vertex_ids']==identities and len({tuple(x) for x in identities})==len(identities),'VERTEX_IDENTITIES')
    need(cert['face']==face and cert['sign'] in (-1,1),'FACE_SIGN')
    p=[[F(float(v)) for v in row] for row in triangle];a,b,c=p
    # Expanded 2x2 determinants, independent of the producer cross helper.
    normal=[cert['sign']*(a[j]*(b[k]-c[k])+b[j]*(c[k]-a[k])+c[j]*(a[k]-b[k])) for j,k in ((1,2),(2,0),(0,1))]
    need([rational(x) for x in cert['normal']]==normal,'NORMAL')
    dots=[]
    for v in vertices:dots.append(sum(normal[k]*F(float(v['point'][k])) for k in range(3)))
    support=max(dots);norm2=sum(x*x for x in normal);need(norm2>0,'ZERO_NORMAL')
    dot_origin=sum(origin[k]*normal[k] for k in range(3));gap=dot_origin-support
    for name,want in [('support',support),('norm2',norm2),('origin_projection',dot_origin),('gap',gap),('squared_distance',gap*gap/norm2)]:need(rational(cert[name])==want,'CERTIFICATE:'+name)
    need(cert['support_vertices']==[v['id'] for v,d in zip(vertices,dots) if d==support],'SUPPORT_IDENTITIES')
    need(cert['numerical_guard_m']==[1,100000000],'GUARD')
    separated=gap>0 and gap*gap/norm2>F(1,100000000)**2
    need(type(cert['separated']) is bool and cert['separated']==separated,'SEPARATION')
    return separated,math.sqrt(float(gap*gap/norm2))*(1 if gap>=0 else -1)

def verify(value,s):
    need(value['status']=='SOURCE_ORIGIN_CERTIFICATE_WRITTEN' and value['edge']=='608:0' and value['instance']==19394363,'SCOPE')
    need(value['origin']==s.edge['probe']['origin'] and value['target']==s.edge['probe']['target'],'FIXED_SEGMENT')
    need(value['pins']==s.pins and value['scene_inputs']==s.scene.inputs and value['frames']==list(FRAMES),'INPUTS_FRAMES')
    need(value['claims']=={'native_frame':False,'render_visibility':False,'native_water_volume':False,'map_repaired':False},'CLAIMS')
    cert=value['certificate'];positions=[i for i,x in enumerate(s.chunk['face']) if int(x)==cert['face']];need(len(positions)==1,'FACE_ID')
    # Independent row/slot walk: don't use Inputs.vertices for the census.
    vertices=[]
    for i,face in enumerate(s.chunk['face']):
        for slot in range(int(s.chunk['n'][i])):vertices.append({'id':[19394363,int(face),slot],'point':[float(x) for x in s.chunk['vertices'][i,slot]]})
    separated,distance=verify_certificate(cert,vertices,tuple(map(rational,value['origin'])),s.chunk['vertices'][positions[0],:3],cert['face'])
    return {'status':'SOURCE_SEGMENT_FREE_WITH_ORIGIN_SEPARATOR' if separated else 'SOURCE_ORIGIN_INCONCLUSIVE',
      'face':cert['face'],'vertices':len(vertices),'source_model_faces':len(s.chunk['n']),'distance_m':distance,
      'edge':'608:0','frame_results':{f:'CONSERVATIVE_SOURCE_SEGMENT_FREE' if separated else 'ORIGIN_INCONCLUSIVE' for f in FRAMES},
      'scope':'Existing fixed segment only; origin outside convex hull of all SOURCE Visual vertices. Prior pinned full-scene segment checks retained.',
      'native_acceptance':False,'render_visibility':False,'water_volume':False,'map_repaired':False,
      'independence_limits':['Shared frozen Scene loader and prior full-scene segment receipt. Normal/support scalar arithmetic and identity walk differ; exact binary input values.',
        'Existing raycast excludes only receiver face608, retains all other faces of instance19394363; frozen code and same-model occluder test linked in prior_ray_scope.']}

if __name__=='__main__':
    product=Path(sys.argv[1]);p=product/'origin.json';need(p.stat().st_size<8*1024**2,'OUTPUT_CAP');value=json.loads(p.read_bytes());s=Inputs(product)
    result=verify(value,s);s.verify_after();result['origin_sha256']=sha(p);result['prior_ray_scope']=prior_ray_scope();dump(Path(sys.argv[2]),result);print(json.dumps(result))
