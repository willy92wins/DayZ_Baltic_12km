from sLista import *
import corteR3,corteR4,cantoR3
from pieN import reduce
from scipy.ndimage import maximum_filter
trabajo=S/'codos1'
def mas(d,t):
 x,z=d['centro']
 return raster(t,x,z,d['step'],len(d['x'])) if len(t)else np.full_like(d['h'],-90.)
def medida(d,t=()):
 g=mas(d,t);v=checkR(d,t)
 z=d['centro']
 for k,a,b in [('v','w','h'),('f','u','j')]:
  wet=d[a]>np.maximum(d[b],g)+.008
  rr=v[k]
  for side,tag in [(1.08,'eje'),(.58,'corto')]:
   vals=contours(d,wet,side)
   dist=lens(vals[:,:2]-z)
   rr[tag]=np.round([float(vals[dist<1.17,2].max(initial=0.)),float(vals[dist<3.65,2].max(initial=0.)),float(np.sum(np.maximum(vals[dist<3.65,2]-23.,0.)))],2).tolist()
 return v
def bueno(v,an):
 if not v['valido']:return False
 x,y=v['v'],an['v']
 for k in ('v','f'):
  for u in ('eje','corto'):
   cur,pre=v[k][u],an[k][u];k0=0 if k=='v'else 1
   if cur[1]>pre[1]+[2.2,5.6][k0]or cur[2]>pre[2]+[13.,32.][k0]:return False
 if x['eje'][0]>y['eje'][0]-3.2 and x['c'][0]>y['c'][0]-4.:return False
 if x['corto'][0]>y['corto'][0]+1.65 or x['eje'][0]>y['eje'][0]+1.1:return False
 if x['expuesto_m']>y['expuesto_m']+.21 or v['f']['expuesto_m']>an['f']['expuesto_m']+.25:return False
 return True
def coste(v):
 extra=0.
 for k in ('v','f'):
  t=v[k]
  extra+=(1. if k=='v'else .24)*(1.43*t['eje'][0]+.65*t['corto'][0]+.42*t['eje'][1]+.016*t['eje'][2]+.025*t['corto'][2]+.67*t['m2']+t['expuesto_m']*5)
 return extra+ranking(v)*.75+.0073*v['caras']
def ensayos(d):
 tipo=puesto(d)['tipo']
 for j,u in enumerate([(1.41,.039,.249),(.87,.037,.234),(1.85,.02,.219),(.58,.023,.228),(1.14,.033,.315),(1.32,.074,.164)]):
  yield 'distancia'+str(j),cantoR3.papel(d,u)
 for j,u in enumerate([(1.39,.043,.245),(1.73,.049,.18),(2.28,.015,.24),(.89,.043,.22),(.59,.032,.24)]):
  try:y=corteR3.campo(d,u)
  except AssertionError as e:
   if str(e)not in ('InsufficientProgress','MaxIterations','PrimalInfeasible','NumericalError'):raise
   continue
  if y is None:break
  yield 'trazado'+str(j),y
 for j,u in enumerate([(1.33,.217,0,.165),(2.47,.229,0,.28),(1.84,.216,-.148,.228),(1.84,.216,.148,.228),(2.84,.198,.03,.35),(.89,.224,0,.157)]):
  yield 'arco'+str(j),capR(d,u)
def elegirS(q,folder=trabajo):
 folder.mkdir(exist_ok=True,parents=True)
 a=datos(q,.0635)
 b=datos(q,.0465)
 pre=medida(b)
 anterior=medida(a)
 labels0=[]
 for name,w in ensayos(a):
  if w is None or not np.isfinite(w).all():continue
  t=moldeR(a,w,.211)
  if not len(t):continue
  u=checkR(a,t)
  if not u['valido']or u['v']['c'][0]>anterior['v']['c'][0]+2.5:continue
  labels0.append((ranking(u),name,t))
 labels=[]
 for sc,name,t in sorted(labels0)[:6]:
  now=medida(b,t)
  if bueno(now,pre):
   labels.append((coste(now),name,t,now))
 r=dict(caso=q,centro=b['centro'],antes=pre,control=puesto(b),candidatos=len(labels0))
 for sc,name,t,now in sorted(labels)[:2]:
  # Sólo reducir si sigue redondeado y no cambia la huella.
  u,err=reduce(t,.0064,.87)
  check=medida(b,u)
  if not bueno(check,pre)or coste(check)>sc+6.:
   u,err,check=t,0.,now
  if coste(check)>coste(pre)-2.5:continue
  r.update(despues=check,tipo=name,diferencia_m=err)
  path=folder/(q+'.npy')
  if not path.is_file():np.save(path,u)
  assert np.array_equal(u,np.load(path))
  r['archivo']=sha(path)
  break
 save(folder/(q+'.json'),r)
 rep(r)
 return r
def rep(r):
 q=r['caso']
 def fmt(u):
  a=u['v'];return f"{round(a['eje'][0])}/{round(a['c'][0])}/{round(a['corto'][1])}"
 print(q,fmt(r['antes']),'->',fmt(r['despues'])if 'despues'in r else '---',r.get('despues',{}).get('caras',''),r['candidatos'],flush=True)
if __name__=='__main__':
 cambiar(bajo)
 for n in sys.argv[1:]or lista:
  f=trabajo/(n+'.json')
  if not f.is_file():elegirS(n)
  else:rep(read(f))
