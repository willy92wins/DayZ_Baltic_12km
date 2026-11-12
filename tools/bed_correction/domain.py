"""Only the two measured bed assemblies; frozen source inputs and no scene replay."""
from pathlib import Path
from fractions import Fraction as F
from types import SimpleNamespace
import hashlib,importlib.util,json,math,sys
import numpy as np
BASE=Path('E:/DayZ-Baltic-Build/baltic-resume-20261111')
OLD=Path('E:/DayZ-Baltic-Build/shape-repair-20261025')
ASSEMBLY=BASE/'bed-assemblies-20261112';FROZEN=ASSEMBLY/'source-r2'
PY3D=Path('X:/BALTIC_WORKSPACE/DayZ-Modding-Knowledge-Pack/tools/py3d/py3d/__init__.py')
PY3D_SHA='47bf1432cc2b07712218fe8342cb3afD66718dd863f27438e67153691a3c089e'.lower()
PINS={FROZEN/'deps.py':'b4b23755fa4ef529822da38080ae604e514d2b9476c04177139b24fa13e3c126',
      FROZEN/'geometry.py':'3e920354164fa87322f381827e66c485d1616d59fa634af43b230ad6488bfb44',PY3D:PY3D_SHA}
PRODUCTS={'cont65':('c1bf490b41b62c89c21462a4640b887a75d5ae411aebdc67d838d23fbddcfa52','b4530359187fd178ee6577e2a7a2f2e4688745006f52adffa9a71cfd1196c5d1'),
 'kit118':('672fdc166e211f0bdcbec1fbe9d30237958d5ce37742a86f5205fb3aec5d4c16','8e9cf6cb565c1e49f59e1738fb367794a50b2062443f9b542518a59998aa41d6')}
AUTHOR=OLD/'pilot-kit7-fc-20261026/author-report.json';AUTHOR_SHA='0beecfa25ab76f091427db834237e89bb1adc87af28107f675989409d8d3dbcb'
MARGIN=F(3,100);STEP=F(1,512);DEPTH=180/512
BED_TEX='dz/water/streambed/data/cp_stream_gravel_co.paa';BED_MAT='dz/water/streambed/data/streambed_leaf_long_straight.rvmat'
BED_ROAD='dz/surfaces/data/roadway/gravel_small_ext.paa'

def need(ok,label):
    if not ok:raise ValueError(label)
def sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def dump(path,value):
    with Path(path).open('x',encoding='utf-8') as f:json.dump(value,f,indent=2,allow_nan=False)
def pin(path):return {'path':str(path),'bytes':Path(path).stat().st_size,'sha256':sha(path)}
def verify_pins():
    for path,h in PINS.items():need(sha(path)==h,'DEPENDENCY:'+str(path))
def loadmodule(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
verify_pins();saved=sys.path.copy()
try:
    sys.path.insert(0,str(FROZEN));import deps
    geom=loadmodule('frozen_bed_assembly_geometry',FROZEN/'geometry.py')
finally:sys.path[:]=saved
profiles=deps.profiles;check=deps.boundary_check

def norm(value):return value.replace('\\','/').lower()
def gridmax(grid):return max(F(*q) for part in grid for q in part['b_minus_h'])
def moves_for(edges):
    moves={};demands=[]
    for edge in edges:
        high=gridmax(edge['grid'])
        if high<=0:continue
        down=math.ceil((high+MARGIN)/STEP)*STEP
        demands.append({'edge':edge['id'],'max_before':[high.numerator,high.denominator],'drop_steps':int(down/STEP)})
        for key in (tuple(edge['a']),tuple(edge['b'])):moves[key]=max(moves.get(key,F(0)),down)
    return moves,demands
def moved(point,moves):
    key=tuple(float(v) for v in point);return (key[0],key[1]-float(moves.get(key,F(0))),key[2])

class Inputs:
    def __init__(self):
        self.pins={};self.products={};self.targets={};self.records={}
        self.seal(AUTHOR,AUTHOR_SHA);author=json.loads(AUTHOR.read_bytes())
        author={norm(r['model']):r for r in author['instances']}
        for site,(h,rh) in PRODUCTS.items():
            root=ASSEMBLY/(site+'-r0');self.seal(root/'assembly.json',h);self.seal(root/'consumed-r1.json',rh)
            value=json.loads((root/'assembly.json').read_bytes());self.products[site]=value
            receipt=json.loads((root/'consumed-r1.json').read_bytes());need(receipt['assembly_sha256']==h,'PRIOR_RECEIPT')
            inp=value['inputs'];meta=inp['legacy/pilot-visible-surface-extraction-20261028/models.json'];self.seal(Path(meta['path']),meta['sha256'])
            selected={r['instance_id']:r for r in json.loads(Path(meta['path']).read_bytes())}
            targets=[]
            for t in value['targets']:
                r=selected[t['id']];name=norm(r['model']);a=author[name]
                need(a['site']==r['site'] and a['station']==r['station'],'AUTHOR_SITE_STATION')
                q=inp['legacy/pilot-visible-surface-extraction-20261028/'+r['file']];self.seal(Path(q['path']),q['sha256'])
                with np.load(q['path'],allow_pickle=False) as z:data={k:z[k] for k in z.files}
                need(np.array_equal(data['bed'],data['road_bed']),'SOURCE_BED_ROADWAY')
                mlod=OLD/'pilot-kit7-fc-20261026/source'/name;self.seal(mlod,a['sha256'])
                row={**t,'data':data};targets.append(row)
                self.records[t['id']]={'name':name,'origin':a['origin'],'mlod':str(mlod),'sha256':a['sha256'],'site':site,'target':row}
            self.targets[site]=targets
        inp=self.products['cont65']['inputs']
        for label in ('terrain/heights.npz','pond_field'):
            row=inp[label];self.seal(Path(row['path']),row['sha256'])
        with np.load(inp['terrain/heights.npz']['path'],allow_pickle=False) as z:self.h=z['heights']
        with np.load(inp['pond_field']['path'],allow_pickle=False) as z:self.fp={k:z[k] for k in ('plane','field')}
        need(len(self.records)==35 and self.h.shape==(2048,2048),'DOMAIN')
    def seal(self,path,h):
        if str(path) in self.pins:need(self.pins[str(path)]['sha256']==h,'CONFLICTING_PIN');return
        need(sha(path)==h,'INPUT:'+str(path));self.pins[str(path)]=pin(path)
    def verify(self):
        for path,r in self.pins.items():need(sha(path)==r['sha256'],'INPUT_CHANGED:'+path)
        verify_pins();deps.verify_pins()
    def boundaries(self,site,independent=False):
        obj=SimpleNamespace(targets=self.targets[site]);return (geom.boundary_expected if independent else geom.boundary_from)(obj)
    def backup(self,out):
        root=out/'backup';root.mkdir(exist_ok=False);records=[]
        for i,(path,r) in enumerate(self.pins.items()):
            if Path(path).suffix=='.p3d' or r['bytes']<=2*1024**2:
                q=root/(f'{i:03d}-'+Path(path).name)
                with q.open('xb') as f:f.write(Path(path).read_bytes())
                need(sha(q)==r['sha256'],'BACKUP');backup=str(q)
            else:backup=path # already-frozen prior evidence only
            records.append({**r,'backup':backup})
        dump(root/'manifest.json',records);return records
