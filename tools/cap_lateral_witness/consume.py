from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from source import *
from evaluate import evaluate
def validate_cases(rows):
    expected={(c,i,f) for c in CAP_IDS for i in range(8) for f in FRAMES};keys=[(r['cap'],r['probe'],r['frame']) for r in rows]
    need(len(keys)==128 and len(set(keys))==128 and set(keys)==expected,'CASE_DOMAIN')
def main(out,dest):
    start=time.monotonic();s=Source(True);s.backup_ok(out);doc=read(out/'rays.json');need(doc['schema']=='baltic-cap-lateral-v1' and doc['status']=='PRODUCED_NOT_CONSUMED' and doc['limits']==LIMITS,'DOCUMENT')
    need(doc['source_pins']==list(s.pins.values()) and doc['instances']==len(s.rows) and doc['probes']==s.probes,'INPUT_SCOPE');validate_cases(doc['cases']);wanted=evaluate(s,True)
    need(len(doc['cases'])==128,'CASE_COUNT')
    for a,b in zip(doc['cases'],wanted['cases']):
        if a!=b:dump(dest.with_suffix('.failure.json'),{'saved':a,'exact_independent':b});raise ValueError('CASE_MISMATCH')
    need(doc['caps']==wanted['caps'],'CAP_SUMMARY')
    s.verify();r={'status':'SOURCE_CAP_LATERAL_SEGMENTS_CONSUMED','product_sha256':sha(out/'rays.json'),'instances':len(s.rows),'segments':32,'cases':128,'caps':wanted['caps'],'limits':LIMITS,'seconds':time.monotonic()-start};dump(dest,r);print(json.dumps(r))
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]))
