from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import *
start=time.monotonic();doc,guards,cells,probes,h=load();out=ROOT/'product-r0';out.mkdir(exist_ok=False);backup(out)
g={(r['cap'],r['probe'],r['frame']):r for r in guards['cases']}
cases=[classify(b,g[(b['cap'],b['probe'],b['frame'])],probes[(b['cap'],b['probe'])],h,cells) for b in doc['cases']]
result={'schema':'baltic-cap-terrain-binding-v1','status':'PRODUCED_NOT_CONSUMED','input_pins':{str(p):v for p,v in PINS.items()},'cases':cases,'caps':summary(cases),'limits':LIMITS};dump(out/'bound-rays.json',result)
for p,v in PINS.items():need(sha(p)==v,'INPUT_CHANGED')
print(json.dumps({'seconds':time.monotonic()-start,'caps':result['caps'],'promoted_cases':sum(r['promoted'] for r in cases)}))
