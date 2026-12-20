from sedan import *
import gc
def series(r):
 p=r['pos'];s,u=aslocal(p);t=r['time'];ang=r['angle'];v=r['vel'];speed=lens(v[:,::2])*3.6
 tyre=r['wheel'][:,:,1]
 height=p[:,1]-tyre.mean(1)
 delta=np.diff(t);assert min(delta)>0
 accel=np.r_[0,np.diff(v[:,1])/delta]
 pitch=np.r_[0,np.diff(ang[:,1])/delta];roll=np.r_[0,np.diff(ang[:,2])/delta]
 def f(j):return np.array([float(b[j])for b in r['rows']])
 return dict(s=s,u=u,t=t,speed=speed,dt=np.r_[0,delta],height=height*1e3,accel=accel,pitch=pitch,roll=roll,tilt=ang[:,2],slope=ang[:,1],health=f(6),engine=f(7),effort=f(11),wheels=f(17),wheelhealth=np.minimum.reduce([f(j)for j in (22,25,28,31)]))
def val(r,z,c,extent,root=None,reverse=False,drivecheck=True):
 s=z['s'];u=z['u'];time0=z['t']
 rel=(s-c)*(-1 if reverse else 1)
 j=(rel>=extent[0])&(rel<=extent[1])
 assert j.sum()>3,(c,extent)
 def value(k):return z[k][j]
 def rng(k):
  q=value(k);return [round(float(f(q)),4)for f in (np.min,np.max)]
 def pk(k):return round(float(np.max(abs(value(k)))),5)
 def arg(k):return round(float(rel[j][np.argmax(abs(value(k)))]),3)
 def rr(k):return round(float(np.ptp(value(k))),4)
 d=dict(s=round(c,4),tramo=list(extent),n=int(j.sum()),dt=rng('dt'),kmh=rng('speed'),u=rng('u'),salud=rng('health'),motor=rng('engine'),ruedas=rng('wheels'),gomas=rng('wheelhealth'),llamadas=rng('effort'),contacto=bool(r['contacts'][j].all()),accion=bool(all(q[8]=='true'for i,q in enumerate(r['rows'])if j[i])),movimiento=bool((np.diff(rel[j])>0).all()),vertical_mm=rr('height'),acel_y=pk('accel'),pico_y_m=arg('accel'),giro_lateral_deg_s=pk('roll'),pico_balanceo_m=arg('roll'),giro_cabeceo_deg_s=pk('pitch'),angulo_lateral=rng('tilt'),cabeceo=rng('slope'))
 if drivecheck:
  q=r['wheel'][j]
  rd,_=surfaces(q[:,:,::2],root)
  h=calc(rd[0][0],q[:,:,::2])
  e=np.abs(h-q[:,:,1])*1.e3
  d['contraste_apoyos_mm']=np.percentile(e,[50,95,100]).round(4).tolist()
  gg=calc(rd[0][1],q[:,:,::2])
  eg=(q[:,:,1]-gg)*1000
  d['desfase_sobre_colision_mm']=np.percentile(eg,[0,50,100]).round(4).tolist()
  d['dispersion_geometria_mm']=np.percentile(abs(eg-np.median(eg)),[50,95,100]).round(4).tolist()
  d['dispersion_roadway_mm']=np.percentile(abs(e-np.median(e)),[50,95,100]).round(4).tolist()
  d['puntos_contraste']=int(e.size)
 return d
