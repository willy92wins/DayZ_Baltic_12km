from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from source import *
from evaluate import evaluate
def main(out):
    start=time.monotonic();s=Source();out.mkdir(parents=True,exist_ok=False);s.backup(out);result=evaluate(s);s.verify()
    dump(out/'rays.json',{'schema':'baltic-cap-lateral-v1','status':'PRODUCED_NOT_CONSUMED','limits':LIMITS,'source_pins':list(s.pins.values()),'instances':len(s.rows),'probes':s.probes,**result,'seconds':time.monotonic()-start});print(json.dumps({'status':'PRODUCED_NOT_CONSUMED','seconds':time.monotonic()-start,'caps':result['caps']}))
if __name__=='__main__':main(Path(sys.argv[1]))
