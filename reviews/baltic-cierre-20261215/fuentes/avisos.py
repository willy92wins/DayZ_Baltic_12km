from archivar import *
from collections import Counter
import re
def warnings(part):
 ctl=read(P/('banco-'+part)/('geo-'+part[:-1]+'.json'))
 root=P/('banco-'+part)/('short-'+part[:-1]+'-'+ctl['pin'][:12]);rpt,=root.glob('*.RPT')
 hits=Counter();errors=0
 key=b"Unknown object class 'pond'"
 with rpt.open('rb') as f:
  for line in f:
   if key in line:hits[line.split(key)[-1].strip()]+=1
   if re.search(b'cannot open object.+baltic|cannot load.+baltic|exception code|error compiling',line,re.I):errors+=1
 changed={}
 for q in read(P/'final/models.json'):
  n=Path(q['name']).name
  changed[n]=sum(v for k,v in hits.items()if n.encode()in k)
 out=dict(rpt=sha(rpt),clase_pond=sum(hits.values()),piezas=len(hits),piezas_actuales=changed,otras=sum(hits.values())-sum(changed.values()),errores_carga_baltic=errors)
 save(R/'evidencia'/('avisos-'+part+'.json'),out)
 print(part,out['clase_pond'],len(hits),out['otras'],errors)
if __name__=='__main__':warnings(sys.argv[1])