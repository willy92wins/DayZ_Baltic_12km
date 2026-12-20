"""Reutiliza el lector V3 de P11 con las caras de rodadura de este WRP. No controla DayZ."""
from prueba13 import *
from ensayo13 import routes,dual,AUX,CTRL,LOG
from collections import Counter
import numpy as np
from pathlib import Path
OLDKIT=Path(os.environ['BALTIC_V0'])
import basev as b
import cauce13 as c
sys.path[:0]=[str(OLDKIT/'gis13'),str(c.W/'tools/navigation')]
import verify_foundation_drive as car
assert sha(Path(car.__file__))=='dd1be60ef5b2f54be88628644bb85b5b824d8931c64742c9c3adf988bd6c6408'
LIM=dict(maximum_dt_s=.5,maximum_step_m=3,maximum_health_loss=1,maximum_axis_distance_m=3,
         maximum_endpoint_distance_m=5,maximum_contact_error_m=.12,maximum_ground_error_m=.002,
         maximum_no_contact_s=.4,minimum_cruise_speed_m_s=4,minimum_cruise_duration_s=5,
         maximum_stopped_speed_m_s=.2,minimum_stop_duration_s=5,minimum_up_dot=.8660254)
def materials():
 meta=get(OLDKIT/'medidas04.json')
 assert meta['sha']==sha(OLDKIT/'rueda04.npy')=='a3089a0f42c4e61663e22ed082eccd7de6d6632aee71e3552c52995f5e52f190'
 assert meta['model_pins']==sha(OLDKIT/'mundo04/modelos.json')==get(V/'soportes15.json')['inventario'] and meta['models']==1205
 assert sha(D/'ferrocarril/firmes.npy')=='2934714d00d2ee485d5eb0d0b76d88664fff4dd626e7261f707e5f408d0a1545'
 h=c.native()
 tri=np.load(OLDKIT/'rueda04.npy')
 assert len(tri)==meta['triangles']
 area=b.sh.area(b.sh.polygons(tri[:,:,::2]))
 tri=tri[area>1e-8];idx=b.tri_tree(tri)
 def deck(h,xy,unused=None):
  ground=car.sample(h,xy[:,0]+200000,xy[:,1])
  return np.maximum.reduce((ground,b.lookup(tri,idx,xy),b.lookup(b.tg,b.pidx,xy)))
 return h,deck
def reference():
 rows=routes();k=get(OLDKIT/'itinerario.json')['cases']
 return dict(criteria=LIM,bridge=None,limits=['CivilianSedan', 'objetivos 25 y 40 km/h','3 recorridos, 2 pasadas por recorrido','servidor sin cliente'],
             cases=[dict(case=i,name=x['name'],reverse=False,target_kph=(25 if i<3 else 40),route_xyz=rows[i%3])for i,x in enumerate(k+k)])
def verify(ref,trace,h,surface):
 # La sustitución de la función local solo existe en el proceso lector.
 prev=car.surface
 try:
  car.surface=surface
  return car.verify(ref,trace,h)
 finally:car.surface=prev
def placement(lines,ref):
 assert lines[0]=='BALTIC_INITIAL_SEDAN_PLACEMENT_V3'
 assert len(lines)==25
 info=[]
 for i,row in enumerate(ref['cases']):
  start=np.array(row['route_xyz'][0]);start[1]+=.5
  seq=lines[1+4*i:5+4*i]
  for step,s in zip(['CREATED','ORIENTED','ASSEMBLED','PLACED'],seq,strict=True):
   f=s.split(';');assert f[:3]==['P',str(i),step] and len(f)==6
   want,pos,yaw=map(car.vec,f[3:]);assert np.isfinite(np.array([want,pos,yaw])).all()
   assert np.linalg.norm(want-start)<.003
   if step=='PLACED':assert np.linalg.norm(pos-start)<.025
  info.append(float(np.linalg.norm(pos-start)))
 return info
