from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import *
from paint import Recipe,Images,measure_paint
from geometry import produce

def main(out):
    start=time.monotonic();need(not out.exists(),'OUTPUT_EXISTS');inputs=Inputs();out.mkdir(parents=True)
    inputs.backup(out);data=inputs.data();recipe=Recipe(data);images=Images(inputs);paints=[];caps=[]
    for cap in data['caps']:
        paint=measure_paint(recipe,images,cap);paints.append(paint);caps.append(produce(cap,data['h'],data['field'],paint))
        print(json.dumps({'cap':cap['id'],'pixels':len(paint['pixels']),'parts':len(caps[-1]['records'])}),flush=True)
    inputs.verify();dump(out/'product.json',{'status':'PRODUCED_NOT_CONSUMED','schema':'baltic-paint-cap-v1','limits':LIMITS,'pins':list(inputs.pins.values()),'paint':paints,'caps':caps,'paa_compression':images.stats,'seconds':time.monotonic()-start})
    print(json.dumps({'status':'PRODUCED_NOT_CONSUMED','seconds':time.monotonic()-start}),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
