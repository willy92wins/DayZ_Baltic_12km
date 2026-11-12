from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import *
from geometry import recipe

def run(out):
    start=time.monotonic();out=Path(out);out.mkdir(exist_ok=False);source=Inputs();source.backup(out);source.check_backup(out)
    moves,caps=recipe(source.caps,source.h);need(moves and all(any(f['steps'] for f in c['faces']) for c in caps),'FOUR_REPAIRS')
    (out/'models').mkdir();(out/'arrays').mkdir();models=[]
    for identity,r in source.records.items():
        data=r['target']['data'];keys={tuple(float(v) for v in p) for p in data['bed'][:,:3].reshape(-1,3)}
        if not keys.intersection(moves):continue
        raw=Path(r['mlod']).read_bytes();patched,changes=source.patch.patch_model(raw,r,{p:F(s,512) for p,s in moves.items()})
        q=out/'models'/Path(r['name']).name
        with q.open('xb') as f:f.write(patched)
        arrays=moved_arrays(data,moves);npz=out/'arrays'/Path(r['npz']).name
        with npz.open('xb') as f:np.savez_compressed(f,**arrays)
        models.append({'id':identity,'name':r['name'],'origin':r['origin'],'source':r['mlod'],'before_sha256':r['sha256'],**pin(q),'npz':pin(npz),'patches':changes})
        print(json.dumps({'model':identity,'bytes':len(patched),'patch_fields':len(changes)}),flush=True)
    source.verify();product={'status':'FOUR_CAP_SURFACES_PRODUCED_NOT_CONSUMED','inputs':list(source.pins.values()),'caps':caps,'moves':[{'before':list(p),'steps':s} for p,s in sorted(moves.items())],'models':models,'terrain':'lower envelope of both diagonals','margin_m':[3,100],'seconds':time.monotonic()-start}
    dump(out/'candidate.json',product);print(json.dumps({'status':product['status'],'models':len(models),'vertices':len(moves),'maximum_drop_m':max(moves.values())/512,'positive_faces':[sum(f['steps']>0 for f in c['faces']) for c in caps]}),flush=True)
if __name__=='__main__':run(sys.argv[1])