def inspect(case,rows,surface,h):
 i=case['case']
 d=[s.split(';')for s in rows if s.startswith('D;'+str(i)+';')]
 pts=[r for r in d if float(r[2])>=20]
 if len(pts)<2:return {}
 t=np.array([float(r[2])for r in pts])
 speed=np.array([car.vec(r[5])for r in pts])
 flat=np.linalg.norm(speed[:,::2],axis=1)
 wheels=np.array([[car.boolean(r[j])for j in (20,23,26,29)]for r in pts])
 positions=np.array([[car.vec(r[j])for j in (21,24,27,30)]for r in pts])
 path=np.array([car.vec(r[3])for r in pts])
 height=surface(h,path[:,::2])
 on=wheels.sum(axis=1)
 err=np.full(wheels.shape,np.nan)
 points=positions[wheels];err[wheels]=points[:,1]-surface(h,points[:,::2])
 anchor=np.array([int(r[15])for r in pts]);k=np.nanargmax(abs(err))//4
 speed_at=np.abs(speed[:,1]).argmax()
 return dict(distance_m=float(b.leng(np.diff(path[:,::2],axis=0)).sum()),
  speed_over_33_s=car.streak(flat>(33/3.6),t,LIM['maximum_dt_s']),
  rolling_median_kph=float(np.median(flat[flat>4])*3.6)if (flat>4).any() else 0,
  max_kph=float(flat.max()*3.6),contact_histogram={str(x):int((on==x).sum())for x in range(5)},
  tyre_median_mm=float(np.nanmedian(abs(err))*1000),tyre_p99_mm=float(np.nanquantile(abs(err),.99)*1000),
  contact_peak=dict(point=path[k].tolist(),t=float(t[k]),waypoint=int(anchor[k])),
  peak_vertical=dict(point=path[speed_at].tolist(),waypoint=int(anchor[speed_at]),time_s=float(t[speed_at]),velocity_m_s=float(speed[speed_at,1])),
  minimum_road_to_body_m=float((path[:,1]-height).min()),body_damage=max(0.,float(d[0][6])-min(float(r[6]) for r in d)),
  engine_damage=max(0.,float(d[0][7])-min(float(r[7])for r in d)),controller_callbacks=int(pts[-1][11])-int(pts[0][11]))
def final(part='a'):
 f,e,pl,run=receipt('drive',part)
 data,aux=dual()
 assert pl['mission']['files']=={k:code(v)for k,v in data.items()} and e['controller']=={CTRL:AUX}
 assert run['request']['mode']=='server' and not run['request'].get('navmesh_data_server')
 ref=reference();h,surface=materials()
 text=f(LOG+'.log').read_text('utf-8-sig');lines=text.splitlines()
 result=verify(ref,text,h,surface)
 off=placement(f(LOG+'_placement.log').read_text('utf-8-sig').splitlines(),ref)
 counts=[s for s in lines if s.startswith('CASE;')]
 assert counts==['CASE;'+str(i)+';'+str(len(c['route_xyz'])) for i,c in enumerate(ref['cases'])]
 engines=Counter(int(s.split(';')[1])for s in lines if s.startswith('ENGINE_REQUEST;'))
 assert engines=={i:1 for i in range(6)}
 for rec in result['cases']:
  rec['motion']=inspect(rec,lines,surface,h)
  rec['target_kph']=ref['cases'][rec['case']]['target_kph']
  print(rec['case'],rec['status'],rec.get('end'),[k for k,v in rec.get('checks',{}).items()if not v],rec.get('maximum_contact_error_m'),rec['motion'].get('contact_histogram'))
 success=all(result['global_checks'].values()) and len(result['cases'])==6 and all(c['status']=='PASS' for c in result['cases'])
 assert not verify(ref,'\n'.join(lines[:-1]),h,surface)['global_checks']['end']
 assert not verify(ref,text.replace('ARRIVED_AND_STOPPED','REJECTED',1),h,surface)['cases'][0]['checks']['terminal']
 result.update(status='PASS'if success else'REVIEW',receipt=e,log=sha(f(LOG+'.log')),placement=sha(f(LOG+'_placement.log')),placement_error_m=off,criteria=LIM,verifier=sha(Path(__file__)),reference=sha(Path(car.__file__)),negative_controls=['no END','no ARRIVED_AND_STOPPED'])
 put(V/'mundo04/final'/('sedan-'+part+'.json'),enc(result))
 print('sedan',result['status'],result['global_checks'],e['rpt_matches'])
def control():
 h,s=materials();ref=reference()
 for route in ref['cases']:
  p=np.array(route['route_xyz'])
  print(route['name'],len(p),'error cota eje',np.max(abs(p[:,1]-s(h,p[:,::2]))))
 r=verify(ref,'BALTIC_FOUNDATION_DRIVE_V1\nEMPTY_VANILLA_SEDAN_NO_POSE_OR_VELOCITY_FORCING\nEND;ALL_CASES_COMPLETE',h,s)
 assert not r['global_checks']['cases'] and all(i['status']=='INCONCLUSIVE'for i in r['cases'])
if __name__=='__main__':
 if len(sys.argv)==1:control()
 else:final(*sys.argv[1:])
