from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *

def inverse_cells(p,n=N):
    """Independent cell origin from minima/maxima; encode corners by their side."""
    need(p.ndim==3 and p.shape[1:]==(3,3) and np.isfinite(p).all() and np.max(abs(p),initial=0)<=1e7,'TRIANGLES')
    west=p[:,:,0].min(axis=1);north=p[:,:,2].max(axis=1)
    c=np.rint(west/6).astype(np.int64);r=np.rint((6*n-north)/6).astype(np.int64)
    corner=(p[:,:,0]>west[:,None]+3).astype(np.int64)+2*(p[:,:,2]<north[:,None]-3)
    mask=np.sum(1<<corner,axis=1);shape=(mask==11)|(mask==13)
    expected_x=6*(c[:,None]+corner%2);expected_z=6*(n-r[:,None]-corner//2)
    error=np.maximum(np.max(abs(p[:,:,0]-expected_x),axis=1),np.max(abs(p[:,:,2]-expected_z),axis=1))
    valid=shape&(error<=TOL)&(r>=0)&(r<n)&(c>=0)&(c<n)
    key=(r*n+c)*2+(mask==13)
    corner[~valid]=0;return valid,key,corner

def source_pairs(models,bymodel,layer):
    pairs=[]
    for m in models:
        a,b=m['parts'][layer]['rows']
        for row in bymodel[m['index']]:pairs.extend((int(row),s) for s in range(a,b))
    return np.asarray(pairs,dtype='<u4')

def validate_layer(record,source,positions,centers,plane,field,layer,family,pairs):
    need(record.dtype==DT and record.shape==(len(pairs),),'RECORD_SCHEMA')
    observed=np.column_stack((record['pose'],record['source']))
    # This product deliberately preserves model/instance/face order; exact pairs
    # cover every occurrence and reject substitutions even if their cells agree.
    need(np.array_equal(observed,pairs),'SOURCE_OCCURRENCES')
    keys=[];maximum=0.;height_failures=0;unsupported=0;invalid=0
    for start in range(0,len(record),16384):
        q=record[start:start+16384];p=source[q['source'],:3].copy()
        if family=='center':p+=centers[q['pose'],None,:]
        p+=positions[q['pose'],None,:]
        valid,key,corner=inverse_cells(p,len(plane));invalid+=int((~valid).sum())
        expected=np.full(len(q),np.iinfo('u4').max,dtype='<u4');expected[valid]=key[valid]
        need(np.array_equal(q['key'],expected) and np.array_equal(q['corners'],corner),'CELL_BINDING')
        good=valid.copy();good[valid]&=np.isfinite(plane).ravel()[key[valid]//2]
        unsupported+=int(valid.sum()-good.sum());keys.append(key[valid])
        if good.any():
            cell=key[good]//2;r=cell//len(plane);c=cell%len(plane);cs=corner[good]
            expected_y=field[r[:,None],c[:,None],cs] if layer==0 else plane[r,c,None]
            delta=np.max(np.abs(p[good,:,1]-expected_y),axis=1);maximum=max(maximum,float(delta.max()));height_failures+=int((delta>TOL).sum())
    keys=np.concatenate(keys);wanted=(np.flatnonzero(np.isfinite(plane))[:,None]*2+[0,1]).ravel()
    unique,counts=np.unique(keys,return_counts=True);missing=int(len(wanted)-np.isin(wanted,unique).sum());duplicates=int((counts-1).sum())
    return {'invalid':invalid,'unsupported':unsupported,'missing_half_cells':missing,'duplicate_faces':duplicates,
      'height_failures':height_failures,'max_height_error_m':maximum,
      'pass':bool(invalid==unsupported==missing==duplicates==height_failures==0 and np.array_equal(np.sort(keys),wanted))}

def consume(out,receipt):
    started=time.monotonic();m=json.loads((out/'manifest.json').read_bytes());pins,models,poses,bymodel,mesh,foot=inputs()
    need(m['inputs']==pins and m['source_tolerance_m']==TOL and m['faces_per_layer']==TOTAL and m['models']==5220 and m['instances']==10264,'MANIFEST')
    need(sha(out/'backup/footprint.npz')==pins[1]['sha256'],'BACKUP')
    centers=np.zeros((len(poses['ids']),3),float)
    for model in models:centers[bymodel[model['index']]]=model['center']
    results={};pairs=[source_pairs(models,bymodel,layer) for layer in (0,1)]
    for family in ('raw','center'):
        file=out/(family+'.npy');check(m['outputs'][family+'.npy']);records=np.load(file,mmap_mode='r',allow_pickle=False)
        need(records.shape==(2,TOTAL) and records.dtype==DT,'OUTPUT_SCHEMA');results[family]=[]
        for layer in (0,1):
            r=validate_layer(records[layer],mesh['vertices'],poses['matrix'][:,9:],centers,foot['plane'],foot['field'],layer,family,pairs[layer]);results[family].append(r)
            original=m['families'][family][layer]
            for key in ('pass','unsupported','missing_half_cells','duplicate_faces','height_failures'):need(r[key]==original[key],'DIAGNOSTIC:'+key)
            need(abs(r['max_height_error_m']-original['max_height_error_m'])<1e-9,'HEIGHT_DIAGNOSTIC')
    selected=[family for family,rs in results.items() if all(r['pass'] for r in rs)]
    need(selected==m['matches'] and m['selected']==(selected[0] if len(selected)==1 else None),'SELECTION')
    for row in pins:check(row)
    result={'status':'POND_SOURCE_SURFACES_BOUND' if len(selected)==1 else 'INCONCLUSIVE_POND_SOURCE_BINDING',
      'source_family':m['selected'],'equivalent_orders':['row','column'],'families':results,'models':5220,'instances':10264,
      'faces_per_layer':TOTAL,'manifest_sha256':sha(out/'manifest.json'),'native_acceptance':False,
      'physical_water_acceptance':False,'map_repaired':False,'seconds':time.monotonic()-started}
    dump(receipt,result);print(json.dumps(result))

if __name__=='__main__':consume(Path(sys.argv[1]),Path(sys.argv[2]))
