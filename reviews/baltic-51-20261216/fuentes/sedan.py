from via import *
before=w/'reviews/baltic-cierre-20261215/evidencia/drivea/registro/baltic_cruces15_tigoda.log'
cx=np.array([v['s'] for v in sales if v['k']=='O-H'])
def vec(s):return np.array([float(i)for i in s[1:-1].split(',')])
def records(path,k):
 rows=[s.split(';')for s in path.read_text('utf8').splitlines()if s.startswith('D;'+str(k)+';')]
 assert len(rows)>145 and all(len(r)==32 for r in rows)
 def floats(j):return np.array([float(r[j])for r in rows])
 def xyz1(j):return np.array([vec(r[j])for r in rows])
 t=floats(2);p=xyz1(3);ang=xyz1(4);vel=xyz1(5)
 wheels=np.stack([xyz1(j)for j in (21,24,27,30)],axis=1)
 contacts=np.array([[r[j]=='true'for j in (20,23,26,29)]for r in rows])
 return dict(rows=rows,time=t,pos=p,angle=ang,vel=vel,wheel=wheels,contacts=contacts)
@lru_cache(None)
def axis(key):
 v=lines()[key];s=np.arange(0,v['s'][-1],.005);a,n=align(key,s);tree=cKDTree(a)
 return tree,s,a,n
def aslocal(p,k='O-H'):
 tree,s,a,n=axis(k)
 j=tree.query(p[...,::2])[1]
 return s[j],np.sum((p[...,::2]-a[j])*n[j],axis=-1)
def indicators(r,show=False,spans=((-14,-4),(-4,4),(4,14))):
 p=r['pos'];s,u=aslocal(p);t=r['time'];ang=r['angle'];v=r['vel'];speed=lens(v[:,::2])*3.6
 Y=r['wheel'][:,:,1];height=p[:,1]-Y.mean(1)
 delta=np.diff(t);assert min(delta)>0
 accel=np.r_[0,np.diff(v[:,1])/delta]
 pitch=np.r_[0,np.diff(ang[:,1])/delta];roll=np.r_[0,np.diff(ang[:,2])/delta]
 out=[]
 for c in cx:
  for lo,hi in spans:
   m=(s-c>=lo)&(s-c<=hi)
   if not m.any():continue
   def rng(x):return [round(float(f(x[m])),4)for f in (np.min,np.max)]
   def peak(x):return round(float(np.max(abs(x[m]))),5)
   row=dict(paso=round(float(c),2),inicio=lo,fin=hi,muestras=int(m.sum()),delta_s=rng(np.r_[0,delta]),kmh=rng(speed),lateral=rng(u),apoyo=bool(r['contacts'][m].all()),vy=rng(v[:,1]),aceleracion_y=peak(accel),cabeceo=rng(ang[:,1]),ritmo_pitch=peak(pitch),balanceo=rng(ang[:,2]),ritmo_roll=peak(roll),suspension_rel_mm=rng(height*1000),variacion_rel_mm=round(float(np.ptp(height[m]))*1000,3))
   out.append(row)
   if show:print(row['paso'],lo,hi,row['kmh'],row['lateral'],row['aceleracion_y'],row['ritmo_pitch'],row['ritmo_roll'],row['variacion_rel_mm'])
 return out
if __name__=='__main__':
 for k in [0,3]:
  r=records(before,k)
  print(k,len(r['time']))
  indicators(r,True)
