from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from inputs import Inputs,FRAMES,dump
from certificate import select,prove,unpack

out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False);s=Inputs(out,backup=True)
origin=tuple(map(unpack,s.edge['probe']['origin']));i,sign=select(s.chunk,origin)
cert=prove(s.vertices(),origin,s.chunk['vertices'][i,:3],int(s.chunk['face'][i]),sign)
value={'status':'SOURCE_ORIGIN_CERTIFICATE_WRITTEN','edge':'608:0','instance':19394363,'origin':s.edge['probe']['origin'],
  'target':s.edge['probe']['target'],'pins':s.pins,'scene_inputs':s.scene.inputs,'frames':list(FRAMES),'certificate':cert,
  'claims':{'native_frame':False,'render_visibility':False,'native_water_volume':False,'map_repaired':False}}
s.verify_after();dump(out/'origin.json',value)
print(json.dumps({'separated':cert['separated'],'face':cert['face'],'vertices':len(cert['vertex_ids'])}))
