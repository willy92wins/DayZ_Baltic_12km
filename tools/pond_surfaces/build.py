from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
from geometry import locate,level_errors

def summarize(record,errors,invalid,plane):
    valid=record['key']!=np.iinfo('u4').max;keys=record['key'][valid]
    wet=np.isfinite(plane).ravel();supported=wet[keys//2];wanted=expected_keys(plane)
    unique,counts=np.unique(keys,return_counts=True)
    return {**invalid,'faces':len(record),'unsupported':int((~supported).sum()),
      'duplicate_faces':int((counts-1).sum()),'missing_half_cells':int(len(wanted)-np.isin(wanted,unique).sum()),
      'height_failures':int((errors>TOL).sum()),'max_height_error_m':float(errors.max(initial=0)),
      'pass':bool(valid.all() and supported.all() and len(keys)==len(wanted) and np.array_equal(np.sort(keys),wanted) and np.all(errors<=TOL))}

def build(out):
    started=time.monotonic();out.mkdir(parents=True,exist_ok=False)
    pins,models,poses,bymodel,mesh,foot=inputs();backup=out/'backup';backup.mkdir()
    with FOOT.open('rb') as src,(backup/'footprint.npz').open('xb') as dst:
        while block:=src.read(8*1024**2):dst.write(block)
    need(sha(backup/'footprint.npz')==pins[1]['sha256'],'BACKUP')
    result={};outputs={}
    for family in ('raw','center'):
        record=np.zeros((2,TOTAL),dtype=DT);report=[]
        for layer in (0,1):
            at=0;errs=np.zeros(TOTAL,float);totals={'off_grid':0,'invalid_triangle':0,'outside_grid':0,'max_grid_error_m':0.}
            for model in models:
                part=model['parts'][layer];a,b=part['rows'];v=mesh['vertices'][a:b,:3];count=len(v)
                for row in bymodel[model['index']]:
                    p=v+poses['matrix'][row,9:].astype(float)
                    if family=='center':p=p+model['center']
                    valid,keys,corners,stat=locate(p)
                    for k in totals:totals[k]=max(totals[k],stat[k]) if k.startswith('max_') else totals[k]+stat[k]
                    r=record[layer,at:at+count];r['pose']=row;r['source']=np.arange(a,b)
                    r['key']=np.iinfo('u4').max;r['key'][valid]=keys[valid];r['corners'][valid]=corners[valid]
                    usable=valid.copy();usable[valid]&=np.isfinite(foot['plane']).ravel()[keys[valid]//2]
                    if usable.any():errs[at:at+count][usable]=level_errors(p[usable],keys[usable],corners[usable],foot['plane'],foot['field'],layer)
                    at+=count
            need(at==TOTAL,'RECORD_COUNT');report.append(summarize(record[layer],errs,totals,foot['plane']))
        name=family+'.npy'
        with (out/name).open('xb') as f:np.save(f,record,allow_pickle=False)
        outputs[name]=pin(out/name);result[family]=report
    selected=[f for f,values in result.items() if all(v['pass'] for v in values)]
    for r in pins:check(r)
    manifest={'status':'POND_SOURCE_SURFACES_WRITTEN','selected':selected[0] if len(selected)==1 else None,
      'matches':selected,'families':result,'outputs':outputs,'inputs':pins,'models':5220,'instances':10264,
      'faces_per_layer':TOTAL,'source_tolerance_m':TOL,'row_column_distinguishable':False,'native_acceptance':False,
      'physical_water_acceptance':False,'map_repaired':False,'seconds':time.monotonic()-started,
      'limits':['Source grid binding only; engine frame and physical water queries remain unverified.',
                'Visual field and horizontal Roadway levels are distinct; saved road census770 uses field.',
                'No stream pilot, tide/wave, terrain/render, full road width or access acceptance.']}
    need(sum(v['bytes'] for v in outputs.values())<=128*1024**2,'OUTPUT_CAP');dump(out/'manifest.json',manifest)
    print(json.dumps({k:v for k,v in manifest.items() if k not in ('outputs','inputs','limits')}))

if __name__=='__main__':build(Path(sys.argv[1]))
