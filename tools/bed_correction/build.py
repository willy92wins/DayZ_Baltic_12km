from pathlib import Path
import json,sys,time
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from domain import Inputs,moves_for,moved,gridmax,pin,dump,need,geom,profiles,PINS,deps
from patch import patch_model

def run(out):
    start=time.monotonic();out=Path(out);out.mkdir(exist_ok=False);source=Inputs();backups=source.backup(out)
    moves={};demands={}
    for site,value in source.products.items():
        local,demands[site]=moves_for(value['edges'])
        need(not set(moves)&set(local),'SITE_OVERLAP');moves.update(local)
    (out/'models').mkdir();models=[]
    for identity,r in source.records.items():
        hits={tuple(v) for v in r['target']['data']['bed'][:,:3].reshape(-1,3)}&set(moves)
        if not hits:continue
        raw=Path(r['mlod']).read_bytes();candidate,changes=patch_model(raw,r,moves)
        q=out/'models'/Path(r['name']).name
        with q.open('xb') as f:f.write(candidate)
        models.append({'id':identity,'name':r['name'],'origin':r['origin'],'source':r['mlod'],'before_sha256':r['sha256'],
                       **pin(q),'changed_world_vertices':len(hits),'patches':changes})
    rows=[]
    for key,drop in sorted(moves.items()):rows.append({'before':list(key),'after':list(moved(key,moves)),'drop_steps':int(drop*512)})
    source.verify();need(sum(p.stat().st_size for p in out.rglob('*') if p.is_file())<1024**3,'PRODUCT_CAP')
    value={'status':'BED_BOUNDARY_CORRECTION_MLOD_WRITTEN','inputs':backups,'moves':rows,'demands':demands,'models':models,
           'dependencies':{str(p):h for p,h in (PINS|deps.PINS).items()},'seconds':time.monotonic()-start,
           'scope':'Isolated SOURCE candidate only; terrain, water, poses and deployed packages unchanged.',
           'native_acceptance':False,'map_repaired':False,'full_area_exposure':False}
    dump(out/'candidate.json',value);print(json.dumps({'status':value['status'],'models':len(models),'world_vertices':len(moves),'max_drop_m':max(float(v) for v in moves.values()),'seconds':value['seconds']}))
if __name__=='__main__':run(sys.argv[1])
