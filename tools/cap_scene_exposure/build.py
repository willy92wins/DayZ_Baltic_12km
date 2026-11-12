from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from inputs import *
from coverage import positive_parts,measures,float_doc,boundaries,profile

def main(out):
    started=time.monotonic();need(not out.exists(),'OUTPUT_EXISTS');s=Inputs();out.mkdir(parents=True);s.backup(out);caps=[]
    for cap in s.caps:
        parts=positive_parts(cap,s.h);edges=boundaries(cap);frames={}
        for frame in FRAMES:
            pool=s.placed(cap,frame);rows=[]
            for key,p,b in parts:
                r,free=measures(cap,key,p,b,pool);rows.append(r)
            profiles=[profile(edge,pool) for edge in edges]
            frames[frame]={'triangles':len(pool['tri']),'vertical_variants':pool['vertical'],'quad_faces':pool['quads'],'parts':rows,'profiles':profiles}
            print(json.dumps({'cap':cap['id'],'frame':frame,'positive_parts':len(parts),'free_area':sum(r['visual_free_area'] for r in rows),'boundary_edges':len(edges)}),flush=True)
        caps.append({'id':cap['id'],'category':cap['category'],'positive_parts':len(parts),'frames':frames})
    s.verify();dump(out/'coverage.json',float_doc({'status':'PRODUCED_NOT_CONSUMED','schema':'baltic-cap-coverage-v1','source_pins':list(s.pins.values()),'limits':LIMITS,'caps':caps,'seconds':time.monotonic()-started}));print(json.dumps({'status':'PRODUCED_NOT_CONSUMED','seconds':time.monotonic()-started}),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
