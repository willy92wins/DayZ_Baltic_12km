import numpy as np
from pathlib import Path
import sys,json
from scipy.ndimage import label
p=Path(sys.argv[1])/'forma'
data={}
for k in ('01','11','21','31'):
 o=np.load(p/(k+'.npz'))
 m,n=label(o['p']>.001)
 a=sorted(np.bincount(m.ravel())[1:].tolist(),reverse=True)
 print(k,a[:10]);data[k]=a
 assert a and len([t for t in a if t>=8])==1
(p.parent/'islas.json').write_text(json.dumps(data))
