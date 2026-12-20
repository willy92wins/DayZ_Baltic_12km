from prueba13 import *
import struct,math
from ensayo13 import survey
def points07():
 import piezas as own
 import numpy as np
 h=own.g
 assert code(h.tobytes())==get(V/'obra04/relectura.json')['altura_sha'] and sha(V/'obra04/certified.wrp')==WRP
 layer=[]
 for r in own.fijos:
  if max(abs(r['matrix'][9]-2574),abs(r['matrix'][11]-520))<160:
   name=own.names[r['model']]
   o=own.od.ODOL.from_bytes(own.data(name),strict=True)
   q=own.materialize(o,r['matrix'].reshape(4,3),name)
   if 'agua'in q:layer.append(q['agua'])
 track=np.c_[np.arange(2538.,2598.01,.5),np.full(121,516.)]
 delta=own.Y(track)-np.maximum(1.,own.heights(np.vstack(layer),track))
 assert delta[:49].min()>.10 and delta[-1]>.10 and abs(delta[96]+.92)<.001
 assert np.max(abs(np.diff(own.Y(track[:49]))))<.5*math.tan(math.pi/6)
 def dry(x):return [float(x),float(own.suelo(h,x,516))+.1,516.]
 a,b,d=dry(2562),dry(2538),dry(2598)
 samples=[('orilla_oeste',a,b),('regreso_oeste',b,a),('orilla_opuesta',a,d),('negative',a,d)]
 data=''.join(k+';'+' '.join('%.8f'%x for x in start)+';'+' '.join('%.8f'%x for x in end)+'\n'for k,start,end in samples).encode()
 key=code(data)[:12]
 return samples,data,key
def setup(task,part,g,runner):
 assert task=='graph'and part=='b' and g['wrp']==WRP and g['navigation_generation_bound_to_wrp']
 samples,data,key=points07()
 files=survey(key);files['queries.csv']=data
 lab='BalticNavCrossingsZF_'+key;log='baltic_narva_nav_1212zf_'+key
 term='END;4'
 runner=line(runner,"lab,log,terminal={'graph':","    lab,log,terminal={'graph':"+repr((lab,log,term))+",")
 runner=patch(runner,"    if key in ('gen','graph'):\n        archive=","    if key=='graph':\n        check(audit(mod/'Addons')[0]==plan['graph']['addons'] and {x.name for x in mod.iterdir()}=={'Addons'},'reuse verified deployment')\n    if key=='gen':\n        archive=")
 return g,files,{},runner,lab,log+'.log',term
def evaluate():
 f,rec,plan,run=receipt('graph','b')
 samples,data,key=points07()
 assert plan['mission']['files']=={'init.c':code(survey(key)['init.c']),'queries.csv':code(data)}
 import piezas as own
 sys.path.insert(0,str(own.W/'tools/navigation'))
 import verify_continuity_nav_v30 as verify
 ref=dict(queries=[dict(name=k,start=a,end=b,expect='none' if k=='negative' else 'path')for k,a,b in samples],max_waypoint_surface_error_m=.801,header='BALTIC_NARVA_NAV_1212ZF_'+key+';BalticTrial',limits=[])
 log=f(plan['mission']['log']);text=log.read_text('utf-8-sig')
 result=verify.verify(ref,text,own.g.astype(float))
 assert rec['terminal']=='END;4'
 print(result['status'],result['height_issues'])
 for item in result['cases']:print(item['name'],item['status'],item['waypoints'],round(item['length_m'],2),[k for k,v in item['checks'].items()if not v])
 result.update(receipt=rec,log=sha(log),probes=ref,original='changed_bank_07')
 put(V/'mundo04/final/control07.json',enc(result))
if __name__=='__main__':evaluate()