def case(path,k,root=None):
 r=records(path,k);z=series(r)
 opposite=bool(np.argmax(z['s'])<np.argmin(z['s']))
 steps=sorted(cx,reverse=opposite)
 out=[]
 for c in steps:
  q=val(r,z,c,(-15,15),root,opposite)
  q['partes']=[val(r,z,c,ab,root,opposite,False)for ab in [(-14,-4),(-4,4),(4,14)]]
  out.append(q)
 mask=(z['s']>cx.min()-22.)&(z['s']<cx.max()+22.)
 valid=bool(r['contacts'][mask].all()and min(z['wheels'][mask])==4 and min(z['effort'][mask])>0 and max(z['dt'][mask])<.25 and min(z['health'][mask])>=z['health'][10] and min(z['engine'][mask])>=z['engine'][10]and min(z['wheelhealth'][mask])>=z['wheelhealth'][10] and all(x['accion']and x['movimiento']for x in out))
 lines0=path.read_text('utf-8-sig').splitlines()
 assert lines0[-1]=='END;ALL_CASES_COMPLETE'
 terms=[s for s in lines0 if s.startswith('CASE_END;'+str(k)+';')]
 assert len(terms)==1
 status=[s.split(';')[0] for s in lines0 if s.split(';')[0] in ('CASE','SPAWN','ENGINE_REQUEST','ARRIVED','CASE_END') and s.split(';')[1]==str(k)]
 trace=[{l:round(float(z[l][j]),6)for l in ('s','t','u','accel','roll','pitch','speed','height','tilt','slope')} for j in np.flatnonzero(mask)]
 valid=valid and terms[0].endswith('ARRIVED_AND_STOPPED') and status==['CASE','SPAWN','ENGINE_REQUEST','ARRIVED','CASE_END']
 print(k,'correcto',valid,len(trace),'picos',[(q['kmh'],q['vertical_mm'],q['acel_y'],q['giro_lateral_deg_s'],q['giro_cabeceo_deg_s'],q['contraste_apoyos_mm'])for q in out],flush=True)
 return dict(caso=k,registros=len(r['time']),inverso=opposite,continuo=valid,pasos=out,estado=status,fin=terms[0],traza=trace)
def original():
 assert sha(before)=='648cef10e20708cd8d875d31b56fe4fd71406edbf71918cd63737f1395f0316c'
 prev=case(before,3)
 save(D/'anterior-G.json',dict(sha=sha(before),referencia=prev))
def new(letter,root):
 folder=D/('rodaje'+letter)
 p=read(folder/'geo-drive.json');key=p['pin'][:12];mini=folder/('mini-'+key+'.json')
 task=read(mini);assert sha(mini)==p['pin']
 kit=folder/('short-drive-'+key)
 r=read(folder/'recibos'/(key+'.json'));closing=read(kit/'close.json')
 assert r['verdict']=='CLEAN_TERMINAL' and closing['run']==r['run']==closing['close']['run_id']
 assert closing['close']['graceful'] and closing['close']['run_retired'] and closing['close']['exit_metrics_valid']
 assert {x['role']for x in closing['close']['roles'] if x['termination_line']}=={'server'}
 assert closing['released']['ok'] and closing['self']['state']=='none' and not closing['ownedAlive']
 assert closing['post_check']['ok']and closing['post_check']['matching']==0 and closing['post_check']['self']=='none'
 assert not closing['degraded'] and not closing['pending']
 q=read(root/'Baltic-Riberas51.json')
 inst=read(kit/'installed.json')
 assert p['package']==task['graph']['package']==q['mapa'] and q['mundo']==task['graph']['wrp']and inst['addons']==q['archivos']
 assert inst['controller']=={'baltic_drive_input.pbo':'4f693887ec4f6fa2670ac4cea6fde6d03e4116a82b7a907bbb26207f20285d80'}
 path=kit/task['mission']['log']
 assert sha(path)==r['files'][path.name]['sha256']
 a=read(D/'anterior-G.json')
 a['prueba_previa']=read(D/'contraste_cauce_g.json')
 results=[case(path,k,root/'native/output') for k in range(3)]
 a.update(registro=sha(path),run=r['run'],casos=results,archivo=q['mapa'],modelo=task['graph']['wrp'],pbo=inst['addons'],cierre=closing,controlador=inst['controller'])
 save(root/('conduccion-'+letter+'.json'),a)
if __name__=='__main__':
 if sys.argv[1]=='anterior':original()
 else:new(sys.argv[1],D/sys.argv[2])
