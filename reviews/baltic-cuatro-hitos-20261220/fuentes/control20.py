"""Control previo de autor y compilado. No se reexporta ningún modelo recibido."""
from cuatro import *
import piezas_k as pie,odol_reader as od
def contrastar(p):
 py=pie.py
 assert py.IS_DAYZ_FORK and tuple(map(int,py.__version__.split('.')))>=(1,6,0)
 n=p.relative_to(AUT).as_posix().lower();b=p.read_bytes()
 m=py.P3D(io.BytesIO(b)); c=(PRO/n).read_bytes();o=od.ODOL.from_bytes(c,strict=True)
 assert not o.lod_errors
 a=o.model_info.bounding_center
 cen=np.array([a.x,a.y,a.z])
 data=dict(mlod=code(b),odol=code(c),editor=py.__version__,centro=cen.tolist(),lods=[],extra=[])
 for l in m.lods:
  tag=py.classify_lod_resolution(l.resolution)
  proxy=sorted(t.lower()for t in l.selections if t.lower().startswith('proxy:'))
  v=np.asarray([q.coords for q in l.points]);indices={q.point_index for t in l.faces for q in t.vertices}
  assert not indices or 0<=min(indices)<=max(indices)<len(v)
  assert np.all(np.isfinite(v))
  info=dict(tipo=tag,nivel=l.resolution,caras=len(l.faces),huerfanos=len(v)-len(indices)if l.faces else None,puntos=len(v),prop=l.properties,proxies=proxy)
  data['lods'].append(info)
  lot=[z for z in o.lods if abs(z.resolution-l.resolution)<1.e-5*max(1,l.resolution)]
  if not lot:
   data['extra'].append(l.resolution);continue
  t=lot[0]
  info['final']=len(t.faces)
  info['proxies_finales']=sorted(s.name.lower()for s in t.named_selections if s.name.lower().startswith('proxy:'))
  if len(v)and len(t.vertices):
   w=np.array([[p.x,p.y,p.z]for p in t.vertices])+cen
   info['huella']=np.array([v.min(0),v.max(0)]).round(5).tolist()
   info['error_caja']=float(max(abs(v.min(0)-w.min(0)).max(),abs(v.max(0)-w.max(0)).max()))
  if proxy:assert len(info['proxies_finales'])==len(proxy)
 return n,data
if __name__=='__main__':
 d={}
 for p in sorted(AUT.rglob('*.p3d')):
  n,s=contrastar(p);d[n]=s
  print(p.stem,len(s['lods']),sum(l['huerfanos']or 0 for l in s['lods']),s['extra'],round(max(l.get('error_caja',0)for l in s['lods']),6),sum(len(l['proxies'])for l in s['lods']),flush=True)
 assert len(d)==31
 save(EV/'comparacion-autor5.json',d)
