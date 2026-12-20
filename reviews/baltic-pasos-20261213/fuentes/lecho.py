from fuente import *
from insumos import py
import io
P=Path(os.environ['PAS_HOME'])
ym=D/'geo-cauce/project'/world/'streams'
mls={16832289:ym/'tributary_53_1_bed_16832289.p3d',19394396:P/'origen/cs_65p0_0_0084.p3d',19394397:P/'origen/cs_65p0_0_0096.p3d'}
def mlod(i):return py.P3D(io.BytesIO(mls[i].read_bytes()))
def points(l):return np.array([p.coords for p in l.points])
def xyz(p):return np.array([p.x,p.y,p.z])
def fac(l,water=False):
 a=points(l);return np.array([a[[v.point_index for v in f.vertices]] for f in l.faces if ('gravel' not in f.texture.lower() and bool(f.texture))==water])
def fmt(i,l):
 print(i,len(l.points),len(l.faces),len(l.facenormals),len(l.selections))
 if l.faces:
  a=points(l)
  q=np.unique([v.point_index for f in l.faces for v in f.vertices],return_counts=True)
  print('  ',a.min(0).round(3),a.max(0).round(3),[(t[0].split(chr(92))[-1],t[1],int(t[2]),n)for t,n in Counter((f.texture,len(f.vertices),f.flags)for f in l.faces).items()][:4], 'use',q[1].min(),q[1].max())
  if i==1:
   print('  faces',[[v.point_index for v in f.vertices]for f in l.faces[:8]],'v',a[:6].round(4).tolist())
   print('  selections',str(l.selections[0])[:100] if isinstance(l.selections,list) else str(list(l.selections)[:2]))
if __name__=='__main__':
 for i,src in mls.items():
  if not src.is_file():continue
  print(src.name,sha(src))
  m=mlod(i)
  for j,l in enumerate(m.lods):fmt(j,l)
